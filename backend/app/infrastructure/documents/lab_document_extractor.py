"""In-memory text extractor for uploaded clinical laboratory reports (PDF, TXT, CSV).

Processes files strictly in memory (BytesIO), enforces size and format safety checks,
never writes sensitive medical reports to disk, and rejects encrypted or unreadable payloads.
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from app.domain.exceptions.domain_exceptions import (
    InvalidInputError,
    PayloadTooLargeError,
    UnsupportedMediaError,
)
from app.domain.interfaces.lab_interfaces import LabDocumentTextExtractor

ALLOWED_DOCUMENT_EXTENSIONS = {".pdf", ".txt", ".csv"}
MAX_PDF_PAGES = 15


class InMemoryLabDocumentExtractor(LabDocumentTextExtractor):
    """Safely extracts raw text from uploaded PDF/TXT/CSV lab documents in memory only."""

    def __init__(self, max_upload_size_mb: int = 10) -> None:
        self._max_size_bytes = max_upload_size_mb * 1024 * 1024

    def extract_text(
        self,
        filename: str,
        content_type: str,
        raw_bytes: bytes,
    ) -> tuple[str, str]:
        if not raw_bytes:
            raise InvalidInputError(
                "El archivo cargado está vacío. Seleccione un documento de resultados de laboratorio válido."
            )

        if len(raw_bytes) > self._max_size_bytes:
            limit_mb = self._max_size_bytes // (1024 * 1024)
            raise PayloadTooLargeError(
                f"El archivo supera el tamaño máximo permitido de {limit_mb} MB."
            )

        extension = Path(filename or "").suffix.lower()
        normalized_mime = (content_type or "").split(";")[0].strip().lower()

        is_pdf = extension == ".pdf" or normalized_mime == "application/pdf"
        is_text = extension in {".txt", ".csv"} or normalized_mime in {"text/plain", "text/csv"}

        if not is_pdf and not is_text:
            raise UnsupportedMediaError(
                "Formato de documento no admitido directamente en el servidor. "
                "Cargue un archivo PDF, TXT, CSV o una imagen JPG/PNG desde la interfaz."
            )

        if is_pdf:
            if not raw_bytes.startswith(b"%PDF-"):
                raise UnsupportedMediaError(
                    "El contenido binario del archivo no corresponde a un documento PDF válido."
                )
            return self._extract_pdf_text(raw_bytes), "pdf"

        return self._decode_plain_text(raw_bytes), "text"

    def _extract_pdf_text(self, raw_bytes: bytes) -> str:
        try:
            reader = PdfReader(BytesIO(raw_bytes))
            if reader.is_encrypted:
                raise InvalidInputError(
                    "El PDF está protegido con contraseña y no puede leerse automáticamente. "
                    "Desbloquee el documento o ingrese los valores manualmente."
                )
            pages = reader.pages[:MAX_PDF_PAGES]
            chunks: list[str] = []
            for page in pages:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    chunks.append(page_text)
            combined = "\n".join(chunks).strip()
        except InvalidInputError:
            raise
        except (PdfReadError, ValueError, OSError) as exc:
            raise InvalidInputError(
                "El archivo PDF está dañado o no pudo procesarse de forma segura."
            ) from exc

        if len(combined) < 10:
            raise InvalidInputError(
                "Este PDF parece ser un documento escaneado como imagen sin texto seleccionable. "
                "Suba una captura o foto del examen en formato JPG o PNG para activar la lectura OCR automática.",
                details={"reason": "scanned_pdf_no_text"},
            )
        return combined

    def _decode_plain_text(self, raw_bytes: bytes) -> str:
        for encoding in ("utf-8-sig", "utf-8", "latin-1"):
            try:
                decoded = raw_bytes.decode(encoding)
                if decoded.strip():
                    return decoded
            except UnicodeDecodeError:
                continue
        raise InvalidInputError(
            "No fue posible leer el contenido de texto del archivo cargado."
        )
