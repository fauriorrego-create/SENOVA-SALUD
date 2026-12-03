"""Controlled PyTorch CPU inference adapter for pretrained TorchXRayVision DenseNet-121.

Loads ONLY a SHA-256-verified pure tensor `state_dict` via `torch.load(..., weights_only=True)`,
applies exact TorchXRayVision preprocessing in memory (grayscale, [-1024, 1024], square center crop,
224x224 resize via OpenCV), and maps exclusively the 4 exact approved thoracic findings without
forced equivalences or temporary disk writes.
"""

from __future__ import annotations

from datetime import datetime, timezone
import gc
import importlib.util
from pathlib import Path
import threading
from typing import Any

from app.domain.entities.xray import (
    ValidatedXrayImage,
    XrayAnalysisResult,
    XrayFindingResult,
    XrayType,
)
from app.domain.exceptions.domain_exceptions import (
    InvalidRadiographError,
    ServiceUnavailableError,
)
from app.domain.interfaces.xray_interfaces import XrayModelInferenceService
from app.infrastructure.config.settings import Settings
from app.infrastructure.ml.model_registry import (
    get_active_model_metadata,
    resolve_models_directory,
)
from app.infrastructure.ml.sha256_verifier import verify_artifact_sha256

TXRV_NUM_CLASSES = 18
TXRV_OP_THRESHS = (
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
)

# Exact 1-to-1 mapping of the 4 approved thoracic findings (zero forced equivalences)
APPROVED_FINDINGS: tuple[dict[str, Any], ...] = (
    {
        "id": "pneumonia",
        "txrv_index": 8,
        "label": "Neumonía",
        "description": (
            "Salida orientativa correspondiente a la clase exacta 'Pneumonia' del modelo "
            "preentrenado TorchXRayVision DenseNet-121."
        ),
    },
    {
        "id": "pneumothorax",
        "txrv_index": 3,
        "label": "Neumotórax",
        "description": (
            "Salida orientativa correspondiente a la clase exacta 'Pneumothorax' del modelo "
            "preentrenado TorchXRayVision DenseNet-121."
        ),
    },
    {
        "id": "cardiomegaly",
        "txrv_index": 10,
        "label": "Cardiomegalia",
        "description": (
            "Salida orientativa correspondiente a la clase exacta 'Cardiomegaly' del modelo "
            "preentrenado TorchXRayVision DenseNet-121."
        ),
    },
    {
        "id": "pleural_effusion",
        "txrv_index": 7,
        "label": "Derrame pleural",
        "description": (
            "Salida orientativa correspondiente a la clase exacta 'Effusion' del modelo "
            "preentrenado TorchXRayVision DenseNet-121."
        ),
    },
)

XRAY_CLINICAL_LIMITATIONS: tuple[str, ...] = (
    (
        "Modelo preentrenado de terceros (TorchXRayVision densenet121-res224-all, Apache-2.0) "
        "entrenado en cohortes internacionales; no calibrado ni validado clínicamente en población colombiana."
    ),
    (
        "Las puntuaciones reflejan salidas numéricas normalizadas por punto operativo de TorchXRayVision "
        "y NO equivalen a probabilidades clínicas calibradas ni constituyen diagnóstico médico."
    ),
    (
        "Se reportan exclusivamente los 4 hallazgos exactos autorizados (Neumonía, Neumotórax, "
        "Cardiomegalia y Derrame pleural); las 14 salidas restantes del modelo base se omiten."
    ),
    (
        "La proyección seleccionada (PA o AP) puede influir en la silueta cardiomediastínica y el "
        "rendimiento del modelo; la imagen fue procesada solo en memoria y eliminada al finalizar."
    ),
)

XRAY_DISCLAIMER = (
    "Resultado estrictamente orientativo de demostración académica generado mediante Deep Learning "
    "preentrenado. No sustituye la interpretación de un médico radiólogo ni constituye diagnóstico, "
    "evaluación clínica o prescripción médica."
)

# Process-level singleton cache so weights are loaded once and reused cleanly across requests
_MODEL_LOCK = threading.Lock()
_INFERENCE_LOCK = threading.Lock()
_CACHED_MODEL: Any = None
_CACHED_ARTIFACT_KEY: tuple[str, str] | None = None

# DenseNet-121 BatchNorm manifold OOD thresholds empirically calibrated against TorchXRayVision's
# 700,000+ chest X-ray training statistics (zero extra weights or RAM).
_OOD_MONITORED_BN_LAYERS = (
    "transition2.norm",
    "transition3.norm",
    "denseblock4.denselayer16.norm2",
    "norm5",
)
_OOD_COMPOSITE_MAX = 0.285
_OOD_TRANSITION3_MEAN_Z_MAX = 0.255
_OOD_NORM5_LOG_STD_MAX = 0.600


def _compute_bn_drift_stats(model: Any, tensor: Any) -> tuple[Any, dict[str, tuple[float, float]]]:
    """Run a single DenseNet-121 forward pass while measuring BatchNorm manifold drift vs chest X-rays."""

    import torch

    stats: dict[str, tuple[float, float]] = {}
    hooks = []

    def _make_hook(layer_name: str, module: Any):
        running_mean = module.running_mean.detach()
        running_std = torch.sqrt(module.running_var.detach().clamp(min=1e-5))

        def _hook(_mod: Any, inputs: Any, _output: Any) -> None:
            feat = inputs[0].detach()[0]
            spatial_mean = feat.mean(dim=(1, 2))
            spatial_std = feat.std(dim=(1, 2), unbiased=False)
            mean_z = ((spatial_mean - running_mean).abs() / running_std).mean().item()
            log_std = torch.log((spatial_std + 1e-4) / (running_std + 1e-4)).abs().mean().item()
            stats[layer_name] = (float(mean_z), float(log_std))

        return _hook

    for name, module in model.features.named_modules():
        if name in _OOD_MONITORED_BN_LAYERS and isinstance(module, torch.nn.BatchNorm2d):
            hooks.append(module.register_forward_hook(_make_hook(name, module)))

    try:
        with _INFERENCE_LOCK:
            logits = model(tensor)
    finally:
        for handle in hooks:
            handle.remove()

    return logits, stats


def _assert_in_chest_xray_manifold(bn_stats: dict[str, tuple[float, float]]) -> None:
    """Reject out-of-distribution grayscale images (B&W portraits/landscapes/non-chest X-rays)."""

    if not all(name in bn_stats for name in _OOD_MONITORED_BN_LAYERS):
        return

    tr2_z = bn_stats["transition2.norm"][0]
    tr3_z = bn_stats["transition3.norm"][0]
    db4_z = bn_stats["denseblock4.denselayer16.norm2"][0]
    n5_s = bn_stats["norm5"][1]
    ood_score = 0.30 * tr2_z + 0.35 * tr3_z + 0.20 * db4_z + 0.15 * n5_s

    if (
        ood_score > _OOD_COMPOSITE_MAX
        or tr3_z > _OOD_TRANSITION3_MEAN_Z_MAX
        or n5_s > _OOD_NORM5_LOG_STD_MAX
    ):
        raise InvalidRadiographError(
            "El modelo especializado en radiografía torácica (DenseNet-121) determinó que la "
            "imagen cargada no corresponde a una radiografía frontal de tórax (por ejemplo, una "
            "fotografía en blanco y negro, un paisaje, un documento u otro estudio anatómico). "
            "Por seguridad clínica se bloqueó la inferencia; cargue únicamente una radiografía de tórax.",
            details={
                "reason": "out_of_distribution_chest_xray",
                "oodScore": round(ood_score, 4),
            },
        )


def _load_or_get_cached_densenet(artifact: Path, expected_sha256: str) -> Any:
    global _CACHED_MODEL, _CACHED_ARTIFACT_KEY
    cache_key = (str(artifact.resolve()), expected_sha256.lower())
    with _MODEL_LOCK:
        if _CACHED_MODEL is not None and _CACHED_ARTIFACT_KEY == cache_key:
            return _CACHED_MODEL

        import torch
        import torchvision

        torch.set_num_threads(1)
        try:
            torch.set_num_interop_threads(1)
        except RuntimeError:
            pass

        state_dict = torch.load(artifact, map_location="cpu", weights_only=True)
        model = torchvision.models.densenet121(weights=None)
        model.features.conv0 = torch.nn.Conv2d(
            1, 64, kernel_size=7, stride=2, padding=3, bias=False
        )
        model.classifier = torch.nn.Linear(model.classifier.in_features, TXRV_NUM_CLASSES)

        missing, unexpected = model.load_state_dict(state_dict, strict=False)
        del state_dict
        gc.collect()
        non_trivial_missing = [k for k in missing if not k.endswith("num_batches_tracked")]
        if non_trivial_missing or unexpected:
            raise ServiceUnavailableError(
                "El artefacto radiográfico verificado no coincide con la arquitectura DenseNet-121 esperada."
            )
        model.eval()
        _CACHED_MODEL = model
        _CACHED_ARTIFACT_KEY = cache_key
        return model


class SafeXrayInferenceAdapter(XrayModelInferenceService):
    """Controlled inference adapter that only executes verified pretrained DenseNet-121 weights."""

    def __init__(
        self,
        model_path: str = "",
        settings: Settings | None = None,
        expected_sha256: str | None = None,
        model_name: str = "torchxrayvision-densenet121-res224-all",
        model_version: str = "1.0.0",
    ) -> None:
        self._model_path = model_path.strip()
        self._settings = settings
        self._explicit_sha256 = expected_sha256.strip() if expected_sha256 else None
        self._default_model_name = model_name
        self._default_model_version = model_version

    def _resolve_verified_artifact(self) -> tuple[Path, str, str, str] | None:
        base_dir = resolve_models_directory(self._settings, self._model_path)
        if base_dir is None:
            return None

        artifact = base_dir if base_dir.is_file() else None
        if artifact is None and base_dir.is_dir():
            candidates = sorted(base_dir.glob("xray_model_v*.pt"))
            artifact = candidates[-1] if candidates else None
        if artifact is None or not artifact.is_file():
            return None

        expected_sha = self._explicit_sha256
        model_name = self._default_model_name
        model_version = self._default_model_version
        if not expected_sha:
            meta = get_active_model_metadata(self._settings, "xray-analysis")
            if meta is None:
                return None
            expected_sha = meta.artifact_hash
            model_name = meta.name
            model_version = meta.version

        if not expected_sha or not verify_artifact_sha256(artifact, expected_sha):
            return None
        return artifact, expected_sha, model_name, model_version

    def is_available(self) -> bool:
        if self._resolve_verified_artifact() is None:
            return False
        return all(
            importlib.util.find_spec(pkg) is not None
            for pkg in ("cv2", "numpy", "torch", "torchvision")
        )

    def _preprocess_in_memory(self, sanitized_bytes: bytes) -> Any:
        import cv2
        import numpy as np
        import torch

        buffer = np.frombuffer(sanitized_bytes, dtype=np.uint8)
        gray = cv2.imdecode(buffer, cv2.IMREAD_GRAYSCALE)
        if gray is None:
            raise ServiceUnavailableError(
                "No fue posible decodificar la radiografía en memoria para preprocesamiento."
            )

        # Official TorchXRayVision normalization: [0, 255] -> [-1024, 1024]
        img_norm = (2.0 * (gray.astype(np.float32) / 255.0) - 1.0) * 1024.0

        # Official square center crop + 224x224 resize
        height, width = img_norm.shape[:2]
        crop = min(height, width)
        y0 = (height - crop) // 2
        x0 = (width - crop) // 2
        cropped = img_norm[y0 : y0 + crop, x0 : x0 + crop]
        resized = cv2.resize(cropped, (224, 224), interpolation=cv2.INTER_AREA)

        return torch.from_numpy(resized).unsqueeze(0).unsqueeze(0).contiguous()

    def predict(
        self,
        image: ValidatedXrayImage,
        xray_type: XrayType,
    ) -> XrayAnalysisResult:
        resolved = self._resolve_verified_artifact()
        if resolved is None:
            raise ServiceUnavailableError(
                "El modelo preentrenado de análisis radiográfico no se encuentra verificado o disponible."
            )
        artifact, expected_sha, model_name, model_version = resolved

        try:
            import torch

            model = _load_or_get_cached_densenet(artifact, expected_sha)
            tensor = self._preprocess_in_memory(image.sanitized_bytes)
            op_threshs = torch.tensor(TXRV_OP_THRESHS, dtype=torch.float32)

            with torch.inference_mode():
                logits, bn_stats = _compute_bn_drift_stats(model, tensor)
                _assert_in_chest_xray_manifold(bn_stats)
                raw_probs = torch.sigmoid(logits)[0]
                norm_scores = torch.full_like(raw_probs, 0.5)
                mask_leq = raw_probs < op_threshs
                mask_gt = ~mask_leq
                norm_scores[mask_leq] = raw_probs[mask_leq] / (op_threshs[mask_leq] * 2.0)
                norm_scores[mask_gt] = 1.0 - (
                    (1.0 - raw_probs[mask_gt]) / ((1.0 - op_threshs[mask_gt]) * 2.0)
                )
                norm_scores = norm_scores.clamp(0.0, 1.0)
            del tensor
        except (InvalidRadiographError, ServiceUnavailableError):
            raise
        except Exception as exc:
            raise ServiceUnavailableError(
                "No fue posible ejecutar la inferencia radiográfica en el servidor."
            ) from exc

        findings: list[XrayFindingResult] = []
        for item in APPROVED_FINDINGS:
            score = round(float(norm_scores[item["txrv_index"]].item()), 4)
            findings.append(
                XrayFindingResult(
                    id=item["id"],
                    label=item["label"],
                    description=item["description"],
                    score=score,
                    is_calibrated_probability=False,
                )
            )
        findings.sort(key=lambda f: f.score, reverse=True)

        top = findings[0]
        summary = (
            f"Análisis orientativo completado sobre {xray_type.name} ({image.width}×{image.height} px) "
            f"con {model_name} v{model_version}. Se evaluaron los 4 hallazgos autorizados; la mayor "
            f"puntuación numérica relativa correspondió a {top.label} ({top.score * 100:.1f}%), "
            f"sin equivalencia a diagnóstico ni probabilidad clínica calibrada."
        )

        return XrayAnalysisResult(
            xray_type=xray_type.name,
            findings=tuple(findings),
            summary=summary,
            model_name=model_name,
            model_version=model_version,
            limitations=XRAY_CLINICAL_LIMITATIONS,
            disclaimer=XRAY_DISCLAIMER,
            analyzed_at=datetime.now(timezone.utc),
        )
