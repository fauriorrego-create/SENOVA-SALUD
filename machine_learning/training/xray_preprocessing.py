"""Reproducible preprocessing and patient-level splitting for chest X-ray datasets (T10/T15)."""

from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from PIL import Image
import torch
from torchvision import transforms

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)
TARGET_FINDING_COLUMNS = (
    "Pneumonia",
    "Pneumothorax",
    "Cardiomegaly",
    "Effusion",
)
CANONICAL_FINDING_CODES = (
    "pneumonia",
    "pneumothorax",
    "cardiomegaly",
    "pleural_effusion",
)


def strip_metadata_and_load_rgb(image_path: Path) -> np.ndarray:
    """Load an image via Pillow to strip EXIF/metadata and return clean RGB uint8 array."""

    with Image.open(image_path) as img:
        rgb_img = img.convert("RGB")
        return np.asarray(rgb_img, dtype=np.uint8)


def preprocess_xray_array(
    rgb_array: np.ndarray,
    image_size: int = 224,
    apply_clahe: bool = True,
) -> torch.Tensor:
    """Apply OpenCV preprocessing (optional CLAHE + resize) and ImageNet tensor normalization."""

    if rgb_array.ndim == 2:
        gray = rgb_array
    else:
        gray = cv2.cvtColor(rgb_array, cv2.COLOR_RGB2GRAY)

    if apply_clahe:
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        gray = clahe.apply(gray)

    resized = cv2.resize(gray, (image_size, image_size), interpolation=cv2.INTER_AREA)
    rgb_3ch = cv2.cvtColor(resized, cv2.COLOR_GRAY2RGB)

    tensor = transforms.ToTensor()(rgb_3ch)
    normalized = transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD)(tensor)
    return normalized


def split_by_patient(
    metadata_df: pd.DataFrame,
    patient_col: str = "Patient ID",
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    seed: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Split dataset strictly at the patient level so zero patient IDs leak across splits."""

    if patient_col not in metadata_df.columns:
        raise ValueError(f"Column '{patient_col}' not found in metadata DataFrame.")
    if not (0 < train_ratio < 1 and 0 < val_ratio < 1 and train_ratio + val_ratio < 1):
        raise ValueError("Invalid split ratios; train_ratio + val_ratio must be < 1.")

    unique_patients = metadata_df[patient_col].dropna().unique().copy()
    rng = np.random.default_rng(seed)
    rng.shuffle(unique_patients)

    n_total = len(unique_patients)
    n_train = max(1, int(n_total * train_ratio))
    n_val = max(1, int(n_total * val_ratio))

    train_patients = set(unique_patients[:n_train])
    val_patients = set(unique_patients[n_train : n_train + n_val])
    test_patients = set(unique_patients[n_train + n_val :])

    assert train_patients.isdisjoint(val_patients)
    assert train_patients.isdisjoint(test_patients)
    assert val_patients.isdisjoint(test_patients)

    train_df = metadata_df[metadata_df[patient_col].isin(train_patients)].reset_index(drop=True)
    val_df = metadata_df[metadata_df[patient_col].isin(val_patients)].reset_index(drop=True)
    test_df = metadata_df[metadata_df[patient_col].isin(test_patients)].reset_index(drop=True)
    return train_df, val_df, test_df
