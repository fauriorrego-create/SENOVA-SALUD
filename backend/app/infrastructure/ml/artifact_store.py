"""Backend-only private Supabase Storage client with strict path, size, and SHA-256 verification."""

from pathlib import Path
import re

import httpx

from app.domain.exceptions.domain_exceptions import ServiceUnavailableError
from app.infrastructure.config.settings import Settings
from app.infrastructure.ml.sha256_verifier import verify_artifact_sha256
from app.infrastructure.ml.storage_setup import (
    SANOVA_MODELS_BUCKET,
    SUPABASE_FREE_MAX_OBJECT_BYTES,
)

# Enforces versioned routes only: xray/v1.0.0/xray_model_v1.0.0.pt or lab/v1.0.0/lab_model_v1.0.0.joblib
ALLOWED_ARTIFACT_PATH_PATTERN = re.compile(
    r"^(xray|lab)/v[0-9]+\.[0-9]+\.[0-9]+([a-zA-Z0-9._-]*)?/[a-zA-Z0-9._-]+\.(pt|joblib|json)$"
)


def validate_versioned_artifact_path(object_path: str) -> str:
    """Reject path traversal, unversioned paths, datasets, images, or arbitrary files."""

    cleaned = object_path.strip().lstrip("/")
    if ".." in cleaned or not ALLOWED_ARTIFACT_PATH_PATTERN.match(cleaned):
        raise ValueError(
            f"Ruta de artefacto no autorizada ('{object_path}'). "
            "Solo se admiten rutas versionadas bajo 'xray/v<semver>/' o 'lab/v<semver>/' con extensión .pt, .joblib o .json."
        )
    return cleaned


class PrivateModelArtifactStore:
    """Downloads approved model artifacts exclusively from the private backend bucket with SHA-256 check."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @property
    def is_configured(self) -> bool:
        return bool(
            self._settings.supabase_url.strip()
            and self._settings.supabase_storage_key.strip()
            and self._settings.supabase_storage_bucket.strip() == SANOVA_MODELS_BUCKET
        )

    def download_verified_artifact(
        self,
        object_path: str,
        expected_sha256: str,
        destination_dir: Path,
        timeout_seconds: float = 30.0,
    ) -> Path:
        """Download a private artifact from Supabase Storage and verify size + SHA-256 before returning."""

        safe_path = validate_versioned_artifact_path(object_path)
        if not expected_sha256.strip():
            raise ServiceUnavailableError(
                "El artefacto no cuenta con un hash SHA-256 registrado y no puede cargarse."
            )

        destination_dir.mkdir(parents=True, exist_ok=True)
        local_target = destination_dir / Path(safe_path).name

        # Reuse cached local file only if its SHA-256 already matches the approved digest
        if local_target.is_file() and verify_artifact_sha256(local_target, expected_sha256):
            return local_target

        if not self.is_configured:
            raise ServiceUnavailableError(
                "Supabase Storage privado no está configurado en las variables de entorno del backend."
            )

        base_url = self._settings.supabase_url.strip().rstrip("/")
        bucket = self._settings.supabase_storage_bucket.strip()
        download_url = f"{base_url}/storage/v1/object/authenticated/{bucket}/{safe_path}"
        headers = {
            "Authorization": f"Bearer {self._settings.supabase_storage_key.strip()}",
            "apikey": self._settings.supabase_storage_key.strip(),
        }

        temp_target = destination_dir / f".{local_target.name}.download"
        try:
            total_bytes = 0
            with httpx.stream("GET", download_url, headers=headers, timeout=timeout_seconds) as response:
                if response.status_code != 200:
                    raise ServiceUnavailableError(
                        f"No fue posible descargar el artefacto privado desde Supabase Storage (HTTP {response.status_code})."
                    )
                with temp_target.open("wb") as handle:
                    for chunk in response.iter_bytes(chunk_size=65536):
                        total_bytes += len(chunk)
                        if total_bytes > SUPABASE_FREE_MAX_OBJECT_BYTES:
                            raise ServiceUnavailableError(
                                "El artefacto supera el límite máximo permitido de 50 MB en Supabase Storage."
                            )
                        handle.write(chunk)

            if not verify_artifact_sha256(temp_target, expected_sha256):
                temp_target.unlink(missing_ok=True)
                raise ServiceUnavailableError(
                    "La verificación SHA-256 del artefacto descargado falló; carga bloqueada por seguridad."
                )

            temp_target.replace(local_target)
            return local_target
        except Exception:
            temp_target.unlink(missing_ok=True)
            raise

    def upload_approved_artifact(
        self,
        local_file: Path,
        object_path: str,
        expected_sha256: str,
        approved_for_production: bool,
        content_type: str = "application/octet-stream",
        timeout_seconds: float = 30.0,
    ) -> str:
        """Upload a verified model or manifest to private `sanova-models` ONLY if formally approved."""

        if not approved_for_production:
            raise ServiceUnavailableError(
                "No se permite subir a Supabase Storage un modelo candidato sin aprobación formal previa."
            )
        safe_path = validate_versioned_artifact_path(object_path)
        if not local_file.is_file():
            raise ServiceUnavailableError(f"El archivo local '{local_file.name}' no existe.")
        if local_file.stat().st_size > SUPABASE_FREE_MAX_OBJECT_BYTES:
            raise ServiceUnavailableError("El artefacto excede el límite de 50 MB del plan gratuito.")
        if content_type not in ("application/octet-stream", "application/json"):
            raise ValueError(f"Tipo MIME no autorizado para sanova-models: {content_type}")
        if not verify_artifact_sha256(local_file, expected_sha256):
            raise ServiceUnavailableError("La verificación SHA-256 previa a la carga falló.")
        if not self.is_configured:
            raise ServiceUnavailableError(
                "Configure SUPABASE_URL y SUPABASE_STORAGE_KEY en backend/.env para subir artefactos aprobados."
            )

        base_url = self._settings.supabase_url.strip().rstrip("/")
        bucket = self._settings.supabase_storage_bucket.strip()
        upload_url = f"{base_url}/storage/v1/object/{bucket}/{safe_path}"
        headers = {
            "Authorization": f"Bearer {self._settings.supabase_storage_key.strip()}",
            "apikey": self._settings.supabase_storage_key.strip(),
            "Content-Type": content_type,
            "x-upsert": "false",
        }
        response = httpx.post(
            upload_url,
            headers=headers,
            content=local_file.read_bytes(),
            timeout=timeout_seconds,
        )
        if response.status_code not in (200, 201):
            raise ServiceUnavailableError(
                f"Error al cargar el artefacto aprobado en Supabase Storage (HTTP {response.status_code})."
            )
        return safe_path
