"""Reproducible DenseNet-121 multi-label training blueprint for Sanova chest X-rays (T15/T17)."""

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import random

import numpy as np
import torch
from torch import nn
from torchvision import models

from machine_learning.training.xray_preprocessing import CANONICAL_FINDING_CODES


@dataclass(frozen=True)
class TrainingConfig:
    architecture: str = "densenet121"
    model_name: str = "sanova_chest_xray_densenet121"
    model_version: str = "1.0.0"
    image_size: int = 224
    batch_size: int = 32
    learning_rate: float = 1e-4
    weight_decay: float = 1e-5
    epochs: int = 12
    seed: int = 42
    finding_codes: tuple[str, ...] = CANONICAL_FINDING_CODES


def set_deterministic_seed(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def build_densenet121_multilabel(
    num_classes: int = 4,
    pretrained: bool = False,
    dropout_rate: float = 0.2,
) -> nn.Module:
    """Construct DenseNet-121 with a multi-label classification head (returns raw logits)."""

    weights = models.DenseNet121_Weights.DEFAULT if pretrained else None
    model = models.densenet121(weights=weights)
    in_features = model.classifier.in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=dropout_rate),
        nn.Linear(in_features, num_classes),
    )
    return model


def compute_pos_weight(labels_matrix: np.ndarray) -> torch.Tensor:
    """Compute per-class BCEWithLogitsLoss pos_weight to mitigate class imbalance."""

    positives = labels_matrix.sum(axis=0).astype(np.float64)
    negatives = (len(labels_matrix) - positives).astype(np.float64)
    safe_pos = np.maximum(positives, 1.0)
    weights = np.clip(negatives / safe_pos, 1.0, 20.0)
    return torch.tensor(weights, dtype=torch.float32)


def export_model_with_manifest(
    model: nn.Module,
    output_dir: Path,
    config: TrainingConfig,
    metrics: dict[str, object],
    dataset_info: dict[str, object],
) -> tuple[Path, Path, str]:
    """Save model state_dict (.pt) and versioned JSON manifest with SHA-256 digest."""

    output_dir.mkdir(parents=True, exist_ok=True)
    artifact_path = output_dir / f"xray_model_v{config.model_version}.pt"
    torch.save(model.state_dict(), artifact_path)

    hasher = hashlib.sha256()
    with artifact_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    digest = hasher.hexdigest()

    manifest = {
        "model_name": config.model_name,
        "model_version": config.model_version,
        "architecture": config.architecture,
        "artifact_filename": artifact_path.name,
        "artifact_sha256": digest,
        "artifact_size_bytes": artifact_path.stat().st_size,
        "supported_finding_codes": list(config.finding_codes),
        "hyperparameters": asdict(config),
        "dataset": dataset_info,
        "evaluation_metrics": metrics,
        "calibrated_probabilities": False,
        "clinical_disclaimer": (
            "Modelo académico orientativo; no sustituye diagnóstico ni evaluación médica profesional."
        ),
    }

    manifest_path = output_dir / f"xray_model_v{config.model_version}_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return artifact_path, manifest_path, digest
