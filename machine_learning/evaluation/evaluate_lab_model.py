"""Independent evaluation metrics for laboratory binary screening ML models (T11/T16/T29)."""

import numpy as np
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def evaluate_binary_lab_predictions(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = 0.5,
) -> dict[str, object]:
    """Compute discrimination, classification, and calibration metrics for binary lab ML."""

    yt = np.asarray(y_true, dtype=int)
    yp_prob = np.clip(np.asarray(y_prob, dtype=float), 0.0, 1.0)
    yp = (yp_prob >= threshold).astype(int)

    has_two_classes = len(np.unique(yt)) == 2
    auroc = float(roc_auc_score(yt, yp_prob)) if has_two_classes else None
    pr_auc = float(average_precision_score(yt, yp_prob)) if has_two_classes else None
    brier = float(brier_score_loss(yt, yp_prob))

    f1 = float(f1_score(yt, yp, zero_division=0))
    precision = float(precision_score(yt, yp, zero_division=0))
    sensitivity = float(recall_score(yt, yp, zero_division=0))
    tn, fp, fn, tp = confusion_matrix(yt, yp, labels=[0, 1]).ravel()
    specificity = float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0

    return {
        "threshold": round(float(threshold), 4),
        "prevalence": round(float(yt.mean()), 4),
        "auroc": round(auroc, 4) if auroc is not None else None,
        "pr_auc": round(pr_auc, 4) if pr_auc is not None else None,
        "brier_score": round(brier, 4),
        "f1": round(f1, 4),
        "sensitivity_recall": round(sensitivity, 4),
        "specificity": round(specificity, 4),
        "precision": round(precision, 4),
        "tp": int(tp),
        "fp": int(fp),
        "tn": int(tn),
        "fn": int(fn),
        "disclaimer": (
            "Modelo complementario de apoyo académico orientativo; no constituye un diagnóstico "
            "médico ni reemplaza las reglas deterministas ni la evaluación clínica."
        ),
    }
