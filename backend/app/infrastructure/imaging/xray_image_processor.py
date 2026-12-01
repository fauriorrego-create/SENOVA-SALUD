from io import BytesIO
import os
from pathlib import Path
import tempfile

from PIL import Image, UnidentifiedImageError

from app.domain.entities.xray import ValidatedXrayImage, XrayImagePayload
from app.domain.exceptions.domain_exceptions import (
    InvalidInputError,
    PayloadTooLargeError,
    UnsupportedMediaError,
)
from app.domain.interfaces.xray_interfaces import XrayImageProcessor

ALLOWED_MIME_TYPES = {
    "image/jpeg",
    "image/jpg",
    "image/pjpeg",
    "image/png",
    "image/x-png",
}
FALLBACK_EMPTY_MIME_TYPES = {"", "application/octet-stream"}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
ALLOWED_PIL_FORMATS = {"JPEG", "PNG"}
MIN_DIMENSION_PX = 64
MAX_DIMENSION_PX = 8192

# Guard against decompression bomb attacks
Image.MAX_IMAGE_PIXELS = MAX_DIMENSION_PX * MAX_DIMENSION_PX


def _has_valid_magic_bytes(data: bytes) -> bool:
    is_jpeg = len(data) >= 3 and data[:3] == b"\xff\xd8\xff"
    is_png = len(data) >= 8 and data[:8] == b"\x89PNG\r\n\x1a\n"
    return is_jpeg or is_png


class PillowXrayImageProcessor(XrayImageProcessor):
    """Validates real image content, strips EXIF metadata, and guarantees temp cleanup (RF-012, RF-032)."""

    def __init__(self, max_upload_size_mb: int = 10) -> None:
        self._max_size_bytes = max_upload_size_mb * 1024 * 1024

    def validate_and_sanitize(self, payload: XrayImagePayload) -> ValidatedXrayImage:
        if payload.size_bytes <= 0 or not payload.raw_bytes:
            raise InvalidInputError(
                "El archivo enviado está vacío. Cargue una imagen radiográfica válida."
            )

        if payload.size_bytes > self._max_size_bytes:
            limit_mb = self._max_size_bytes // (1024 * 1024)
            raise PayloadTooLargeError(
                f"El archivo supera el tamaño máximo permitido de {limit_mb} MB."
            )

        extension = Path(payload.filename or "").suffix.lower()
        normalized_mime = (payload.content_type or "").split(";")[0].strip().lower()
        mime_ok = normalized_mime in ALLOWED_MIME_TYPES or normalized_mime in FALLBACK_EMPTY_MIME_TYPES
        if not mime_ok or extension not in ALLOWED_EXTENSIONS:
            raise UnsupportedMediaError(
                "Formato de archivo no admitido. Envíe únicamente imágenes JPG o PNG."
            )

        if not _has_valid_magic_bytes(payload.raw_bytes):
            raise UnsupportedMediaError(
                "El contenido binario del archivo no corresponde a una imagen JPG o PNG válida."
            )

        temp_path: str | None = None
        try:
            # Write to an isolated temporary file to validate safely, always removed in finally
            with tempfile.NamedTemporaryFile(
                prefix="sanova_xray_",
                suffix=extension,
                delete=False,
            ) as tmp_file:
                tmp_file.write(payload.raw_bytes)
                temp_path = tmp_file.name

            try:
                with Image.open(temp_path) as verify_img:
                    detected_format = (verify_img.format or "").upper()
                    verify_img.verify()

                with Image.open(temp_path) as img:
                    img.load()
                    width, height = img.size
                    if detected_format not in ALLOWED_PIL_FORMATS:
                        raise UnsupportedMediaError(
                            "El formato real de la imagen no corresponde a JPG ni PNG."
                        )

                    if width < MIN_DIMENSION_PX or height < MIN_DIMENSION_PX:
                        raise InvalidInputError(
                            f"La resolución de la imagen ({width} × {height} px) es menor al mínimo permitido ({MIN_DIMENSION_PX} × {MIN_DIMENSION_PX} px)."
                        )

                    if width > MAX_DIMENSION_PX or height > MAX_DIMENSION_PX:
                        raise InvalidInputError(
                            f"La resolución de la imagen ({width} × {height} px) supera el máximo permitido ({MAX_DIMENSION_PX} × {MAX_DIMENSION_PX} px)."
                        )

                    # Re-encode clean pixel buffer to strip all EXIF/XMP/ICC metadata (CONSTITUTION §6)
                    clean_img = img.convert("RGB")
                    output_buffer = BytesIO()
                    clean_img.save(output_buffer, format="PNG")
                    sanitized_bytes = output_buffer.getvalue()
            except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
                raise InvalidInputError(
                    "La imagen cargada está corrupta o no puede procesarse de forma segura."
                ) from exc

            return ValidatedXrayImage(
                width=width,
                height=height,
                format_name=detected_format,
                size_bytes=len(sanitized_bytes),
                sanitized_bytes=sanitized_bytes,
            )
        finally:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError:
                    pass
