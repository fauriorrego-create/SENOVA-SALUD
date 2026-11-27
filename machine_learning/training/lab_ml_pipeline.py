"""Reproducible Scikit-learn benchmark and export pipeline for Sanova laboratory ML (T11/T16/T17).

Compares Logistic Regression, Random Forest, and HistGradientBoosting with train-only
preprocessing (zero data leakage), stratified cross-validation, optional probability calibration,
independent test evaluation, objective model selection, and Joblib + SHA-256 export.

NOTE: Do NOT train or export production models until the dataset, target definition, and
predictor set (aligned with Sanova's real form) are formally approved by the team.
"""

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from machine_learning.evaluation.evaluate_lab_model import evaluate_binary_lab_predictions

# Variables strictly forbidden as predictors when targeting HbA1c-defined glycemic alteration
FORBIDDEN_TARGET_LEAKAGE_COLUMNS = frozenset(
    {
        "LBXGH",
        "hba1c",
        "glycohemoglobin",
        "diabetes_diagnosis",
        "DIQ010",
    }
)


@dataclass(frozen=True)
class LabMLConfig:
    model_name: str = "sanova_lab_glycemic_pattern"
    model_version: str = "1.0.0"
    target_column: str = "glycemic_alteration_hba1c"
    hba1c_threshold_pct: float = 5.7
    test_size: float = 0.20
    cv_splits: int = 5
    random_state: int = 42
    calibrate_probabilities: bool = True
    calibration_method: str = "sigmoid"


def validate_no_target_leakage(
    feature_columns: list[str] | tuple[str, ...],
    extra_forbidden: set[str] | frozenset[str] = frozenset(),
) -> None:
    """Reject predictor lists containing direct target or co-diagnostic leakage variables."""

    forbidden = {c.lower() for c in FORBIDDEN_TARGET_LEAKAGE_COLUMNS | extra_forbidden}
    leaked = [col for col in feature_columns if col.lower() in forbidden]
    if leaked:
        raise ValueError(
            f"Se detectaron variables con fuga directa del objetivo: {leaked}. "
            "Elimine cualquier variable que reproduzca directamente la etiqueta."
        )


def build_preprocessor(
    numeric_features: list[str],
    categorical_features: list[str],
    scale_numeric: bool,
) -> ColumnTransformer:
    """Create train-only imputation/scaling/encoding pipeline to prevent leakage."""

    num_steps: list[tuple[str, Any]] = [("imputer", SimpleImputer(strategy="median"))]
    if scale_numeric:
        num_steps.append(("scaler", StandardScaler()))
    numeric_transformer = Pipeline(steps=num_steps)

    transformers: list[tuple[str, Any, list[str]]] = [
        ("num", numeric_transformer, numeric_features),
    ]
    if categorical_features:
        cat_transformer = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
            ]
        )
        transformers.append(("cat", cat_transformer, categorical_features))

    return ColumnTransformer(transformers=transformers, remainder="drop")


def build_candidate_pipelines(
    numeric_features: list[str],
    categorical_features: list[str],
    random_state: int = 42,
) -> dict[str, Pipeline]:
    """Construct the three authorized Scikit-learn candidate model pipelines."""

    return {
        "logistic_regression": Pipeline(
            steps=[
                ("preprocess", build_preprocessor(numeric_features, categorical_features, scale_numeric=True)),
                (
                    "classifier",
                    LogisticRegression(
                        max_iter=1000,
                        class_weight="balanced",
                        random_state=random_state,
                    ),
                ),
            ]
        ),
        "random_forest": Pipeline(
            steps=[
                ("preprocess", build_preprocessor(numeric_features, categorical_features, scale_numeric=False)),
                (
                    "classifier",
                    RandomForestClassifier(
                        n_estimators=200,
                        max_depth=8,
                        min_samples_leaf=5,
                        class_weight="balanced_subsample",
                        random_state=random_state,
                        n_jobs=-1,
                    ),
                ),
            ]
        ),
        "hist_gradient_boosting": Pipeline(
            steps=[
                ("preprocess", build_preprocessor(numeric_features, categorical_features, scale_numeric=False)),
                (
                    "classifier",
                    HistGradientBoostingClassifier(
                        max_iter=150,
                        max_depth=5,
                        learning_rate=0.05,
                        min_samples_leaf=20,
                        class_weight="balanced",
                        random_state=random_state,
                    ),
                ),
            ]
        ),
    }


def benchmark_and_select_lab_model(
    df: pd.DataFrame,
    numeric_features: list[str],
    categorical_features: list[str],
    target_column: str,
    config: LabMLConfig | None = None,
    sample_weight_column: str | None = None,
) -> dict[str, Any]:
    """Run stratified train/test split, CV comparison, calibration, and independent test evaluation."""

    cfg = config or LabMLConfig(target_column=target_column)
    all_features = list(numeric_features) + list(categorical_features)
    validate_no_target_leakage(all_features)

    required_cols = all_features + [target_column]
    if sample_weight_column:
        required_cols.append(sample_weight_column)
    missing_cols = [c for c in required_cols if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Columnas faltantes en el DataFrame: {missing_cols}")

    clean_df = df.dropna(subset=[target_column]).copy()
    X = clean_df[all_features]
    y = clean_df[target_column].astype(int).to_numpy()
    weights = (
        clean_df[sample_weight_column].astype(float).to_numpy()
        if sample_weight_column
        else None
    )

    if weights is not None:
        X_train, X_test, y_train, y_test, w_train, w_test = train_test_split(
            X,
            y,
            weights,
            test_size=cfg.test_size,
            stratify=y,
            random_state=cfg.random_state,
        )
    else:
        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=cfg.test_size,
            stratify=y,
            random_state=cfg.random_state,
        )
        w_train = None
        w_test = None

    min_class_count = int(np.bincount(y_train).min())
    effective_splits = max(2, min(cfg.cv_splits, min_class_count))
    cv = StratifiedKFold(n_splits=effective_splits, shuffle=True, random_state=cfg.random_state)

    candidates = build_candidate_pipelines(
        numeric_features=numeric_features,
        categorical_features=categorical_features,
        random_state=cfg.random_state,
    )

    cv_results: dict[str, dict[str, float]] = {}
    for name, pipeline in candidates.items():
        scores = cross_validate(
            pipeline,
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
        cv_results[name] = {
            "cv_auroc_mean": round(float(np.mean(scores["test_roc_auc"])), 4),
            "cv_auroc_std": round(float(np.std(scores["test_roc_auc"])), 4),
            "cv_pr_auc_mean": round(float(np.mean(scores["test_average_precision"])), 4),
            "cv_f1_mean": round(float(np.mean(scores["test_f1"])), 4),
            "cv_brier_mean": round(float(-np.mean(scores["test_neg_brier"])), 4),
            "train_auroc_mean": round(float(np.mean(scores["train_roc_auc"])), 4),
            "overfit_gap_auroc": round(
                float(np.mean(scores["train_roc_auc"]) - np.mean(scores["test_roc_auc"])), 4
            ),
        }

    # Objective selection purely on cross-validation metrics (NEVER touching test set):
    # Primary: highest cv_auroc_mean; tie-breakers: lowest cv_brier_mean, highest cv_f1_mean.
    selected_name = sorted(
        cv_results.keys(),
        key=lambda k: (
            cv_results[k]["cv_auroc_mean"],
            -cv_results[k]["cv_brier_mean"],
            cv_results[k]["cv_f1_mean"],
        ),
        reverse=True,
    )[0]

    best_pipeline = candidates[selected_name]
    fit_kwargs: dict[str, Any] = {}
    if w_train is not None:
        fit_kwargs["classifier__sample_weight"] = w_train

    if cfg.calibrate_probabilities and min_class_count >= 3:
        cal_splits = max(2, min(3, min_class_count))
        final_estimator: Any = CalibratedClassifierCV(
            estimator=best_pipeline,
            method=cfg.calibration_method,
            cv=cal_splits,
        )
        final_estimator.fit(X_train, y_train)
        is_calibrated = True
    else:
        best_pipeline.fit(X_train, y_train, **fit_kwargs)
        final_estimator = best_pipeline
        is_calibrated = False

    # Independent single evaluation on untouched holdout test set
    y_test_prob = final_estimator.predict_proba(X_test)[:, 1]
    test_metrics = evaluate_binary_lab_predictions(y_test, y_test_prob, threshold=0.5)

    return {
        "selected_algorithm": selected_name,
        "selection_criterion": "Mayor AUROC medio en validación cruzada estratificada; desempate por menor Brier score y mayor F1 (sin uso del conjunto de prueba).",
        "is_calibrated": is_calibrated,
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "used_sample_weights": bool(w_train is not None),
        "test_weights_present": bool(w_test is not None),
        "cv_comparison": cv_results,
        "independent_test_metrics": test_metrics,
        "fitted_model": final_estimator,
        "numeric_features": list(numeric_features),
        "categorical_features": list(categorical_features),
        "config": asdict(cfg),
    }


def export_lab_pipeline_with_manifest(
    benchmark_result: dict[str, Any],
    output_dir: Path,
    dataset_info: dict[str, object],
) -> tuple[Path, Path, str]:
    """Export fitted Scikit-learn pipeline via Joblib + versioned JSON manifest with SHA-256."""

    cfg = benchmark_result["config"]
    version = str(cfg["model_version"])
    output_dir.mkdir(parents=True, exist_ok=True)

    artifact_path = output_dir / f"lab_model_v{version}.joblib"
    bundle = {
        "estimator": benchmark_result["fitted_model"],
        "numeric_features": benchmark_result["numeric_features"],
        "categorical_features": benchmark_result["categorical_features"],
        "selected_algorithm": benchmark_result["selected_algorithm"],
        "is_calibrated": benchmark_result["is_calibrated"],
        "model_version": version,
    }
    joblib.dump(bundle, artifact_path, compress=3)

    hasher = hashlib.sha256()
    with artifact_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    digest = hasher.hexdigest()

    manifest = {
        "model_name": cfg["model_name"],
        "model_version": version,
        "selected_algorithm": benchmark_result["selected_algorithm"],
        "selection_criterion": benchmark_result["selection_criterion"],
        "artifact_filename": artifact_path.name,
        "artifact_sha256": digest,
        "artifact_size_bytes": artifact_path.stat().st_size,
        "storage_object_path": f"lab/v{version}/{artifact_path.name}",
        "numeric_features": benchmark_result["numeric_features"],
        "categorical_features": benchmark_result["categorical_features"],
        "calibrated_probabilities": benchmark_result["is_calibrated"],
        "train_rows": benchmark_result["train_rows"],
        "test_rows": benchmark_result["test_rows"],
        "cv_comparison": benchmark_result["cv_comparison"],
        "independent_test_metrics": benchmark_result["independent_test_metrics"],
        "dataset": dataset_info,
        "clinical_disclaimer": (
            "Modelo complementario de Machine Learning con fines académicos orientativos. "
            "No sustituye las reglas deterministas verificadas ni el diagnóstico médico."
        ),
    }

    manifest_path = output_dir / f"lab_model_v{version}_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return artifact_path, manifest_path, digest
