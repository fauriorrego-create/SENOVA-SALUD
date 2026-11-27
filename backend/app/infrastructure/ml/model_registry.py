"""Helpers to resolve local model directories, manifests, and PostgreSQL active SHA-256 records."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.infrastructure.config.settings import Settings
from app.infrastructure.database.models import AIModelRecord, ModuleModel
from app.infrastructure.database.session import session_scope

REPO_ROOT = Path(__file__).resolve().parents[4]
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


def resolve_models_directory(settings: Settings | None, explicit_model_path: str = "") -> Path | None:
    """Resolve the model artifacts directory safely.

    - If `explicit_model_path` or `settings.model_path` is provided, use it directly.
    - If empty AND `settings.database_url` is configured (live backend environment),
      fall back to the repository's local gitignored `machine_learning/models` directory.
    - If both `model_path` and `database_url` are empty (unconfigured test mode), return None.
    """
    raw_path = explicit_model_path.strip() or (settings.model_path.strip() if settings else "")
    if raw_path:
        path = Path(raw_path)
        return path if path.exists() else None
    if settings is not None and settings.database_url.strip():
        return DEFAULT_LOCAL_MODELS_DIR if DEFAULT_LOCAL_MODELS_DIR.is_dir() else None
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
