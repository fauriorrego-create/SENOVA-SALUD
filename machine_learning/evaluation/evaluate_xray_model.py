"""Independent per-finding evaluation metrics for multi-label chest X-ray models (T11/T15/T29)."""

from collections.abc import Mapping, Sequence

import numpy as np
from sklearn.metrics import (
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)


def select_validation_thresholds(
    y_val_true: np.ndarray,
    y_val_scores: np.ndarray,
    finding_codes: Sequence[str],
    candidate_grid: np.ndarray | None = None,
) -> dict[str, float]:
    """Tune per-finding decision thresholds EXCLUSIVELY on the validation split (never test)."""

    if y_val_true.shape != y_val_scores.shape:
        raise ValueError("y_val_true and y_val_scores must have identical shapes (N, C).")
    if y_val_true.shape[1] != len(finding_codes):
        raise ValueError("Number of columns must match finding_codes length.")

    grid = candidate_grid if candidate_grid is not None else np.linspace(0.10, 0.90, 81)
    selected: dict[str, float] = {}

    for idx, code in enumerate(finding_codes):
        yt = y_val_true[:, idx].astype(int)
        ys = y_val_scores[:, idx].astype(float)
        if len(np.unique(yt)) < 2:
            selected[code] = 0.5
            continue

        best_threshold = 0.5
        best_f1 = -1.0
        for thr in grid:
            yp = (ys >= float(thr)).astype(int)
            score = float(f1_score(yt, yp, zero_division=0))
            if score > best_f1:
                best_f1 = score
                best_threshold = float(thr)
        selected[code] = round(best_threshold, 4)

    return selected


def compute_roc_curves(
    y_true: np.ndarray,
    y_scores: np.ndarray,
    finding_codes: Sequence[str],
) -> dict[str, dict[str, list[float] | float | None]]:
    """Compute per-finding ROC curve coordinates (FPR, TPR) and AUROC for plotting."""

    if y_true.shape != y_scores.shape:
        raise ValueError("y_true and y_scores must have identical shapes (N, C).")
    if y_true.shape[1] != len(finding_codes):
        raise ValueError("Number of columns must match finding_codes length.")

    curves: dict[str, dict[str, list[float] | float | None]] = {}
    for idx, code in enumerate(finding_codes):
        yt = y_true[:, idx].astype(int)
        ys = y_scores[:, idx].astype(float)
        if len(np.unique(yt)) < 2:
            curves[code] = {"fpr": [], "tpr": [], "auroc": None}
            continue
        fpr, tpr, _ = roc_curve(yt, ys)
        curves[code] = {
            "fpr": [round(float(x), 6) for x in fpr],
            "tpr": [round(float(x), 6) for x in tpr],
            "auroc": round(float(roc_auc_score(yt, ys)), 4),
        }
    return curves


def evaluate_multilabel_predictions(
    y_true: np.ndarray,
    y_scores: np.ndarray,
    finding_codes: Sequence[str],
    threshold: float | Mapping[str, float] = 0.5,
) -> dict[str, object]:
    """Compute per-class and macro AUROC, F1, sensitivity, specificity, precision, and prevalence."""

    if y_true.shape != y_scores.shape:
        raise ValueError("y_true and y_scores must have identical shapes (N, C).")
    if y_true.shape[1] != len(finding_codes):
        raise ValueError("Number of columns must match finding_codes length.")

    per_class: dict[str, dict[str, float | int | None]] = {}
    aurocs: list[float] = []
    f1s: list[float] = []
    thresholds_used: dict[str, float] = {}

    for idx, code in enumerate(finding_codes):
        class_threshold = (
            float(threshold[code]) if isinstance(threshold, Mapping) else float(threshold)
        )
        thresholds_used[code] = round(class_threshold, 4)

        yt = y_true[:, idx].astype(int)
        ys = y_scores[:, idx].astype(float)
        yp = (ys >= class_threshold).astype(int)

        prevalence = float(yt.mean())
        unique_classes = np.unique(yt)
        auroc: float | None = (
            float(roc_auc_score(yt, ys)) if len(unique_classes) == 2 else None
        )
        if auroc is not None:
            aurocs.append(auroc)

        f1 = float(f1_score(yt, yp, zero_division=0))
        precision = float(precision_score(yt, yp, zero_division=0))
        sensitivity = float(recall_score(yt, yp, zero_division=0))
        tn, fp, fn, tp = confusion_matrix(yt, yp, labels=[0, 1]).ravel()
        specificity = float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0
        f1s.append(f1)

        per_class[code] = {
            "threshold": round(class_threshold, 4),
            "prevalence": round(prevalence, 4),
            "auroc": round(auroc, 4) if auroc is not None else None,
            "f1": round(f1, 4),
            "sensitivity_recall": round(sensitivity, 4),
            "specificity": round(specificity, 4),
            "precision": round(precision, 4),
            "tp": int(tp),
            "fp": int(fp),
            "tn": int(tn),
            "fn": int(fn),
        }

    auroc_macro = round(float(np.mean(aurocs)), 4) if aurocs else None
    f1_macro = round(float(np.mean(f1s)), 4) if f1s else 0.0

    return {
        "threshold": threshold if isinstance(threshold, (int, float)) else thresholds_used,
        "thresholds_by_finding": thresholds_used,
        "auroc_macro": auroc_macro,
        "f1_macro": f1_macro,
        "meets_preliminary_academic_targets": bool(
            auroc_macro is not None and auroc_macro >= 0.75 and f1_macro >= 0.65
        ),
        "per_finding": per_class,
        "disclaimer": (
            "Los umbrales académicos preliminares (AUROC >= 0.75, F1 >= 0.65) no constituyen "
            "criterios de seguridad clínica ni certificación diagnóstica."
        ),
    }
