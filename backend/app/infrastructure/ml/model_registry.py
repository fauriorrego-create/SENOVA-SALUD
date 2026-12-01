"""Helpers to resolve local model directories, manifests, and PostgreSQL active SHA-256 records."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from app.infrastructure.config.settings import Settings

BACKEND_ROOT = Path(__file__).resolve().parents[3]
REPO_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_BACKEND_MODELS_DIR = BACKEND_ROOT / "model_artifacts"
DEFAULT_LOCAL_MODELS_DIR = REPO_ROOT / "machine_learning" / "models"
XRAY_MANIFEST_PATH = REPO_ROOT / "docs" / "models" / "xray_txrv_densenet121_v1.0.0_manifest.json"
LAB_MANIFEST_PATH = REPO_ROOT / "docs" / "models" / "lab_model_v1.0.0_manifest.json"


@dataclass(frozen=True, slots=True)
class RegisteredModelMetadata:
    module_code: str
    name: str
    version: str
    architecture: str
    artifact_hash: str
    status: str
    supported_finding_codes: tuple[str, ...] = ()


def _directory_has_model_artifacts(directory: Path) -> bool:
    if not directory.is_dir():
        return False
    return any(directory.glob("*.pt")) or any(directory.glob("*.joblib"))


def resolve_models_directory(settings: Settings | None, explicit_model_path: str = "") -> Path | None:
    """Resolve the model artifacts directory safely across local dev and cloud deploys (e.g. Render).

    Resolution order:
    1. Explicit `explicit_model_path` or `settings.model_path` (absolute, or relative to CWD,
       `backend/`, or repo root).
    2. When empty AND `settings.database_url` is configured:
       a. `backend/model_artifacts` (target of `backend/scripts/download_models.py`) if populated.
       b. `machine_learning/models` (local gitignored directory) if present.
       c. `backend/model_artifacts` if present as an empty directory.
    3. If both `model_path` and `database_url` are empty (unconfigured test mode), return None.
    """
    raw_path = (
        explicit_model_path.strip().strip('"').strip("'")
        or (settings.model_path.strip().strip('"').strip("'") if settings else "")
    )
    if raw_path:
        direct = Path(raw_path)
        if direct.exists():
            return direct
        if not direct.is_absolute():
            for base in (BACKEND_ROOT, REPO_ROOT):
                candidate = base / direct
                if candidate.exists():
                    return candidate
        return None
    if settings is not None and settings.database_url.strip():
        if _directory_has_model_artifacts(DEFAULT_BACKEND_MODELS_DIR):
            return DEFAULT_BACKEND_MODELS_DIR
        if _directory_has_model_artifacts(DEFAULT_LOCAL_MODELS_DIR):
            return DEFAULT_LOCAL_MODELS_DIR
        if DEFAULT_LOCAL_MODELS_DIR.is_dir():
            return DEFAULT_LOCAL_MODELS_DIR
        if DEFAULT_BACKEND_MODELS_DIR.is_dir():
            return DEFAULT_BACKEND_MODELS_DIR
        return None
    return None


def load_json_manifest(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def get_active_model_metadata(
    settings: Settings | None,
    module_code: str,
) -> RegisteredModelMetadata | None:
    """Query the active registered AIModelRecord for a module from PostgreSQL."""
    if settings is None or not settings.database_url.strip():
        return None
    from sqlalchemy import select
    from sqlalchemy.exc import SQLAlchemyError

    from app.infrastructure.database.models import AIModelRecord, ModuleModel
    from app.infrastructure.database.session import session_scope

    try:
        with session_scope(settings) as session:
            stmt = (
                select(AIModelRecord)
                .join(ModuleModel, AIModelRecord.module_id == ModuleModel.id)
                .where(
                    ModuleModel.code == module_code,
                    AIModelRecord.status == "active",
                )
                .order_by(AIModelRecord.id.desc())
            )
            record = session.scalars(stmt).first()
            if record is None:
                return None
            codes: tuple[str, ...] = ()
            if record.supported_finding_codes:
                try:
                    parsed = json.loads(record.supported_finding_codes)
                    if isinstance(parsed, list):
                        codes = tuple(str(item) for item in parsed)
                except json.JSONDecodeError:
                    codes = ()
            return RegisteredModelMetadata(
                module_code=module_code,
                name=record.name,
                version=record.version,
                architecture=record.architecture,
                artifact_hash=record.artifact_hash,
                status=record.status,
                supported_finding_codes=codes,
            )
    except SQLAlchemyError:
        return None
