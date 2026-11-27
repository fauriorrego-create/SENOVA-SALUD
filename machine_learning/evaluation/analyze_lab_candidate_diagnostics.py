"""Deep statistical diagnostics for the candidate Sanova lab ML model (Logistic Regression on NHANES 2021–2023).

Evaluates WITHOUT optimizing or refitting on the existing test set:
1. Root-cause analysis of 0.0 specificity in adults >= 60 and low sensitivity in 18–39
   (standardized coefficients, odds ratios, and predicted probability quantiles per age group).
2. Alternative thresholds derived EXCLUSIVELY on Validation (val_df):
   - Fixed 0.50
   - Youden's J (argmax(sensitivity + specificity - 1))
   - Sensitivity ~= Specificity balanced threshold
   - Original F1-optimal threshold (0.245)
3. Independent 5x5 Repeated Stratified Out-of-Fold CV on Train+Val (n = 2,355) to evaluate
   threshold generalization without peeking at test_df.
4. Calibration by age group (Observed prevalence, Mean predicted prob, ECE, Brier score).
5. Feature influence (standardized LR coefficients, Odds Ratios with 95% CI, Validation permutation importance).
6. Bootstrap 95% confidence intervals (B = 2,000) for all key metrics and paired Delta-AUROC vs Age+Sex baseline.
7. Within-age-band discrimination vs global discrimination + Colombian representativeness assessment.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import RepeatedStratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline

from machine_learning.training.train_lab_nhanes_model import (
    ALL_FEATURES,
    CATEGORICAL_FEATURES,
    DOCS_MODELS_DIR,
    MODEL_OUTPUT_DIR,
    NUMERIC_FEATURES,
    PLOTS_DIR,
    RANDOM_STATE,
    build_preprocessor,
    compute_full_metrics,
    prepare_modeling_dataframe,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
DIAGNOSTICS_JSON = DOCS_MODELS_DIR / "lab_model_v1.0.0_diagnostics.json"


def compute_ece(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> float:
    """Compute Expected Calibration Error (ECE) using quantile bins when sample size permits."""

    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_prob, dtype=float)
    if len(yt) == 0:
        return 0.0
    effective_bins = max(2, min(n_bins, len(yt) // 10))
    edges = np.quantile(yp, np.linspace(0.0, 1.0, effective_bins + 1))
    edges[0] = -1e-9
    edges[-1] = 1.0 + 1e-9
    ece = 0.0
    for idx in range(effective_bins):
        mask = (yp > edges[idx]) & (yp <= edges[idx + 1])
        if mask.sum() == 0:
            continue
        ece += (mask.sum() / len(yt)) * abs(float(yt[mask].mean()) - float(yp[mask].mean()))
    return round(float(ece), 4)


def derive_validation_thresholds(y_val: np.ndarray, p_val: np.ndarray) -> dict[str, dict[str, float]]:
    """Compute candidate thresholds STRICTLY from Validation set (never touching Test)."""

    grid = np.linspace(0.15, 0.75, 121)
    best_f1 = (-1.0, 0.5)
    best_youden = (-2.0, 0.5)
    best_bal = (999.0, 0.5)

    for thr in grid:
        t = float(thr)
        yp = (p_val >= t).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_val, yp, labels=[0, 1]).ravel()
        sens = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        f1 = float(f1_score(y_val, yp, zero_division=0))
        youden = sens + spec - 1.0
        gap = abs(sens - spec)

        if f1 > best_f1[0]:
            best_f1 = (f1, t)
        if youden > best_youden[0]:
            best_youden = (youden, t)
        if gap < best_bal[0]:
            best_bal = (gap, t)

    return {
        "fixed_0_50": {"threshold": 0.5, "criterion": "Umbral estándar calibrado 0.50"},
        "val_youden_j": {
            "threshold": round(best_youden[1], 4),
            "val_youden_j": round(best_youden[0], 4),
            "criterion": "Índice de Youden (argmax sensibilidad + especificidad - 1) en validación",
        },
        "val_balanced_sens_spec": {
            "threshold": round(best_bal[1], 4),
            "val_abs_diff": round(best_bal[0], 4),
            "criterion": "Equilibrio sensibilidad ≈ especificidad en validación",
        },
        "val_f1_max": {
            "threshold": round(best_f1[1], 4),
            "val_f1": round(best_f1[0], 4),
            "criterion": "Máximo F1 en validación (umbral original del candidato)",
        },
    }


def bootstrap_metrics_ci(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    baseline_prob: np.ndarray,
    threshold: float,
    n_bootstrap: int = 2000,
    seed: int = 42,
) -> dict[str, dict[str, float]]:
    """Compute stratified bootstrap 95% confidence intervals and paired Delta-AUROC vs Age+Sex."""

    rng = np.random.default_rng(seed)
    yt = np.asarray(y_true, dtype=int)
    yp = np.asarray(y_prob, dtype=float)
    bp = np.asarray(baseline_prob, dtype=float)

    pos_idx = np.where(yt == 1)[0]
    neg_idx = np.where(yt == 0)[0]

    samples: dict[str, list[float]] = {
        "auroc": [],
        "pr_auc": [],
        "brier_score": [],
        "f1": [],
        "sensitivity": [],
        "specificity": [],
        "accuracy": [],
        "delta_auroc_vs_age_sex": [],
        "delta_pr_auc_vs_age_sex": [],
        "delta_brier_vs_age_sex": [],
    }

    for _ in range(n_bootstrap):
        idx = np.concatenate(
            [
                rng.choice(pos_idx, size=len(pos_idx), replace=True),
                rng.choice(neg_idx, size=len(neg_idx), replace=True),
            ]
        )
        yb = yt[idx]
        pb = yp[idx]
        bb = bp[idx]
        pred = (pb >= threshold).astype(int)

        auc_m = float(roc_auc_score(yb, pb))
        auc_b = float(roc_auc_score(yb, bb))
        pr_m = float(average_precision_score(yb, pb))
        pr_b = float(average_precision_score(yb, bb))
        br_m = float(brier_score_loss(yb, pb))
        br_b = float(brier_score_loss(yb, bb))
        tn, fp, fn, tp = confusion_matrix(yb, pred, labels=[0, 1]).ravel()

        samples["auroc"].append(auc_m)
        samples["pr_auc"].append(pr_m)
        samples["brier_score"].append(br_m)
        samples["f1"].append(float(f1_score(yb, pred, zero_division=0)))
        samples["sensitivity"].append(float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0)
        samples["specificity"].append(float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0)
        samples["accuracy"].append(float(accuracy_score(yb, pred)))
        samples["delta_auroc_vs_age_sex"].append(auc_m - auc_b)
        samples["delta_pr_auc_vs_age_sex"].append(pr_m - pr_b)
        samples["delta_brier_vs_age_sex"].append(br_m - br_b)

    summary: dict[str, dict[str, float]] = {}
    for metric_name, vals in samples.items():
        arr = np.asarray(vals, dtype=float)
        summary[metric_name] = {
            "mean": round(float(arr.mean()), 4),
            "ci95_low": round(float(np.percentile(arr, 2.5)), 4),
            "ci95_high": round(float(np.percentile(arr, 97.5)), 4),
        }
        if metric_name == "delta_auroc_vs_age_sex":
            summary[metric_name]["prob_gt_zero"] = round(float((arr > 0).mean()), 4)
    return summary


def evaluate_age_group_calibration_and_thresholds(
    df_split: pd.DataFrame,
    y_true: np.ndarray,
    y_prob: np.ndarray,
    thresholds_map: dict[str, float],
) -> dict[str, Any]:
    """Compute probability distribution, calibration, and subgroup performance per age band."""

    age = df_split["age_years"].to_numpy()
    bands = [
        ("18-39", (age >= 18) & (age <= 39)),
        ("40-59", (age >= 40) & (age <= 59)),
        ("60-79", (age >= 60) & (age <= 79)),
        ("80_top_coded", age >= 80),
    ]
    report: dict[str, Any] = {}
    for label, mask in bands:
        yt = y_true[mask]
        yp = y_prob[mask]
        if len(yt) == 0:
            continue
        obs_prev = float(yt.mean())
        mean_pred = float(yp.mean())
        band_entry: dict[str, Any] = {
            "n": int(len(yt)),
            "observed_prevalence": round(obs_prev, 4),
            "mean_predicted_prob": round(mean_pred, 4),
            "calibration_in_the_large_diff": round(mean_pred - obs_prev, 4),
            "ece": compute_ece(yt, yp, n_bins=5),
            "brier_score": round(float(brier_score_loss(yt, yp)), 4),
            "within_band_auroc": round(float(roc_auc_score(yt, yp)), 4) if len(np.unique(yt)) == 2 else None,
            "prob_quantiles": {
                "min": round(float(np.min(yp)), 4),
                "p10": round(float(np.percentile(yp, 10)), 4),
                "p25": round(float(np.percentile(yp, 25)), 4),
                "median": round(float(np.median(yp)), 4),
                "p75": round(float(np.percentile(yp, 75)), 4),
                "p90": round(float(np.percentile(yp, 90)), 4),
                "max": round(float(np.max(yp)), 4),
            },
            "by_threshold": {},
        }
        for t_name, t_val in thresholds_map.items():
            m = compute_full_metrics(yt, yp, threshold=t_val)
            band_entry["by_threshold"][t_name] = {
                "threshold": t_val,
                "sensitivity": m["sensitivity"],
                "specificity": m["specificity"],
                "f1": m["f1"],
                "precision": m["precision"],
                "accuracy": m["accuracy"],
                "confusion_matrix": m["confusion_matrix"],
            }
        report[label] = band_entry
    return report


def evaluate_sex_subgroups(
    df_split: pd.DataFrame,
    y_true: np.ndarray,
    y_prob: np.ndarray,
    thresholds_map: dict[str, float],
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for sex_label in ("male", "female"):
        mask = (df_split["sex"] == sex_label).to_numpy()
        yt = y_true[mask]
        yp = y_prob[mask]
        out[sex_label] = {
            "n": int(len(yt)),
            "observed_prevalence": round(float(yt.mean()), 4),
            "mean_predicted_prob": round(float(yp.mean()), 4),
            "ece": compute_ece(yt, yp, n_bins=8),
            "brier_score": round(float(brier_score_loss(yt, yp)), 4),
            "auroc": round(float(roc_auc_score(yt, yp)), 4),
            "pr_auc": round(float(average_precision_score(yt, yp)), 4),
            "by_threshold": {
                t_name: {
                    "threshold": t_val,
                    "sensitivity": compute_full_metrics(yt, yp, threshold=t_val)["sensitivity"],
                    "specificity": compute_full_metrics(yt, yp, threshold=t_val)["specificity"],
                    "f1": compute_full_metrics(yt, yp, threshold=t_val)["f1"],
                }
                for t_name, t_val in thresholds_map.items()
            },
        }
    return out


def compute_feature_influence(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    frozen_estimator: Any,
) -> dict[str, Any]:
    """Compute standardized Logistic Regression coefficients, Odds Ratios (95% CI), and Val permutation importance."""

    X_train = train_df[ALL_FEATURES]
    y_train = train_df["glycemic_alteration_hba1c"].to_numpy()
    X_val = val_df[ALL_FEATURES]
    y_val = val_df["glycemic_alteration_hba1c"].to_numpy()

    # Fit interpretable uncalibrated Logistic Regression on Train strictly to inspect standardized betas
    base_pipe = Pipeline(
        [
            ("preprocess", build_preprocessor(NUMERIC_FEATURES, CATEGORICAL_FEATURES, scale=True)),
            ("classifier", LogisticRegression(C=1.0, max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE)),
        ]
    )
    base_pipe.fit(X_train, y_train)
    feature_names = list(base_pipe.named_steps["preprocess"].get_feature_names_out())
    coefs = base_pipe.named_steps["classifier"].coef_[0]

    # Bootstrap 95% CI for standardized betas on Train (500 resamples)
    rng = np.random.default_rng(RANDOM_STATE)
    boot_coefs = []
    for _ in range(500):
        idx = rng.choice(len(X_train), size=len(X_train), replace=True)
        bp = Pipeline(
            [
                ("preprocess", build_preprocessor(NUMERIC_FEATURES, CATEGORICAL_FEATURES, scale=True)),
                ("classifier", LogisticRegression(C=1.0, max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE)),
            ]
        )
        bp.fit(X_train.iloc[idx], y_train[idx])
        boot_coefs.append(bp.named_steps["classifier"].coef_[0])
    boot_arr = np.asarray(boot_coefs)

    standardized_effects = []
    for i, fname in enumerate(feature_names):
        beta = float(coefs[i])
        ci_low = float(np.percentile(boot_arr[:, i], 2.5))
        ci_high = float(np.percentile(boot_arr[:, i], 97.5))
        standardized_effects.append(
            {
                "feature": fname,
                "beta_standardized": round(beta, 4),
                "beta_ci95": [round(ci_low, 4), round(ci_high, 4)],
                "odds_ratio_per_sd": round(float(np.exp(beta)), 4),
                "odds_ratio_ci95": [round(float(np.exp(ci_low)), 4), round(float(np.exp(ci_high)), 4)],
            }
        )

    # Permutation importance on Validation (Delta AUROC when permuting each raw column)
    perm = permutation_importance(
        frozen_estimator,
        X_val,
        y_val,
        scoring="roc_auc",
        n_repeats=30,
        random_state=RANDOM_STATE,
    )
    perm_report = [
        {
            "feature": col,
            "val_delta_auroc_mean": round(float(perm.importances_mean[idx]), 4),
            "val_delta_auroc_std": round(float(perm.importances_std[idx]), 4),
        }
        for idx, col in enumerate(ALL_FEATURES)
    ]
    perm_report.sort(key=lambda item: item["val_delta_auroc_mean"], reverse=True)

    return {
        "standardized_logistic_coefficients": standardized_effects,
        "validation_permutation_importance_auroc": perm_report,
    }


def evaluate_repeated_cv_threshold_stability(train_val_df: pd.DataFrame) -> dict[str, Any]:
    """Run 5x5 Repeated Stratified CV strictly on Train+Val (n = 2,355, ZERO test usage) for Youden vs 0.50 vs F1."""

    X = train_val_df[ALL_FEATURES]
    y = train_val_df["glycemic_alteration_hba1c"].to_numpy()
    ages = train_val_df["age_years"].to_numpy()

    rskf = RepeatedStratifiedKFold(n_splits=5, n_repeats=5, random_state=RANDOM_STATE)
    fold_records: dict[str, list[dict[str, float]]] = {
        "fixed_0_50": [],
        "cv_youden_j": [],
        "cv_balanced_sens_spec": [],
        "cv_f1_max": [],
    }
    youden_thresholds: list[float] = []
    older_spec_by_strategy: dict[str, list[float]] = {k: [] for k in fold_records}
    young_sens_by_strategy: dict[str, list[float]] = {k: [] for k in fold_records}

    for tr_idx, va_idx in rskf.split(X, y):
        X_tr, y_tr = X.iloc[tr_idx], y[tr_idx]
        X_va, y_va = X.iloc[va_idx], y[va_idx]
        age_va = ages[va_idx]

        # Inner split of tr_idx (80/20) solely to pick fold thresholds without touching va_idx
        tr_sub, thr_sub = train_test_split(
            np.arange(len(tr_idx)),
            test_size=0.20,
            stratify=y_tr,
            random_state=RANDOM_STATE,
        )
        pipe = Pipeline(
            [
                ("preprocess", build_preprocessor(NUMERIC_FEATURES, CATEGORICAL_FEATURES, scale=True)),
                ("classifier", LogisticRegression(C=1.0, max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE)),
            ]
        )
        cal = CalibratedClassifierCV(estimator=pipe, method="sigmoid", cv=5)
        cal.fit(X_tr.iloc[tr_sub], y_tr[tr_sub])

        p_thr = cal.predict_proba(X_tr.iloc[thr_sub])[:, 1]
        derived = derive_validation_thresholds(y_tr[thr_sub], p_thr)
        youden_thresholds.append(derived["val_youden_j"]["threshold"])

        p_va = cal.predict_proba(X_va)[:, 1]
        strat_thrs = {
            "fixed_0_50": 0.50,
            "cv_youden_j": derived["val_youden_j"]["threshold"],
            "cv_balanced_sens_spec": derived["val_balanced_sens_spec"]["threshold"],
            "cv_f1_max": derived["val_f1_max"]["threshold"],
        }

        for s_name, s_thr in strat_thrs.items():
            m = compute_full_metrics(y_va, p_va, threshold=s_thr)
            fold_records[s_name].append(
                {
                    "auroc": float(m["auroc"]),
                    "f1": float(m["f1"]),
                    "sensitivity": float(m["sensitivity"]),
                    "specificity": float(m["specificity"]),
                    "accuracy": float(m["accuracy"]),
                    "brier_score": float(m["brier_score"]),
                }
            )
            older_mask = age_va >= 60
            young_mask = (age_va >= 18) & (age_va <= 39)
            if older_mask.sum() > 0:
                older_spec_by_strategy[s_name].append(
                    float(compute_full_metrics(y_va[older_mask], p_va[older_mask], threshold=s_thr)["specificity"])
                )
            if young_mask.sum() > 0:
                young_sens_by_strategy[s_name].append(
                    float(compute_full_metrics(y_va[young_mask], p_va[young_mask], threshold=s_thr)["sensitivity"])
                )

    summary: dict[str, Any] = {
        "protocol": "5x5 Repeated Stratified CV estrictamente en Train+Val (n = 2,355; sin usar conjunto de prueba)",
        "youden_threshold_mean": round(float(np.mean(youden_thresholds)), 4),
        "youden_threshold_std": round(float(np.std(youden_thresholds)), 4),
        "strategies": {},
    }
    for s_name, recs in fold_records.items():
        summary["strategies"][s_name] = {
            metric: {
                "mean": round(float(np.mean([r[metric] for r in recs])), 4),
                "std": round(float(np.std([r[metric] for r in recs])), 4),
            }
            for metric in ("auroc", "f1", "sensitivity", "specificity", "accuracy", "brier_score")
        }
        summary["strategies"][s_name]["age_ge60_specificity_mean"] = round(
            float(np.mean(older_spec_by_strategy[s_name])), 4
        )
        summary["strategies"][s_name]["age_18_39_sensitivity_mean"] = round(
            float(np.mean(young_sens_by_strategy[s_name])), 4
        )
    return summary


def save_diagnostic_plots(
    val_df: pd.DataFrame,
    y_val: np.ndarray,
    p_val: np.ndarray,
    val_thresholds: dict[str, dict[str, float]],
    age_cal_val: dict[str, Any],
) -> list[str]:
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []

    # Plot 1: Validation threshold trade-off (Sensitivity, Specificity, F1, Youden's J)
    grid = np.linspace(0.15, 0.75, 121)
    sens_list, spec_list, f1_list, youden_list = [], [], [], []
    for thr in grid:
        yp = (p_val >= thr).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_val, yp, labels=[0, 1]).ravel()
        se = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        sp = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        sens_list.append(se)
        spec_list.append(sp)
        f1_list.append(float(f1_score(y_val, yp, zero_division=0)))
        youden_list.append(se + sp - 1.0)

    plt.figure(figsize=(8.2, 5.2))
    plt.plot(grid, sens_list, label="Sensibilidad (Recall)", linewidth=2)
    plt.plot(grid, spec_list, label="Especificidad", linewidth=2)
    plt.plot(grid, f1_list, label="F1-score", linewidth=2)
    plt.plot(grid, youden_list, label="Índice de Youden (J)", linestyle="--", linewidth=1.8)
    for label, key, color in [
        ("F1-max val", "val_f1_max", "#DC2626"),
        ("Youden J val", "val_youden_j", "#0D9488"),
        ("Umbral 0.50", "fixed_0_50", "#1D4ED8"),
    ]:
        t = val_thresholds[key]["threshold"]
        plt.axvline(t, color=color, linestyle=":", linewidth=1.6, label=f"{label} ({t:.3f})")
    plt.title("Compromiso Sensibilidad / Especificidad / F1 en Validación (Logistic Regression cal.)")
    plt.xlabel("Umbral de decisión (probabilidad calibrada)")
    plt.ylabel("Métrica")
    plt.legend(loc="best", fontsize=8.5, ncol=2)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    p1 = PLOTS_DIR / "threshold_tradeoff_validation.png"
    plt.savefig(p1, dpi=150)
    plt.close()
    saved.append(str(p1.relative_to(REPO_ROOT)).replace("\\", "/"))

    # Plot 2: Age-group predicted probability distribution vs observed prevalence (root-cause plot)
    bands = ["18-39", "40-59", "60-79", "80_top_coded"]
    band_labels = ["18–39", "40–59", "60–79", "80 (≥80)"]
    age = val_df["age_years"].to_numpy()
    masks = [
        (age >= 18) & (age <= 39),
        (age >= 40) & (age <= 59),
        (age >= 60) & (age <= 79),
        age >= 80,
    ]
    data_boxes = [p_val[m] for m in masks]
    obs_prevs = [age_cal_val[b]["observed_prevalence"] for b in bands]
    mean_preds = [age_cal_val[b]["mean_predicted_prob"] for b in bands]

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
    axes[0].boxplot(data_boxes, tick_labels=band_labels, patch_artist=True)
    axes[0].axhline(val_thresholds["val_f1_max"]["threshold"], color="#DC2626", linestyle="--", label=f"F1-max ({val_thresholds['val_f1_max']['threshold']:.3f})")
    axes[0].axhline(val_thresholds["val_youden_j"]["threshold"], color="#0D9488", linestyle="-.", label=f"Youden J ({val_thresholds['val_youden_j']['threshold']:.3f})")
    axes[0].axhline(0.50, color="#1D4ED8", linestyle=":", label="0.50")
    axes[0].set_title("Distribución de probabilidades por edad (Validación)")
    axes[0].set_xlabel("Grupo etario (años)")
    axes[0].set_ylabel("Probabilidad calibrada predicha")
    axes[0].legend(fontsize=8.5)
    axes[0].grid(True, alpha=0.3)

    x = np.arange(len(bands))
    width = 0.36
    axes[1].bar(x - width / 2, obs_prevs, width, label="Prevalencia observada (HbA1c ≥ 5.7 %)", color="#0B2545")
    axes[1].bar(x + width / 2, mean_preds, width, label="Probabilidad media predicha", color="#0D9488")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(band_labels)
    axes[1].set_ylim(0, 0.75)
    axes[1].set_title("Calibración por grupo etario (Validación)")
    axes[1].set_xlabel("Grupo etario (años)")
    axes[1].set_ylabel("Proporción / Probabilidad media")
    axes[1].legend(fontsize=8.5)
    axes[1].grid(True, axis="y", alpha=0.3)

    plt.tight_layout()
    p2 = PLOTS_DIR / "age_group_calibration_and_probs.png"
    plt.savefig(p2, dpi=150)
    plt.close()
    saved.append(str(p2.relative_to(REPO_ROOT)).replace("\\", "/"))

    return saved


def run_diagnostics() -> dict[str, Any]:
    df, _ = prepare_modeling_dataframe()

    # Exact reproducible split matching train_lab_nhanes_model.py (seed 42)
    train_val_df, test_df = train_test_split(
        df,
        test_size=0.20,
        stratify=df["glycemic_alteration_hba1c"],
        random_state=RANDOM_STATE,
    )
    train_df, val_df = train_test_split(
        train_val_df,
        test_size=0.25,
        stratify=train_val_df["glycemic_alteration_hba1c"],
        random_state=RANDOM_STATE,
    )

    # Load frozen candidate artifact exported in previous step (ZERO refitting on test)
    candidate_path = MODEL_OUTPUT_DIR / "lab_model_v1.0.0.joblib"
    bundle = joblib.load(candidate_path)
    frozen_model = bundle["estimator"]

    # Fit Age+Sex baseline strictly on Train for paired bootstrap comparison
    age_sex_baseline = Pipeline(
        [
            ("preprocess", build_preprocessor(["age_years"], ["sex"], scale=True)),
            ("classifier", LogisticRegression(max_iter=1000, random_state=RANDOM_STATE)),
        ]
    )
    age_sex_baseline.fit(train_df[["age_years", "sex"]], train_df["glycemic_alteration_hba1c"].to_numpy())

    X_val, y_val = val_df[ALL_FEATURES], val_df["glycemic_alteration_hba1c"].to_numpy()
    X_test, y_test = test_df[ALL_FEATURES], test_df["glycemic_alteration_hba1c"].to_numpy()

    p_val = frozen_model.predict_proba(X_val)[:, 1]
    p_val_base = age_sex_baseline.predict_proba(val_df[["age_years", "sex"]])[:, 1]
    p_test = frozen_model.predict_proba(X_test)[:, 1]
    p_test_base = age_sex_baseline.predict_proba(test_df[["age_years", "sex"]])[:, 1]

    # 1. Alternative thresholds derived STRICTLY on Validation
    val_thresholds = derive_validation_thresholds(y_val, p_val)
    thr_values = {k: v["threshold"] for k, v in val_thresholds.items()}

    # 2. Validation evaluation across all candidate thresholds + Age/Sex calibration
    val_by_threshold = {
        k: compute_full_metrics(y_val, p_val, threshold=t)
        for k, t in thr_values.items()
    }
    age_cal_val = evaluate_age_group_calibration_and_thresholds(val_df, y_val, p_val, thr_values)
    sex_val = evaluate_sex_subgroups(val_df, y_val, p_val, thr_values)

    # 3. Independent 5x5 Repeated Stratified CV on Train+Val (n = 2,355; zero test leakage)
    repeated_cv = evaluate_repeated_cv_threshold_stability(train_val_df)

    # 4. Feature influence (standardized LR coefficients, Odds Ratios, Val permutation importance)
    feature_influence = compute_feature_influence(train_df, val_df, frozen_model)

    # 5. Bootstrap 95% CIs on Validation (and reference read-only audit on frozen Test with caveat)
    youden_thr = val_thresholds["val_youden_j"]["threshold"]
    val_bootstrap_ci = bootstrap_metrics_ci(
        y_val, p_val, p_val_base, threshold=youden_thr, n_bootstrap=2000, seed=RANDOM_STATE
    )
    test_bootstrap_ci_youden = bootstrap_metrics_ci(
        y_test, p_test, p_test_base, threshold=youden_thr, n_bootstrap=2000, seed=RANDOM_STATE
    )
    test_by_threshold_readonly = {
        k: compute_full_metrics(y_test, p_test, threshold=t, sample_weight=test_df["sample_weight_fasting"].to_numpy())
        for k, t in thr_values.items()
    }
    age_cal_test_readonly = evaluate_age_group_calibration_and_thresholds(test_df, y_test, p_test, thr_values)
    sex_test_readonly = evaluate_sex_subgroups(test_df, y_test, p_test, thr_values)

    # 6. Save diagnostic plots (strictly from Validation split so Test is not used visually for tuning)
    plots = save_diagnostic_plots(val_df, y_val, p_val, val_thresholds, age_cal_val)

    diagnostics = {
        "model_name": bundle["model_name"],
        "model_version": bundle["model_version"],
        "selected_algorithm": bundle["selected_algorithm"],
        "evaluation_integrity_note": (
            "Ningún peso ni hiperparámetro fue reajustado usando el conjunto de prueba. "
            "Los umbrales alternativos (Youden J, Sens≈Esp, 0.50) se derivaron exclusivamente en Validación (n=589) "
            "y su estabilidad se verificó mediante 5x5 Repeated Stratified CV en Train+Val (n=2,355). "
            "Las métricas de referencia en el conjunto de prueba congelado se reportan con la salvedad metodológica "
            "de que dicho split ya había sido inspeccionado una vez en la evaluación preliminar."
        ),
        "validation_thresholds_derived": val_thresholds,
        "validation_metrics_by_threshold": val_by_threshold,
        "validation_bootstrap_95ci_at_youden": val_bootstrap_ci,
        "repeated_5x5_cv_train_val_n2355": repeated_cv,
        "feature_influence": feature_influence,
        "age_group_calibration_and_subgroups_validation": age_cal_val,
        "sex_subgroups_validation": sex_val,
        "frozen_test_readonly_reference_by_threshold": test_by_threshold_readonly,
        "frozen_test_bootstrap_95ci_at_youden": test_bootstrap_ci_youden,
        "frozen_test_age_group_calibration_readonly": age_cal_test_readonly,
        "frozen_test_sex_subgroups_readonly": sex_test_readonly,
        "diagnostic_plots": plots,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }

    DIAGNOSTICS_JSON.write_text(json.dumps(diagnostics, indent=2, ensure_ascii=False), encoding="utf-8")
    return diagnostics


def main() -> int:
    diag = run_diagnostics()
    compact = {
        "validation_thresholds": diag["validation_thresholds_derived"],
        "repeated_5x5_cv": diag["repeated_5x5_cv_train_val_n2355"],
        "feature_influence": diag["feature_influence"],
        "val_ci_youden": diag["validation_bootstrap_95ci_at_youden"],
        "test_ci_youden": diag["frozen_test_bootstrap_95ci_at_youden"],
        "val_age_summary": {
            k: {
                "n": v["n"],
                "obs_prev": v["observed_prevalence"],
                "mean_pred": v["mean_predicted_prob"],
                "ece": v["ece"],
                "within_auroc": v["within_band_auroc"],
                "min_p": v["prob_quantiles"]["min"],
                "median_p": v["prob_quantiles"]["median"],
                "max_p": v["prob_quantiles"]["max"],
                "sens_spec_f1max": (v["by_threshold"]["val_f1_max"]["sensitivity"], v["by_threshold"]["val_f1_max"]["specificity"]),
                "sens_spec_youden": (v["by_threshold"]["val_youden_j"]["sensitivity"], v["by_threshold"]["val_youden_j"]["specificity"]),
                "sens_spec_050": (v["by_threshold"]["fixed_0_50"]["sensitivity"], v["by_threshold"]["fixed_0_50"]["specificity"]),
            }
            for k, v in diag["age_group_calibration_and_subgroups_validation"].items()
        },
        "test_age_summary": {
            k: {
                "n": v["n"],
                "obs_prev": v["observed_prevalence"],
                "mean_pred": v["mean_predicted_prob"],
                "ece": v["ece"],
                "within_auroc": v["within_band_auroc"],
                "sens_spec_youden": (v["by_threshold"]["val_youden_j"]["sensitivity"], v["by_threshold"]["val_youden_j"]["specificity"]),
                "sens_spec_050": (v["by_threshold"]["fixed_0_50"]["sensitivity"], v["by_threshold"]["fixed_0_50"]["specificity"]),
            }
            for k, v in diag["frozen_test_age_group_calibration_readonly"].items()
        },
        "plots": diag["diagnostic_plots"],
    }
    print("LAB_DIAGNOSTICS_OK:")
    print(json.dumps(compact, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
