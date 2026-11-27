import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from machine_learning.evaluation.evaluate_xray_model import (
    evaluate_multilabel_predictions,
)
from machine_learning.training.train_densenet121_xray import (
    TrainingConfig,
    build_densenet121_multilabel,
    compute_pos_weight,
    export_model_with_manifest,
    set_deterministic_seed,
)
from machine_learning.training.xray_preprocessing import (
    CANONICAL_FINDING_CODES,
    preprocess_xray_array,
    split_by_patient,
)


def test_xray_preprocessing_and_patient_split_prevent_data_leakage() -> None:
    synthetic_img = np.full((300, 300, 3), 120, dtype=np.uint8)
    tensor = preprocess_xray_array(synthetic_img, image_size=224, apply_clahe=True)
    assert tuple(tensor.shape) == (3, 224, 224)
    assert tensor.dtype == torch.float32

    rows = []
    for patient_id in range(1, 21):
        for scan_idx in range(3):
            rows.append({"Patient ID": patient_id, "Image Index": f"p{patient_id}_{scan_idx}.png"})
    df = pd.DataFrame(rows)

    train_df, val_df, test_df = split_by_patient(df, train_ratio=0.70, val_ratio=0.15, seed=42)
    train_ids = set(train_df["Patient ID"])
    val_ids = set(val_df["Patient ID"])
    test_ids = set(test_df["Patient ID"])

    assert len(train_df) + len(val_df) + len(test_df) == len(df)
    assert train_ids.isdisjoint(val_ids)
    assert train_ids.isdisjoint(test_ids)
    assert val_ids.isdisjoint(test_ids)


def test_densenet121_architecture_metrics_and_sha256_manifest_export(tmp_path: Path) -> None:
    set_deterministic_seed(42)
    model = build_densenet121_multilabel(num_classes=4, pretrained=False)
    model.eval()

    with torch.no_grad():
        logits = model(torch.zeros((2, 3, 224, 224), dtype=torch.float32))
    assert tuple(logits.shape) == (2, 4)

    labels = np.array(
        [
            [1, 0, 1, 0],
            [0, 1, 0, 1],
            [1, 0, 0, 0],
            [0, 0, 1, 1],
            [0, 1, 0, 0],
            [0, 0, 0, 1],
        ],
        dtype=int,
    )
    pos_w = compute_pos_weight(labels)
    assert tuple(pos_w.shape) == (4,)

    scores = np.array(
        [
            [0.85, 0.10, 0.80, 0.20],
            [0.15, 0.90, 0.15, 0.85],
            [0.75, 0.20, 0.30, 0.10],
            [0.20, 0.15, 0.88, 0.78],
            [0.10, 0.82, 0.20, 0.15],
            [0.25, 0.10, 0.15, 0.91],
        ],
        dtype=float,
    )
    metrics = evaluate_multilabel_predictions(labels, scores, CANONICAL_FINDING_CODES)
    assert metrics["auroc_macro"] == 1.0
    assert metrics["f1_macro"] == 1.0
    assert set(metrics["per_finding"].keys()) == set(CANONICAL_FINDING_CODES)

    artifact_path, manifest_path, digest = export_model_with_manifest(
        model=model,
        output_dir=tmp_path,
        config=TrainingConfig(model_version="0.0.1-test"),
        metrics=metrics,
        dataset_info={"name": "synthetic-unit-test-only"},
    )
    assert artifact_path.exists()
    assert len(digest) == 64
    manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest_data["artifact_sha256"] == digest
    assert manifest_data["calibrated_probabilities"] is False
    assert manifest_data["artifact_size_bytes"] < 50 * 1024 * 1024
