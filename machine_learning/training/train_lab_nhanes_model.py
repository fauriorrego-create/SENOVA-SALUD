"""Real local training and evaluation of Sanova laboratory ML candidates on CDC NHANES 2021–2023.

Runs under Python 3.14.8 + Scikit-learn 1.9.1 using Option B approved predictors:
  - total_cholesterol (LBXTC, mg/dL)
  - triglycerides (LBXTLG, mg/dL, fasting >= 8 h)
  - serum_creatinine (LBXSCR, mg/dL)
  - age_years (RIDAGEYR, adults >= 18; top-coded at 80 in NHANES)
  - sex (RIAGENDR: male / female)

Target (external label, strictly excluded from predictors):
  - glycemic_alteration_hba1c = (LBXGH >= 5.7)

Fasting glucose (LBXGLU) and HbA1c (LBXGH) are STRICTLY excluded from predictors.
Exports candidate Joblib artifact (gitignored) + JSON manifest with SHA-256 + PNG plots for review.
"""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import sys
from typing import Any

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from machine_learning.training.download_nhanes_2021_2023 import (
    DEFAULT_DATASET_DIR,
    NHANES_CYCLE,
    load_and_audit_nhanes_cohort,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
MODEL_OUTPUT_DIR = REPO_ROOT / "machine_learning" / "models"
DOCS_MODELS_DIR = REPO_ROOT / "docs" / "models"
PLOTS_DIR = DOCS_MODELS_DIR / "plots" / "lab_v1.0.0"

NUMERIC_FEATURES = [
    "total_cholesterol",
    "triglycerides",
    "serum_creatinine",
    "age_years",
]
CATEGORICAL_FEATURES = ["sex"]
ALL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
FORBIDDEN_PREDICTORS = frozenset({"LBXGH", "LBXGLU", "hba1c", "fasting_glucose", "glycemic_alteration_hba1c"})
RANDOM_STATE = 42
MODEL_VERSION = "1.0.0"


def prepare_modeling_dataframe(dataset_dir: Path = DEFAULT_DATASET_DIR) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Build clean adult fasting modeling table from real CDC NHANES 2021–2023 files."""

    cohort, raw_audit = load_and_audit_nhanes_cohort(dataset_dir)
    df = pd.DataFrame(
        {
            "SEQN": cohort["SEQN"].astype(int),
            "total_cholesterol": pd.to_numeric(cohort["LBXTC"], errors="coerce"),
            "triglycerides": pd.to_numeric(cohort["LBXTLG"], errors="coerce"),
            "serum_creatinine": pd.to_numeric(cohort["LBXSCR"], errors="coerce"),
            "age_years": pd.to_numeric(cohort["RIDAGEYR"], errors="coerce"),
            "sex": cohort["RIAGENDR"].map({1.0: "male", 2.0: "female"}),
            "hba1c_pct": pd.to_numeric(cohort["LBXGH"], errors="coerce"),
            "fasting_hours": pd.to_numeric(cohort["PHAFSTHR"], errors="coerce"),
            "sample_weight_fasting": pd.to_numeric(cohort["WTSAF2YR"], errors="coerce"),
        }
    )

    assert not df["SEQN"].duplicated().any(), "Se detectaron duplicados de SEQN."
    assert df["age_years"].min() >= 18, "Se detectaron registros menores de 18 años."
    assert df["hba1c_pct"].notna().all(), "Se detectaron valores nulos en la etiqueta HbA1c."

    zero_weight_count = int((df["sample_weight_fasting"] <= 0).sum())
    df["glycemic_alteration_hba1c"] = (df["hba1c_pct"] >= 5.7).astype(int)

    # Leakage assertion: neither HbA1c nor fasting glucose may appear in feature columns
    assert FORBIDDEN_PREDICTORS.isdisjoint(set(ALL_FEATURES))

    top_coded_count = int((df["age_years"] >= 80).sum())
    eda = {
        "nhanes_cycle": NHANES_CYCLE,
        "raw_audit": raw_audit,
        "modeling_rows": int(len(df)),
        "unique_seqn": int(df["SEQN"].nunique()),
        "positive_count": int(df["glycemic_alteration_hba1c"].sum()),
        "negative_count": int((df["glycemic_alteration_hba1c"] == 0).sum()),
        "positive_prevalence": round(float(df["glycemic_alteration_hba1c"].mean()), 4),
        "weighted_positive_prevalence": round(
            float(
                np.average(
                    df["glycemic_alteration_hba1c"],
                    weights=np.maximum(df["sample_weight_fasting"].fillna(0.0), 0.0),
                )
            ),
            4,
        ),
        "zero_or_missing_fasting_weight_rows": zero_weight_count,
        "age_min": int(df["age_years"].min()),
        "age_max_top_coded": int(df["age_years"].max()),
        "age_ge80_top_coded_rows": top_coded_count,
        "age_ge80_top_coded_pct": round(top_coded_count / len(df) * 100, 2),
        "sex_distribution": df["sex"].value_counts().to_dict(),
        "missing_predictor_counts": {col: int(df[col].isna().sum()) for col in ALL_FEATURES},
        "numeric_summary": {
            col: {
                "mean": round(float(df[col].mean()), 3),
                "std": round(float(df[col].std()), 3),
                "median": round(float(df[col].median()), 3),
                "p05": round(float(df[col].quantile(0.05)), 3),
                "p95": round(float(df[col].quantile(0.95)), 3),
            }
            for col in NUMERIC_FEATURES
        },
    }
    return df, eda


def build_preprocessor(numeric_cols: list[str], categorical_cols: list[str], scale: bool) -> ColumnTransformer:
    num_steps: list[tuple[str, Any]] = [("imputer", SimpleImputer(strategy="median"))]
    if scale:
        num_steps.append(("scaler", StandardScaler()))
    transformers: list[tuple[str, Any, list[str]]] = [("num", Pipeline(num_steps), numeric_cols)]
    if categorical_cols:
        cat_pipe = Pipeline(
            [
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
            ]
        )
        transformers.append(("cat", cat_pipe, categorical_cols))
    return ColumnTransformer(transformers=transformers, remainder="drop")


def compute_full_metrics(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = 0.5,
    sample_weight: np.ndarray | None = None,
) -> dict[str, Any]:
    yt = np.asarray(y_true, dtype=int)
    yp_prob = np.clip(np.asarray(y_prob, dtype=float), 0.0, 1.0)
    yp = (yp_prob >= threshold).astype(int)

    has_two = len(np.unique(yt)) == 2
    tn, fp, fn, tp = confusion_matrix(yt, yp, labels=[0, 1]).ravel()
    sensitivity = float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0
    specificity = float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0

    out: dict[str, Any] = {
        "n": int(len(yt)),
        "prevalence": round(float(yt.mean()), 4),
        "threshold": round(float(threshold), 4),
        "auroc": round(float(roc_auc_score(yt, yp_prob)), 4) if has_two else None,
        "pr_auc": round(float(average_precision_score(yt, yp_prob)), 4) if has_two else None,
        "f1": round(float(f1_score(yt, yp, zero_division=0)), 4),
        "accuracy": round(float(accuracy_score(yt, yp)), 4),
        "precision": round(float(precision_score(yt, yp, zero_division=0)), 4),
        "recall": round(float(recall_score(yt, yp, zero_division=0)), 4),
        "sensitivity": round(sensitivity, 4),
        "specificity": round(specificity, 4),
        "brier_score": round(float(brier_score_loss(yt, yp_prob)), 4),
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }

    if sample_weight is not None and has_two:
        w = np.asarray(sample_weight, dtype=float)
        valid_w = w > 0
        if valid_w.sum() >= 10 and len(np.unique(yt[valid_w])) == 2:
            out["weighted_auroc_wtsaf2yr"] = round(
                float(roc_auc_score(yt[valid_w], yp_prob[valid_w], sample_weight=w[valid_w])), 4
            )
            out["weighted_accuracy_wtsaf2yr"] = round(
                float(accuracy_score(yt[valid_w], yp[valid_w], sample_weight=w[valid_w])), 4
            )
            out["weighted_brier_wtsaf2yr"] = round(
                float(brier_score_loss(yt[valid_w], yp_prob[valid_w], sample_weight=w[valid_w])), 4
            )
    return out


def select_validation_threshold(y_val: np.ndarray, val_prob: np.ndarray) -> float:
    """Tune binary threshold strictly on the validation set maximizing F1 (never using test)."""

    best_thr, best_f1 = 0.5, -1.0
    for thr in np.linspace(0.20, 0.75, 111):
        score = float(f1_score(y_val, (val_prob >= float(thr)).astype(int), zero_division=0))
        if score > best_f1:
            best_f1 = score
            best_thr = float(thr)
    return round(best_thr, 4)


def compute_subgroup_metrics(
    test_df: pd.DataFrame,
    y_test: np.ndarray,
    y_prob: np.ndarray,
    threshold: float,
) -> dict[str, dict[str, Any]]:
    subgroups: dict[str, dict[str, Any]] = {"by_sex": {}, "by_age_group": {}}

    for sex_label in ("male", "female"):
        mask = (test_df["sex"] == sex_label).to_numpy()
        if mask.sum() > 0:
            subgroups["by_sex"][sex_label] = compute_full_metrics(y_test[mask], y_prob[mask], threshold)

    age = test_df["age_years"].to_numpy()
    age_bins = [
        ("18-39", (age >= 18) & (age <= 39)),
        ("40-59", (age >= 40) & (age <= 59)),
        ("60-79", (age >= 60) & (age <= 79)),
        ("80_top_coded", age >= 80),
    ]
    for label, mask in age_bins:
        if mask.sum() > 0:
            subgroups["by_age_group"][label] = compute_full_metrics(y_test[mask], y_prob[mask], threshold)

    return subgroups


def save_evaluation_plots(
    y_test: np.ndarray,
    model_test_probs: dict[str, np.ndarray],
    selected_name: str,
    selected_threshold: float,
) -> list[str]:
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []

    display_names = {
        "logistic_regression": "Logistic Regression (cal.)",
        "random_forest": "Random Forest (cal.)",
        "hist_gradient_boosting": "HistGradientBoosting (cal.)",
        "baseline_age_sex_logreg": "Base: Solo Edad + Sexo",
    }

    # 1. ROC Curve
    plt.figure(figsize=(7.5, 6))
    for key, probs in model_test_probs.items():
        if key.startswith("dummy_"):
            continue
        fpr, tpr, _ = roc_curve(y_test, probs)
        auc_v = roc_auc_score(y_test, probs)
        ls = "--" if key.startswith("baseline_") else "-"
        lw = 2.4 if key == selected_name else 1.7
        plt.plot(fpr, tpr, linestyle=ls, linewidth=lw, label=f"{display_names.get(key, key)} (AUROC={auc_v:.4f})")
    plt.plot([0, 1], [0, 1], "k:", alpha=0.5, label="Azar (AUROC=0.5000)")
    plt.title("Curva ROC — Prueba independiente (CDC NHANES 2021–2023, HbA1c ≥ 5.7 %)")
    plt.xlabel("Tasa de falsos positivos (1 - Especificidad)")
    plt.ylabel("Sensibilidad (Recall)")
    plt.legend(loc="lower right", fontsize=9)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    roc_path = PLOTS_DIR / "roc_curve_test.png"
    plt.savefig(roc_path, dpi=150)
    plt.close()
    saved.append(str(roc_path.relative_to(REPO_ROOT)).replace("\\", "/"))

    # 2. Precision-Recall Curve
    plt.figure(figsize=(7.5, 6))
    prevalence = float(y_test.mean())
    for key, probs in model_test_probs.items():
        if key.startswith("dummy_"):
            continue
        prec, rec, _ = precision_recall_curve(y_test, probs)
        ap = average_precision_score(y_test, probs)
        ls = "--" if key.startswith("baseline_") else "-"
        lw = 2.4 if key == selected_name else 1.7
        plt.plot(rec, prec, linestyle=ls, linewidth=lw, label=f"{display_names.get(key, key)} (PR-AUC={ap:.4f})")
    plt.axhline(prevalence, color="gray", linestyle=":", label=f"Prevalencia base ({prevalence:.4f})")
    plt.title("Curva Precision-Recall — Prueba independiente (NHANES 2021–2023)")
    plt.xlabel("Sensibilidad (Recall)")
    plt.ylabel("Precisión")
    plt.legend(loc="lower left", fontsize=9)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    pr_path = PLOTS_DIR / "pr_curve_test.png"
    plt.savefig(pr_path, dpi=150)
    plt.close()
    saved.append(str(pr_path.relative_to(REPO_ROOT)).replace("\\", "/"))

    # 3. Calibration Curve
    plt.figure(figsize=(7.5, 6))
    for key in ("logistic_regression", "random_forest", "hist_gradient_boosting", "baseline_age_sex_logreg"):
        if key not in model_test_probs:
            continue
        probs = model_test_probs[key]
        frac_pos, mean_pred = calibration_curve(y_test, probs, n_bins=10, strategy="quantile")
        brier = brier_score_loss(y_test, probs)
        ls = "--" if key.startswith("baseline_") else "-"
        plt.plot(mean_pred, frac_pos, marker="o", linestyle=ls, label=f"{display_names.get(key, key)} (Brier={brier:.4f})")
    plt.plot([0, 1], [0, 1], "k:", alpha=0.5, label="Calibración perfecta")
    plt.title("Curva de calibración — Prueba independiente (NHANES 2021–2023)")
    plt.xlabel("Probabilidad predicha media")
    plt.ylabel("Frecuencia observada (HbA1c ≥ 5.7 %)")
    plt.legend(loc="upper left", fontsize=9)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    cal_path = PLOTS_DIR / "calibration_curve_test.png"
    plt.savefig(cal_path, dpi=150)
    plt.close()
    saved.append(str(cal_path.relative_to(REPO_ROOT)).replace("\\", "/"))

    # 4. Confusion Matrix of Selected Candidate
    sel_probs = model_test_probs[selected_name]
    sel_preds = (sel_probs >= selected_threshold).astype(int)
    cm = confusion_matrix(y_test, sel_preds, labels=[0, 1])
    fig, ax = plt.subplots(figsize=(5.5, 4.8))
    im = ax.imshow(cm, cmap="Blues")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax.set_title(f"Matriz de confusión — {display_names.get(selected_name, selected_name)}\n(Prueba independiente, umbral val={selected_threshold:.2f})")
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(["Pred: HbA1c < 5.7%", "Pred: HbA1c ≥ 5.7%"])
    ax.set_yticklabels(["Real: HbA1c < 5.7%", "Real: HbA1c ≥ 5.7%"])
    thresh_color = cm.max() / 2.0
    for i in range(2):
        for j in range(2):
            ax.text(
                j,
                i,
                f"{cm[i, j]:,}",
                ha="center",
                va="center",
                fontsize=12,
                fontweight="bold",
                color="white" if cm[i, j] > thresh_color else "black",
            )
    plt.tight_layout()
    cm_path = PLOTS_DIR / "confusion_matrix_test.png"
    plt.savefig(cm_path, dpi=150)
    plt.close()
    saved.append(str(cm_path.relative_to(REPO_ROOT)).replace("\\", "/"))

    return saved


def run_training() -> dict[str, Any]:
    df, eda = prepare_modeling_dataframe()

    # Independent stratified 60% train / 20% validation / 20% test split (zero overlap by SEQN)
    train_val_df, test_df = train_test_split(
        df,
        test_size=0.20,
        stratify=df["glycemic_alteration_hba1c"],
        random_state=RANDOM_STATE,
    )
    train_df, val_df = train_test_split(
        train_val_df,
        test_size=0.25,  # 0.25 * 0.80 = 0.20 of total
        stratify=train_val_df["glycemic_alteration_hba1c"],
        random_state=RANDOM_STATE,
    )

    assert set(train_df["SEQN"]).isdisjoint(set(val_df["SEQN"]))
    assert set(train_df["SEQN"]).isdisjoint(set(test_df["SEQN"]))
    assert set(val_df["SEQN"]).isdisjoint(set(test_df["SEQN"]))

    X_train, y_train = train_df[ALL_FEATURES], train_df["glycemic_alteration_hba1c"].to_numpy()
    X_val, y_val = val_df[ALL_FEATURES], val_df["glycemic_alteration_hba1c"].to_numpy()
    X_test, y_test = test_df[ALL_FEATURES], test_df["glycemic_alteration_hba1c"].to_numpy()
    w_test = test_df["sample_weight_fasting"].to_numpy()

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    # Candidate pipelines (preprocessing fitted strictly inside CV folds / train split)
    candidate_pipes: dict[str, Pipeline] = {
        "logistic_regression": Pipeline(
            [
                ("preprocess", build_preprocessor(NUMERIC_FEATURES, CATEGORICAL_FEATURES, scale=True)),
                (
                    "classifier",
                    LogisticRegression(
                        C=1.0,
                        max_iter=1000,
                        class_weight="balanced",
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
        "random_forest": Pipeline(
            [
                ("preprocess", build_preprocessor(NUMERIC_FEATURES, CATEGORICAL_FEATURES, scale=False)),
                (
                    "classifier",
                    RandomForestClassifier(
                        n_estimators=300,
                        max_depth=7,
                        min_samples_leaf=10,
                        class_weight="balanced_subsample",
                        random_state=RANDOM_STATE,
                        n_jobs=-1,
                    ),
                ),
            ]
        ),
        "hist_gradient_boosting": Pipeline(
            [
                ("preprocess", build_preprocessor(NUMERIC_FEATURES, CATEGORICAL_FEATURES, scale=False)),
                (
                    "classifier",
                    HistGradientBoostingClassifier(
                        max_iter=150,
                        max_depth=4,
                        learning_rate=0.04,
                        min_samples_leaf=25,
                        l2_regularization=1.0,
                        class_weight="balanced",
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
    }

    # Simple baselines for scientific comparison
    baselines: dict[str, Any] = {
        "dummy_most_frequent": DummyClassifier(strategy="most_frequent"),
        "dummy_stratified": DummyClassifier(strategy="stratified", random_state=RANDOM_STATE),
        "baseline_age_sex_logreg": Pipeline(
            [
                ("preprocess", build_preprocessor(["age_years"], ["sex"], scale=True)),
                ("classifier", LogisticRegression(max_iter=1000, random_state=RANDOM_STATE)),
            ]
        ),
    }

    cv_summary: dict[str, dict[str, float]] = {}
    val_summary: dict[str, dict[str, Any]] = {}
    test_summary: dict[str, dict[str, Any]] = {}
    fitted_calibrated: dict[str, Any] = {}
    val_thresholds: dict[str, float] = {}
    model_test_probs: dict[str, np.ndarray] = {}

    # Evaluate baselines first
    for b_name, b_model in baselines.items():
        if b_name == "baseline_age_sex_logreg":
            b_model.fit(train_df[["age_years", "sex"]], y_train)
            val_p = b_model.predict_proba(val_df[["age_years", "sex"]])[:, 1]
            test_p = b_model.predict_proba(test_df[["age_years", "sex"]])[:, 1]
        else:
            b_model.fit(X_train, y_train)
            val_p = b_model.predict_proba(X_val)[:, 1]
            test_p = b_model.predict_proba(X_test)[:, 1]
        val_summary[b_name] = compute_full_metrics(y_val, val_p, threshold=0.5)
        test_summary[b_name] = compute_full_metrics(y_test, test_p, threshold=0.5, sample_weight=w_test)
        model_test_probs[b_name] = test_p

    # Train, cross-validate, calibrate (on train only), tune threshold (on val only), and evaluate (on test)
    for name, pipe in candidate_pipes.items():
        cv_scores = cross_validate(
            pipe,
            X_train,
            y_train,
            cv=cv,
            scoring={
                "roc_auc": "roc_auc",
                "average_precision": "average_precision",
                "f1": "f1",
                "neg_brier": "neg_brier_score",
            },
            return_train_score=True,
        )
        cv_summary[name] = {
            "cv_auroc_mean": round(float(np.mean(cv_scores["test_roc_auc"])), 4),
            "cv_auroc_std": round(float(np.std(cv_scores["test_roc_auc"])), 4),
            "cv_pr_auc_mean": round(float(np.mean(cv_scores["test_average_precision"])), 4),
            "cv_f1_mean": round(float(np.mean(cv_scores["test_f1"])), 4),
            "cv_brier_uncalibrated_mean": round(float(-np.mean(cv_scores["test_neg_brier"])), 4),
            "train_auroc_mean": round(float(np.mean(cv_scores["train_roc_auc"])), 4),
            "overfit_gap_auroc": round(
                float(np.mean(cv_scores["train_roc_auc"]) - np.mean(cv_scores["test_roc_auc"])), 4
            ),
        }

        # Fit Platt/sigmoid probability calibration strictly on Train split via internal 5-fold CV
        calibrated = CalibratedClassifierCV(estimator=pipe, method="sigmoid", cv=5)
        calibrated.fit(X_train, y_train)
        fitted_calibrated[name] = calibrated

        val_prob = calibrated.predict_proba(X_val)[:, 1]
        thr_val = select_validation_threshold(y_val, val_prob)
        val_thresholds[name] = thr_val
        val_summary[name] = {
            "at_0_50": compute_full_metrics(y_val, val_prob, threshold=0.5),
            "at_val_tuned_threshold": compute_full_metrics(y_val, val_prob, threshold=thr_val),
        }

        test_prob = calibrated.predict_proba(X_test)[:, 1]
        model_test_probs[name] = test_prob
        test_summary[name] = {
            "at_0_50": compute_full_metrics(y_test, test_prob, threshold=0.5, sample_weight=w_test),
            "at_val_tuned_threshold": compute_full_metrics(y_test, test_prob, threshold=thr_val, sample_weight=w_test),
        }

    # Objective selection purely on Train-CV + Validation calibrated performance (NEVER touching Test):
    # Primary: highest Validation AUROC; tie-breakers: lowest Validation Brier score, smallest CV overfit gap.
    selected_name = sorted(
        candidate_pipes.keys(),
        key=lambda k: (
            val_summary[k]["at_0_50"]["auroc"],
            -val_summary[k]["at_0_50"]["brier_score"],
            -cv_summary[k]["overfit_gap_auroc"],
        ),
        reverse=True,
    )[0]

    selected_model = fitted_calibrated[selected_name]
    selected_thr = val_thresholds[selected_name]
    selected_test_prob = model_test_probs[selected_name]
    subgroups = compute_subgroup_metrics(test_df, y_test, selected_test_prob, threshold=selected_thr)

    # Save real PNG evaluation charts
    plot_files = save_evaluation_plots(
        y_test=y_test,
        model_test_probs=model_test_probs,
        selected_name=selected_name,
        selected_threshold=selected_thr,
    )

    # Export candidate model artifact via Joblib (gitignored in machine_learning/models/)
    MODEL_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    artifact_filename = f"lab_model_v{MODEL_VERSION}.joblib"
    artifact_path = MODEL_OUTPUT_DIR / artifact_filename
    bundle = {
        "estimator": selected_model,
        "model_name": "sanova_lab_hba1c_pattern_nhanes",
        "model_version": MODEL_VERSION,
        "selected_algorithm": selected_name,
        "numeric_features": NUMERIC_FEATURES,
        "categorical_features": CATEGORICAL_FEATURES,
        "decision_threshold_val_tuned": selected_thr,
        "calibrated_probabilities": True,
        "calibration_method": "sigmoid",
        "supported_age_range_uncensored": [18, 79],
        "nhanes_age_top_code": 80,
        "target_definition": "HbA1c (LBXGH) >= 5.7 %",
    }
    joblib.dump(bundle, artifact_path, compress=3)

    hasher = hashlib.sha256()
    with artifact_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    artifact_sha256 = hasher.hexdigest()

    # Load NHANES source hashes if generated by download script
    sources_meta_path = DEFAULT_DATASET_DIR / "nhanes_2021_2023_sources.json"
    source_files_meta = (
        json.loads(sources_meta_path.read_text(encoding="utf-8"))
        if sources_meta_path.is_file()
        else {}
    )

    # Compute real gain over Age+Sex baseline to report predictive utility honestly
    sel_test_auroc = test_summary[selected_name]["at_val_tuned_threshold"]["auroc"]
    base_age_sex_auroc = test_summary["baseline_age_sex_logreg"]["auroc"]
    auroc_gain_over_age_sex = round(float(sel_test_auroc - base_age_sex_auroc), 4)

    manifest = {
        "model_name": "sanova_lab_hba1c_pattern_nhanes",
        "model_version": MODEL_VERSION,
        "status": "candidate_pending_human_approval",
        "approved_for_production": False,
        "selected_algorithm": selected_name,
        "selection_criterion": (
            "Mayor AUROC en validación calibrada (sin usar prueba); desempate por menor Brier Score "
            "en validación y menor brecha de sobreajuste en validación cruzada."
        ),
        "target": {
            "name": "glycemic_alteration_hba1c",
            "definition": "Etiqueta externa binaria LBXGH (HbA1c) >= 5.7 % (criterio ADA orientativo).",
            "excluded_leakage_variables": ["LBXGH (HbA1c)", "LBXGLU (Glucosa en ayunas)"],
            "non_diagnostic_notice": (
                "Identificación orientativa de patrones asociados con HbA1c elevada; NO es diagnóstico "
                "de diabetes ni predicción de riesgo futuro."
            ),
        },
        "predictors": {
            "numeric": [
                {"name": "total_cholesterol", "nhanes_var": "LBXTC", "unit": "mg/dL"},
                {"name": "triglycerides", "nhanes_var": "LBXTLG", "unit": "mg/dL"},
                {"name": "serum_creatinine", "nhanes_var": "LBXSCR", "unit": "mg/dL"},
                {"name": "age_years", "nhanes_var": "RIDAGEYR", "unit": "años (18–79 exactas; 80 = censurado ≥80)"},
            ],
            "categorical": [
                {"name": "sex", "nhanes_var": "RIAGENDR", "categories": ["male", "female"]},
            ],
        },
        "artifact": {
            "filename": artifact_filename,
            "local_candidate_path": f"machine_learning/models/{artifact_filename}",
            "target_storage_bucket": "sanova-models",
            "target_storage_object_path": f"lab/v{MODEL_VERSION}/{artifact_filename}",
            "size_bytes": artifact_path.stat().st_size,
            "sha256": artifact_sha256,
            "calibrated_probabilities": True,
            "calibration_method": "sigmoid",
            "decision_threshold_val_tuned": selected_thr,
        },
        "runtime_environment": {
            "python_version": platform.python_version(),
            "scikit_learn": sklearn.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "joblib": joblib.__version__,
            "matplotlib": matplotlib.__version__,
        },
        "dataset": {
            "name": "CDC NHANES August 2021–August 2023",
            "license": "Dominio público (CDC / NCHS, EE. UU., anonimizado SEQN)",
            "source_files": source_files_meta,
            "eda": eda,
            "splits": {
                "strategy": "Stratified 60/20/20 (cero solapamiento de SEQN)",
                "train_rows": int(len(train_df)),
                "val_rows": int(len(val_df)),
                "test_rows": int(len(test_df)),
            },
        },
        "cv_comparison_train_5fold": cv_summary,
        "validation_comparison": val_summary,
        "independent_test_comparison": test_summary,
        "auroc_gain_over_age_sex_baseline": auroc_gain_over_age_sex,
        "subgroup_performance_test": subgroups,
        "plots": plot_files,
        "limitations": [
            "CDC NHANES representa población civil no institucionalizada de Estados Unidos; existen diferencias genéticas, dietarias, de altitud y socioeconómicas respecto a la población colombiana.",
            "NHANES censura/agrupa todas las edades ≥ 80 años en el valor 80 (RIDAGEYR=80); el modelo NO debe extrapolarse por encima de 80 años ni aplicarse a menores de 18 años o gestantes.",
            "En el ciclo 2021–2023 el método analítico de triglicéridos cambió respecto a ciclos previos (variable LBXTLG en submuestra de ayuno ≥ 8 h).",
            "Al excluir deliberadamente la glucosa en ayunas para evitar fuga co-diagnóstica, la señal predictiva de lípidos, creatinina, edad y sexo es moderada y puramente orientativa.",
            "No sustituye la medición directa de HbA1c, las reglas deterministas de glucosa en ayunas ni el criterio de un profesional de la salud.",
        ],
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }

    DOCS_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = DOCS_MODELS_DIR / f"lab_model_v{MODEL_VERSION}_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest


def main() -> int:
    manifest = run_training()
    summary = {
        "selected_algorithm": manifest["selected_algorithm"],
        "artifact_size_bytes": manifest["artifact"]["size_bytes"],
        "artifact_sha256": manifest["artifact"]["sha256"],
        "decision_threshold_val_tuned": manifest["artifact"]["decision_threshold_val_tuned"],
        "auroc_gain_over_age_sex_baseline": manifest["auroc_gain_over_age_sex_baseline"],
        "splits": manifest["dataset"]["splits"],
        "cv_comparison": manifest["cv_comparison_train_5fold"],
        "test_comparison": manifest["independent_test_comparison"],
        "subgroups": manifest["subgroup_performance_test"],
        "plots": manifest["plots"],
    }
    print("LAB_NHANES_TRAINING_OK:")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
