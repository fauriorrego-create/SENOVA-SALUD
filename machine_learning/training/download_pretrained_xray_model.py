"""Reproducible downloader, state_dict sanitizer, and verifier for TorchXRayVision DenseNet-121.

Downloads the official Apache-2.0 weights for `densenet121-res224-all` from
https://github.com/mlmed/torchxrayvision (Cohen et al., MIDL 2020/2022), verifies the
official upstream SHA-256, extracts a pure tensor `state_dict` loadable strictly with
`torch.load(..., weights_only=True)` (eliminating pickle class deserialization at runtime),
verifies exact parameter count (6,966,034) and size (<= 50 MB Supabase Storage limit),
and benchmarks real CPU inference latency & RAM on official public sample chest X-rays.

Never uses Google Colab, Kaggle, or massive X-ray datasets.
"""

from __future__ import annotations

import ctypes
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import re
import sys
import time
import types
import urllib.request

REPO_ROOT = Path(__file__).resolve().parents[2]
MODELS_DIR = REPO_ROOT / "machine_learning" / "models"
MANIFEST_PATH = REPO_ROOT / "docs" / "models" / "xray_txrv_densenet121_v1.0.0_manifest.json"
DEMO_XRAY_DIR = REPO_ROOT / "frontend" / "public" / "demo-xrays"

UPSTREAM_ARCHIVE_PATH = MODELS_DIR / "upstream_txrv_densenet121_res224_all.pt"
MODEL_ARTIFACT_FILENAME = "xray_model_v1.0.0.pt"
MODEL_ARTIFACT_PATH = MODELS_DIR / MODEL_ARTIFACT_FILENAME

OFFICIAL_WEIGHTS_URL = (
    "https://github.com/mlmed/torchxrayvision/releases/download/v1/"
    "nih-pc-chex-mimic_ch-google-openi-kaggle-densenet121-d121-tw-lr001-rot45-tr15-sc15-seed0-best.pt"
)
OFFICIAL_UPSTREAM_SHA256 = "56524913dd16a906422e8d8b66a7a5c46be1d82eb7ac012d8103776f1aa68899"

OFFICIAL_SAMPLE_XRAYS = (
    {
        "filename": "sample_chest_xray_01.png",
        "source_name": "00000001_000.png",
        "url": "https://raw.githubusercontent.com/mlmed/torchxrayvision/main/tests/00000001_000.png",
        "label_es": "Muestra pública NIH/TorchXRayVision #1 (PA tórax)",
        "license": "Dominio público NIH CC0 / repositorio Apache-2.0 mlmed/torchxrayvision",
    },
    {
        "filename": "sample_chest_xray_02.png",
        "source_name": "00027426_000.png",
        "url": "https://raw.githubusercontent.com/mlmed/torchxrayvision/main/tests/00027426_000.png",
        "label_es": "Muestra pública NIH/TorchXRayVision #2 (PA tórax)",
        "license": "Dominio público NIH CC0 / repositorio Apache-2.0 mlmed/torchxrayvision",
    },
)

TXRV_18_LABELS = [
    "Atelectasis",
    "Consolidation",
    "Infiltration",
    "Pneumothorax",
    "Edema",
    "Emphysema",
    "Fibrosis",
    "Effusion",
    "Pneumonia",
    "Pleural_Thickening",
    "Cardiomegaly",
    "Nodule",
    "Mass",
    "Hernia",
    "Lung Lesion",
    "Fracture",
    "Lung Opacity",
    "Enlarged Cardiomediastinum",
]

TXRV_OP_THRESHS = [
    0.07422872,
    0.038290843,
    0.09814756,
    0.0098118475,
    0.023601074,
    0.0022490358,
    0.010060724,
    0.103246614,
    0.056810737,
    0.026791653,
    0.050318155,
    0.023985857,
    0.01939503,
    0.042889766,
    0.053369623,
    0.035975814,
    0.20204692,
    0.05015312,
]

APPROVED_FINDING_MAP = {
    "pneumonia": {"txrv_label": "Pneumonia", "txrv_index": 8, "label_es": "Neumonía"},
    "pneumothorax": {"txrv_label": "Pneumothorax", "txrv_index": 3, "label_es": "Neumotórax"},
    "cardiomegaly": {"txrv_label": "Cardiomegaly", "txrv_index": 10, "label_es": "Cardiomegalia"},
    "pleural_effusion": {"txrv_label": "Effusion", "txrv_index": 7, "label_es": "Derrame pleural"},
}

PUBLISHED_THIRD_PARTY_BENCHMARKS = {
    "source": "TorchXRayVision BENCHMARKS.md (actualizado 2023-07-23) — evaluación externa de terceros sobre 20% held-out",
    "source_url": "https://github.com/mlmed/torchxrayvision/blob/master/BENCHMARKS.md",
    "paper_url": "https://arxiv.org/abs/2002.02497",
    "note": "Métricas publicadas por terceros (mlmed/torchxrayvision). NO corresponden a entrenamiento ni evaluación propia de Sanova.",
    "nih_chestxray14_20pct_auroc": {
        "cardiomegaly": 0.88,
        "pleural_effusion": 0.85,
        "pneumonia": 0.71,
        "pneumothorax": 0.75,
    },
    "padchest_20pct_auroc": {
        "cardiomegaly": 0.93,
        "pleural_effusion": 0.95,
        "pneumonia": 0.82,
        "pneumothorax": 0.81,
    },
    "rsna_pneumonia_20pct_auroc": {
        "pneumonia": 0.86,
    },
}


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_if_missing(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and dest.stat().st_size > 1024:
        return
    req = urllib.request.Request(url, headers={"User-Agent": "Sanova-Academic-Downloader/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    dest.write_bytes(data)


def get_process_rss_mb() -> float:
    if sys.platform == "win32":
        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        counters = PROCESS_MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
        kernel32 = ctypes.windll.kernel32
        psapi = ctypes.windll.psapi
        kernel32.GetCurrentProcess.restype = ctypes.c_void_p
        psapi.GetProcessMemoryInfo.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(PROCESS_MEMORY_COUNTERS),
            ctypes.c_ulong,
        ]
        psapi.GetProcessMemoryInfo.restype = ctypes.c_int
        handle = kernel32.GetCurrentProcess()
        if psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
            return round(counters.WorkingSetSize / (1024 * 1024), 2)
    return -1.0


def extract_pure_state_dict_from_upstream(upstream_path: Path) -> dict[str, "torch.Tensor"]:
    """Extract pure tensor state_dict from the verified official TorchXRayVision checkpoint.

    The upstream release checkpoint was pickled with class references to `torchxrayvision.models.*`.
    We verify the exact official SHA-256 first, then register minimal nn.Module stubs exclusively
    during this one-time offline conversion so runtime inference loads a pure weights-only state_dict
    with `torch.load(..., weights_only=True)` and zero pickle class execution.
    """
    import torch
    import torch.nn as nn

    actual_sha = compute_sha256(upstream_path)
    if actual_sha != OFFICIAL_UPSTREAM_SHA256:
        raise ValueError(
            f"Upstream checkpoint SHA-256 mismatch: expected {OFFICIAL_UPSTREAM_SHA256}, got {actual_sha}"
        )

    class _StubDenseNet(nn.Module):
        pass

    class _StubDenseBlock(nn.Sequential):
        pass

    class _StubDenseLayer(nn.Sequential):
        pass

    class _StubTransition(nn.Sequential):
        pass

    txrv_pkg = types.ModuleType("torchxrayvision")
    txrv_models = types.ModuleType("torchxrayvision.models")
    txrv_models.DenseNet = _StubDenseNet
    txrv_models._DenseBlock = _StubDenseBlock
    txrv_models._DenseLayer = _StubDenseLayer
    txrv_models._Transition = _StubTransition
    txrv_pkg.models = txrv_models

    injected = ("torchxrayvision", "torchxrayvision.models")
    previous = {name: sys.modules.get(name) for name in injected}
    try:
        sys.modules["torchxrayvision"] = txrv_pkg
        sys.modules["torchxrayvision.models"] = txrv_models
        raw_obj = torch.load(upstream_path, map_location="cpu", weights_only=False)
    finally:
        for name, old in previous.items():
            if old is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = old

    raw_sd = raw_obj.state_dict() if hasattr(raw_obj, "state_dict") else raw_obj

    pattern = re.compile(
        r"^(.*denselayer\d+\.(?:norm|relu|conv))\.((?:[12])\.(?:weight|bias|running_mean|running_var))$"
    )
    clean_state: dict[str, torch.Tensor] = {}
    for key, val in raw_sd.items():
        clean_key = key.replace("module.", "")
        if clean_key == "op_threshs":
            continue
        m = pattern.match(clean_key)
        new_key = m.group(1) + m.group(2) if m else clean_key
        clean_state[new_key] = val.detach().cpu().contiguous()

    return clean_state


def main() -> int:
    # Handle migration if previous run downloaded the upstream checkpoint directly to MODEL_ARTIFACT_PATH
    if (
        not UPSTREAM_ARCHIVE_PATH.is_file()
        and MODEL_ARTIFACT_PATH.is_file()
        and compute_sha256(MODEL_ARTIFACT_PATH) == OFFICIAL_UPSTREAM_SHA256
    ):
        MODEL_ARTIFACT_PATH.replace(UPSTREAM_ARCHIVE_PATH)
        print(f"Moved verified upstream archive to {UPSTREAM_ARCHIVE_PATH.name}")

    download_if_missing(OFFICIAL_WEIGHTS_URL, UPSTREAM_ARCHIVE_PATH)
    upstream_sha = compute_sha256(UPSTREAM_ARCHIVE_PATH)
    assert upstream_sha == OFFICIAL_UPSTREAM_SHA256, f"Unexpected upstream SHA-256: {upstream_sha}"

    sample_meta = []
    for sample in OFFICIAL_SAMPLE_XRAYS:
        dest = DEMO_XRAY_DIR / sample["filename"]
        download_if_missing(sample["url"], dest)
        sample_meta.append(
            {
                "filename": sample["filename"],
                "public_path": f"/demo-xrays/{sample['filename']}",
                "source_name": sample["source_name"],
                "source_url": sample["url"],
                "label_es": sample["label_es"],
                "license": sample["license"],
                "size_bytes": dest.stat().st_size,
                "sha256": compute_sha256(dest),
            }
        )

    import cv2
    import numpy as np
    import torch
    import torchvision

    # Extract and save pure tensor state_dict (weights_only=True safe!)
    clean_state = extract_pure_state_dict_from_upstream(UPSTREAM_ARCHIVE_PATH)
    torch.save(clean_state, MODEL_ARTIFACT_PATH)

    size_bytes = MODEL_ARTIFACT_PATH.stat().st_size
    size_mb = round(size_bytes / (1024 * 1024), 2)
    sha256 = compute_sha256(MODEL_ARTIFACT_PATH)
    print(f"Sanitized weights_only artifact ready: {size_bytes} B ({size_mb} MB), SHA-256={sha256}")

    # Strictly verify loading ONLY via torch.load(..., weights_only=True)
    t0_load = time.perf_counter()
    loaded_state = torch.load(MODEL_ARTIFACT_PATH, map_location="cpu", weights_only=True)
    model = torchvision.models.densenet121(weights=None)
    model.features.conv0 = torch.nn.Conv2d(1, 64, kernel_size=7, stride=2, padding=3, bias=False)
    model.classifier = torch.nn.Linear(model.classifier.in_features, len(TXRV_18_LABELS))

    missing, unexpected = model.load_state_dict(loaded_state, strict=False)
    non_trivial_missing = [k for k in missing if not k.endswith("num_batches_tracked")]
    assert not non_trivial_missing, f"Missing critical weights: {non_trivial_missing}"
    assert not unexpected, f"Unexpected weight keys: {unexpected}"
    model.eval()
    load_ms = round((time.perf_counter() - t0_load) * 1000.0, 1)

    total_params = int(sum(p.numel() for p in model.parameters()))
    assert total_params == 6_966_034, f"Expected 6,966,034 params, got {total_params}"

    op_threshs = torch.tensor(TXRV_OP_THRESHS, dtype=torch.float32)

    def _op_norm(probs: torch.Tensor, threshs: torch.Tensor) -> torch.Tensor:
        out = torch.full_like(probs, 0.5)
        mask_leq = probs < threshs
        mask_gt = ~mask_leq
        out[mask_leq] = probs[mask_leq] / (threshs[mask_leq] * 2.0)
        out[mask_gt] = 1.0 - ((1.0 - probs[mask_gt]) / ((1.0 - threshs[mask_gt]) * 2.0))
        return out.clamp(0.0, 1.0)

    sample_predictions = []
    timings_ms = []
    for sample in sample_meta:
        img_path = DEMO_XRAY_DIR / sample["filename"]
        img = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
        assert img is not None, f"Failed to decode {img_path}"
        img_norm = (2.0 * (img.astype(np.float32) / 255.0) - 1.0) * 1024.0
        h, w = img_norm.shape
        crop = min(h, w)
        y0 = (h - crop) // 2
        x0 = (w - crop) // 2
        cropped = img_norm[y0 : y0 + crop, x0 : x0 + crop]
        resized = cv2.resize(cropped, (224, 224), interpolation=cv2.INTER_AREA)
        tensor = torch.from_numpy(resized).unsqueeze(0).unsqueeze(0)

        t0 = time.perf_counter()
        with torch.no_grad():
            logits = model(tensor)
            raw_sig = torch.sigmoid(logits)[0]
            norm_scores = _op_norm(raw_sig, op_threshs)
        dt_ms = round((time.perf_counter() - t0) * 1000.0, 1)
        timings_ms.append(dt_ms)

        findings = {}
        for code, info in APPROVED_FINDING_MAP.items():
            idx = info["txrv_index"]
            findings[code] = {
                "label_es": info["label_es"],
                "txrv_label": info["txrv_label"],
                "op_normalized_score": round(float(norm_scores[idx].item()), 4),
                "raw_sigmoid_score": round(float(raw_sig[idx].item()), 4),
            }
        sample_predictions.append(
            {
                "sample": sample["filename"],
                "inference_ms": dt_ms,
                "findings": findings,
            }
        )

    rss_mb = get_process_rss_mb()

    manifest = {
        "model_name": "torchxrayvision-densenet121-res224-all",
        "model_version": "1.0.0",
        "status": "active",
        "usage_scope": "academic_prototype_demonstration_only",
        "license": "Apache-2.0",
        "upstream_repository": "https://github.com/mlmed/torchxrayvision",
        "upstream_citation": "Cohen JP et al., TorchXRayVision: A library of chest X-ray datasets and models, MIDL 2022 (arXiv:2111.00595 / 2002.02497)",
        "architecture": "DenseNet-121 (1-channel 224x224 grayscale, [-1024, 1024] normalization, 18-class head mapped exclusively to 4 exact approved findings)",
        "total_parameters": total_params,
        "artifact": {
            "filename": MODEL_ARTIFACT_FILENAME,
            "local_path": f"machine_learning/models/{MODEL_ARTIFACT_FILENAME}",
            "upstream_url": OFFICIAL_WEIGHTS_URL,
            "upstream_archive_sha256": OFFICIAL_UPSTREAM_SHA256,
            "size_bytes": size_bytes,
            "size_mb": size_mb,
            "within_50mb_supabase_free_limit": size_bytes <= 50 * 1024 * 1024,
            "sha256": sha256,
            "weights_only_load_supported": True,
            "storage_policy": (
                "Artefacto state_dict puro compatible con torch.load(..., weights_only=True), "
                "tamaño <= 50 MB compatible con bucket privado sanova-models y almacenamiento local fuera de Git."
            ),
        },
        "preprocessing": {
            "color_space": "grayscale_1ch",
            "intensity_scale": "[-1024.0, 1024.0] via (2 * (px / 255) - 1) * 1024",
            "crop": "center_square_crop",
            "resize": "224x224 INTER_AREA",
            "score_postprocessing": "sigmoid + official TorchXRayVision op_threshs normalization (uncalibrated numeric score; is_calibrated_probability=False)",
        },
        "approved_finding_mapping": APPROVED_FINDING_MAP,
        "excluded_unmapped_txrv_labels": [
            lbl for i, lbl in enumerate(TXRV_18_LABELS) if i not in {3, 7, 8, 10}
        ],
        "published_third_party_benchmarks": PUBLISHED_THIRD_PARTY_BENCHMARKS,
        "local_runtime_verification": {
            "verified_at": datetime.now(timezone.utc).isoformat(),
            "python_version": platform.python_version(),
            "torch_version": torch.__version__,
            "torchvision_version": torchvision.__version__,
            "opencv_version": cv2.__version__,
            "model_load_ms": load_ms,
            "sample_inference_ms": timings_ms,
            "process_rss_mb_after_inference": rss_mb,
            "sample_predictions": sample_predictions,
        },
        "demo_samples": sample_meta,
        "clinical_limitations": [
            "Modelo preentrenado de terceros (TorchXRayVision) entrenado en cohortes internacionales (NIH, PadChest, CheXpert, MIMIC-CXR, RSNA, OpenI, Google); no calibrado ni validado clínicamente en población colombiana.",
            "Las puntuaciones reflejan salidas numéricas normalizadas por punto operativo de TorchXRayVision y NO equivalen a probabilidades clínicas calibradas ni a un diagnóstico médico.",
            "Se mapean únicamente los 4 hallazgos exactos autorizados (Neumonía, Neumotórax, Cardiomegalia y Derrame pleural); los 14 hallazgos restantes del modelo base se omiten.",
            "Destinado exclusivamente a demostración académica orientativa en radiografías de tórax PA/AP de adultos.",
        ],
    }

    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Manifest written to {MANIFEST_PATH}")
    print(f"Params: {total_params} | Load: {load_ms} ms | Inference: {timings_ms} ms | Process RSS: {rss_mb} MB")
    for pred in sample_predictions:
        print("PRED:", pred["sample"], pred["inference_ms"], "ms ->", {k: v["op_normalized_score"] for k, v in pred["findings"].items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
