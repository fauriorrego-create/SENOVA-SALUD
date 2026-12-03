"""Stage-1 Computer Vision validator ensuring uploaded images are plausible frontal chest X-rays.

Rejects non-radiographic images before Deep Learning inference:
- Color photographs (portraits of any skin tone, landscapes, scenes, colored screenshots).
- Blank, low-contrast, noisy, or text/document screenshots.
- Extreme non-radiographic aspect ratios (panoramic landscapes, tall phone screenshots).
- Grayscale / B&W scenes whose radiodensity layout violates frontal chest anatomy
  (e.g., B&W landscapes with bright sky above dark terrain, B&W portraits with dark subject
  against bright backdrop, inverted negatives, or strongly asymmetric non-thoracic scenes).

Complemented by Stage-2 Deep Manifold OOD detection inside `SafeXrayInferenceAdapter`.
"""

from __future__ import annotations

import cv2
import numpy as np

from app.domain.entities.xray import ValidatedXrayImage
from app.domain.exceptions.domain_exceptions import InvalidRadiographError
from app.domain.interfaces.xray_interfaces import ChestXrayDomainValidator


def _trim_uniform_borders(gray: np.ndarray) -> np.ndarray:
    """Trim uniform black or white collimation/scanner borders without over-cropping."""

    h, w = gray.shape[:2]
    if h < 64 or w < 64:
        return gray

    max_y = int(h * 0.25)
    max_x = int(w * 0.25)

    def _is_border_line(line: np.ndarray) -> bool:
        mean_val = float(line.mean())
        std_val = float(line.std())
        return std_val < 18.0 and (mean_val < 20.0 or mean_val > 236.0)

    top = 0
    while top < max_y and _is_border_line(gray[top, :]):
        top += 1

    bottom = h - 1
    while (h - 1 - bottom) < max_y and bottom > top + 48 and _is_border_line(gray[bottom, :]):
        bottom -= 1

    left = 0
    while left < max_x and _is_border_line(gray[top : bottom + 1, left]):
        left += 1

    right = w - 1
    while (w - 1 - right) < max_x and right > left + 48 and _is_border_line(gray[top : bottom + 1, right]):
        right -= 1

    cropped = gray[top : bottom + 1, left : right + 1]
    if cropped.shape[0] < 48 or cropped.shape[1] < 48:
        return gray
    return cropped


def _hasler_susstrunk_colorfulness(bgr: np.ndarray) -> float:
    """Compute perceptual colorfulness (Hasler & Süsstrunk, 2003)."""

    b = bgr[:, :, 0].astype(np.float32)
    g = bgr[:, :, 1].astype(np.float32)
    r = bgr[:, :, 2].astype(np.float32)
    rg = r - g
    yb = 0.5 * (r + g) - b
    std_root = float(np.sqrt(np.var(rg) + np.var(yb)))
    mean_root = float(np.sqrt(np.mean(rg) ** 2 + np.mean(yb) ** 2))
    return std_root + 0.3 * mean_root


class OpenCVChestXrayDomainValidator(ChestXrayDomainValidator):
    """Fast CPU radiographic domain gate blocking color photos, B&W landscapes, portraits, and docs."""

    MIN_ASPECT_RATIO = 0.50
    MAX_ASPECT_RATIO = 1.95

    def validate_chest_radiograph(self, image: ValidatedXrayImage) -> None:
        buffer = np.frombuffer(image.sanitized_bytes, dtype=np.uint8)
        bgr = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
        if bgr is None or bgr.size == 0:
            raise InvalidRadiographError(
                "No fue posible analizar el contenido visual de la imagen cargada.",
                details={"reason": "decode_failed"},
            )

        # Downscale large images to max 384 px on the longest side for fast, consistent analysis
        h, w = bgr.shape[:2]
        scale = min(1.0, 384.0 / float(max(h, w)))
        if scale < 1.0:
            bgr_small = cv2.resize(
                bgr,
                (max(64, int(round(w * scale))), max(64, int(round(h * scale)))),
                interpolation=cv2.INTER_AREA,
            )
        else:
            bgr_small = bgr

        # 1. Chromaticity gate: reject color photos while preserving grayscale & monochrome film tint
        self._check_chromaticity(bgr_small)

        gray_raw = cv2.cvtColor(bgr_small, cv2.COLOR_BGR2GRAY)
        gray = _trim_uniform_borders(gray_raw)

        # 2. Aspect ratio, dynamic range, noise, and document/screenshot gate
        self._check_radiographic_signal(gray)

        # 3. Frontal thoracic radiographic anatomy & density layout gate
        self._check_thoracic_anatomy(gray)

    def _check_chromaticity(self, bgr: np.ndarray) -> None:
        max_c = bgr.max(axis=2).astype(np.int16)
        min_c = bgr.min(axis=2).astype(np.int16)
        chroma = max_c - min_c

        chroma_p90 = float(np.percentile(chroma, 90))
        frac_chroma_gt_20 = float((chroma > 20).mean())

        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        hue = hsv[:, :, 0].astype(np.float32)  # OpenCV hue range: 0..179
        sat = hsv[:, :, 1]
        val = hsv[:, :, 2]
        vivid_mask = (chroma > 35) & (sat > 48) & (val >= 28)
        frac_vivid = float(vivid_mask.mean())

        # Check whether chromatic pixels belong strictly to a single monochrome blue/cyan X-ray film tint
        is_monochrome_blue_film = False
        colored_mask = (chroma > 18) & (sat > 25) & (val >= 25)
        if int(colored_mask.sum()) >= 32:
            hues_rad = hue[colored_mask] * (2.0 * np.pi / 180.0)
            sin_m = float(np.mean(np.sin(hues_rad)))
            cos_m = float(np.mean(np.cos(hues_rad)))
            r_len = float(np.hypot(sin_m, cos_m))
            mean_hue_deg = (float(np.degrees(np.arctan2(sin_m, cos_m))) % 360.0) / 2.0  # back to 0..180
            # OpenCV cyan/blue medical film sits in H in [85, 132] with tight hue concentration (r_len > 0.90)
            if 85.0 <= mean_hue_deg <= 132.0 and r_len > 0.90 and chroma_p90 <= 70.0:
                is_monochrome_blue_film = True

        lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
        ab_std = float(np.sqrt(np.var(lab[:, :, 1]) + np.var(lab[:, :, 2])))
        colorfulness = _hasler_susstrunk_colorfulness(bgr)

        # Reject real color portraits (any skin tone) and color landscapes while allowing grayscale
        # and genuine monochrome blue/cyan medical film radiographs.
        is_vivid_color = frac_vivid > 0.08 and (ab_std > 6.5 or colorfulness > 26.0)
        is_multi_hue_color = (
            chroma_p90 > 24.0
            and frac_chroma_gt_20 > 0.12
            and (ab_std > 7.5 or colorfulness > 28.0)
        )
        is_extreme_chroma = chroma_p90 > 55.0 and frac_chroma_gt_20 > 0.20

        if not is_monochrome_blue_film and (is_vivid_color or is_multi_hue_color or is_extreme_chroma):
            raise InvalidRadiographError(
                "La imagen cargada contiene información de color propia de una fotografía "
                "convencional y no corresponde a una radiografía de tórax en escala de grises. "
                "Cargue únicamente una radiografía frontal de tórax (PA o AP).",
                details={
                    "reason": "color_photograph",
                    "colorfulness": round(colorfulness, 2),
                },
            )

    def _check_radiographic_signal(self, gray: np.ndarray) -> None:
        h, w = gray.shape[:2]
        aspect = float(w) / float(max(1, h))
        if aspect < self.MIN_ASPECT_RATIO or aspect > self.MAX_ASPECT_RATIO:
            raise InvalidRadiographError(
                "Las proporciones de la imagen no corresponden a una radiografía de tórax "
                "(por ejemplo, corresponde a un paisaje panorámico o captura de pantalla). "
                "Cargue una radiografía frontal de tórax (PA o AP).",
                details={
                    "reason": "invalid_aspect_ratio",
                    "aspectRatio": round(aspect, 2),
                },
            )

        std_val = float(gray.std())
        p05, p95 = np.percentile(gray, [5, 95])
        dynamic_range = float(p95 - p05)
        if std_val < 18.0 or dynamic_range < 50.0:
            raise InvalidRadiographError(
                "La imagen no posee el contraste radiográfico mínimo esperado de una "
                "radiografía de tórax (imagen uniforme, vacía o sin detalle anatómico).",
                details={"reason": "low_contrast_or_blank"},
            )

        # Pure random noise exhibits near-zero spatial correlation between neighboring pixels
        g_f = gray.astype(np.float32)
        h_corr = float(np.corrcoef(g_f[:, :-1].ravel(), g_f[:, 1:].ravel())[0, 1])
        v_corr = float(np.corrcoef(g_f[:-1, :].ravel(), g_f[1:, :].ravel())[0, 1])
        if np.isnan(h_corr) or np.isnan(v_corr) or min(h_corr, v_corr) < 0.55:
            raise InvalidRadiographError(
                "La imagen presenta ruido aleatorio o textura incompatible con una radiografía de tórax.",
                details={"reason": "noise_or_non_radiographic_texture"},
            )

        # Documents / lab screenshots are predominantly bright white with sparse dark text strokes
        white_ratio = float((gray >= 238).mean())
        dark_ratio = float((gray <= 45).mean())
        if white_ratio > 0.55 or (white_ratio > 0.38 and dark_ratio < 0.10):
            raise InvalidRadiographError(
                "La imagen parece corresponder a un documento, texto o captura de pantalla y "
                "no a una radiografía de tórax.",
                details={"reason": "document_or_screenshot"},
            )

    def _check_thoracic_anatomy(self, gray: np.ndarray) -> None:
        # Robust [0, 1] normalization so dark/bright exposure variations stay comparable
        p02, p98 = np.percentile(gray, [2, 98])
        denom = max(1.0, float(p98 - p02))
        g01 = np.clip((gray.astype(np.float32) - float(p02)) / denom, 0.0, 1.0)
        h, w = g01.shape[:2]

        # 1. Vertical thoracic gradient: bright subdiaphragmatic abdomen/heart base vs darker upper apices
        top_mean = float(g01[int(h * 0.04) : int(h * 0.24), :].mean())
        bottom_mean = float(g01[int(h * 0.75) : int(h * 0.96), :].mean())
        vertical_gradient = bottom_mean - top_mean

        # 2. Central mediastinum/spine column vs bilateral radiolucent lung fields
        band = g01[int(h * 0.20) : int(h * 0.75), :]
        left_lung = float(band[:, int(w * 0.14) : int(w * 0.38)].mean())
        center_spine = float(band[:, int(w * 0.42) : int(w * 0.58)].mean())
        right_lung = float(band[:, int(w * 0.62) : int(w * 0.86)].mean())
        mediastinum_contrast = center_spine - 0.5 * (left_lung + right_lung)

        # 3. Upper-outer air/neck corners vs lower-central heart/diaphragm radiodensity
        upper_band = g01[int(h * 0.02) : int(h * 0.22), :]
        upper_outer = 0.5 * (
            float(upper_band[:, : max(1, int(w * 0.22))].mean())
            + float(upper_band[:, min(w - 1, int(w * 0.78)) :].mean())
        )
        lower_center = float(g01[int(h * 0.62) : int(h * 0.92), int(w * 0.30) : int(w * 0.70)].mean())
        corner_vs_lower_center = lower_center - upper_outer

        # 4. Low-frequency bilateral mirror symmetry of the thoracic cage
        s32 = cv2.resize(g01, (32, 32), interpolation=cv2.INTER_AREA)
        left_half = s32[:, :16].ravel()
        right_half = s32[:, 16:][:, ::-1].ravel()
        if float(left_half.std()) > 1e-4 and float(right_half.std()) > 1e-4:
            bilateral_symmetry = float(np.corrcoef(left_half, right_half)[0, 1])
        else:
            bilateral_symmetry = 0.0

        # Conservative thresholds so all real PA/AP/pediatric/effusion/rotated chest X-rays pass,
        # while B&W landscapes (bright sky on top), B&W portraits (dark subject in center),
        # inverted negatives, and asymmetric photographs are cleanly rejected.
        if vertical_gradient < -0.08:
            raise InvalidRadiographError(
                "La distribución de densidad de la imagen no coincide con una radiografía de tórax "
                "(por ejemplo, un paisaje en blanco y negro o fotografía con fondo claro superior). "
                "Cargue únicamente una radiografía frontal de tórax (PA o AP).",
                details={"reason": "non_thoracic_vertical_profile"},
            )

        if mediastinum_contrast < -0.10:
            raise InvalidRadiographError(
                "La imagen no presenta la silueta mediastínica y campos pulmonares esperados en "
                "una radiografía frontal de tórax (por ejemplo, una fotografía o retrato en blanco y negro). "
                "Cargue únicamente una radiografía frontal de tórax (PA o AP).",
                details={"reason": "non_thoracic_mediastinal_profile"},
            )

        if vertical_gradient < 0.04 and mediastinum_contrast < 0.02:
            raise InvalidRadiographError(
                "No se detectó la estructura anatómica característica de una radiografía de tórax "
                "(campos pulmonares, mediastino y silueta diafragmática). "
                "Cargue únicamente una radiografía frontal de tórax (PA o AP).",
                details={"reason": "non_thoracic_structure"},
            )

        if corner_vs_lower_center < -0.15:
            raise InvalidRadiographError(
                "El patrón de contraste no corresponde a una radiografía frontal de tórax "
                "(zonas superiores externas más claras que la base torácica). "
                "Cargue únicamente una radiografía frontal de tórax (PA o AP).",
                details={"reason": "non_thoracic_density_layout"},
            )

        if bilateral_symmetry < 0.25:
            raise InvalidRadiographError(
                "La imagen carece de la simetría estructural esperada en una proyección frontal "
                "de tórax (PA o AP). Cargue únicamente una radiografía de tórax válida.",
                details={"reason": "asymmetric_non_thoracic_scene"},
            )
