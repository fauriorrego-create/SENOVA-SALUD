"""Offline & Supabase readiness verifier for the candidate laboratory model `sanova-models/lab/v1.0.0/`.

Verifies artifact existence, SHA-256 match against manifest, size <= 50 MB, versioned path
validity, Python 3.14.8 compatibility, dependency alignment, and private Supabase bucket security.
Does NOT upload, activate, or register the candidate in `ai_models`.
"""

from __future__ import annotations

import json
from pathlib import Path
import platform
import sys

from app.infrastructure.config.settings import Settings
from app.infrastructure.database.session import create_db_engine
from app.infrastructure.ml.artifact_store import validate_versioned_artifact_path
from app.infrastructure.ml.sha256_verifier import compute_file_sha256, verify_artifact_sha256
from app.infrastructure.ml.storage_setup import (
    SUPABASE_FREE_MAX_OBJECT_BYTES,
    audit_private_models_bucket,
)

REPO_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_ARTIFACT = REPO_ROOT / "machine_learning" / "models" / "lab_model_v1.0.0.joblib"
DEFAULT_MANIFEST = REPO_ROOT / "docs" / "models" / "lab_model_v1.0.0_manifest.json"


def audit_lab_candidate_readiness(
    artifact_path: Path = DEFAULT_ARTIFACT,
    manifest_path: Path = DEFAULT_MANIFEST,
    check_supabase_bucket: bool = True,
) -> dict[str, object]:
    """Run all pre-upload checks for the candidate lab artifact without activating or uploading it."""

    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifiesto no encontrado: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    artifact_meta = manifest["artifact"]
    expected_sha256 = str(artifact_meta["sha256"])
    target_artifact_path = validate_versioned_artifact_path(
        str(artifact_meta["target_storage_object_path"])
    )
    target_manifest_path = validate_versioned_artifact_path(
        f"lab/v{manifest['model_version']}/{manifest_path.name}"
    )

    artifact_exists = artifact_path.is_file()
    actual_size = artifact_path.stat().st_size if artifact_exists else 0
    sha256_ok = verify_artifact_sha256(artifact_path, expected_sha256) if artifact_exists else False
    actual_sha256 = compute_file_sha256(artifact_path) if artifact_exists else None

    settings = Settings()
    bucket_audit_dict: dict[str, object] = {"checked": False}
    if check_supabase_bucket and settings.database_url.strip():
        engine = create_db_engine(settings)
        audit = audit_private_models_bucket(engine)
        bucket_audit_dict = {
            "checked": True,
            "bucket_id": audit.bucket_id,
            "exists": audit.exists,
            "is_public": audit.is_public,
            "file_size_limit": audit.file_size_limit,
            "allowed_mime_types": list(audit.allowed_mime_types),
            "rls_enabled": audit.buckets_rls_enabled and audit.objects_rls_enabled,
            "public_or_client_policies": list(audit.public_or_client_policies),
            "is_secure_private_bucket": audit.is_secure_private_bucket,
        }

    return {
        "candidate_status": manifest.get("status"),
        "approved_for_production": bool(manifest.get("approved_for_production", False)),
        "python_runtime_local": platform.python_version(),
        "python_runtime_manifest": manifest["runtime_environment"]["python_version"],
        "python_exact_match": platform.python_version() == manifest["runtime_environment"]["python_version"],
        "manifest_dependencies": manifest["runtime_environment"],
        "artifact_exists": artifact_exists,
        "artifact_size_bytes": actual_size,
        "within_50mb_free_limit": 0 < actual_size <= SUPABASE_FREE_MAX_OBJECT_BYTES,
        "sha256_expected": expected_sha256,
        "sha256_actual": actual_sha256,
        "sha256_verified": sha256_ok,
        "validated_storage_paths": {
            "artifact": target_artifact_path,
            "manifest": target_manifest_path,
        },
        "storage_env_configured": {
            "supabase_url_set": bool(settings.supabase_url.strip()),
            "supabase_storage_bucket": settings.supabase_storage_bucket,
            "supabase_storage_key_set": bool(settings.supabase_storage_key.strip()),
        },
        "supabase_bucket_audit": bucket_audit_dict,
    }


def main() -> int:
    report = audit_lab_candidate_readiness(check_supabase_bucket=True)
    print("LAB_CANDIDATE_STORAGE_AUDIT:")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if (report["sha256_verified"] and report["within_50mb_free_limit"]) else 1


if __name__ == "__main__":
    sys.exit(main())
