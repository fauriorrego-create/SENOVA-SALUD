"""Descarga los artefactos de modelos aprobados desde Supabase Storage (bucket privado).

Se ejecuta en el build de Render, porque los modelos no se suben a Git.
Lee SUPABASE_URL, SUPABASE_STORAGE_KEY, SUPABASE_STORAGE_BUCKET y MODEL_PATH.
Imprime el SHA-256 de cada archivo para compararlo con ai_models.artifact_hash.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parent
DEFAULT_TARGET_DIR = BACKEND_DIR / "model_artifacts"

ARTIFACTS: tuple[dict[str, object], ...] = (
    {
        "filename": "xray_model_v1.0.0.pt",
        "object_paths": ("xray/v1.0.0/xray_model_v1.0.0.pt", "xray_model_v1.0.0.pt"),
        "manifest": REPO_ROOT / "docs" / "models" / "xray_txrv_densenet121_v1.0.0_manifest.json",
    },
    {
        "filename": "lab_model_v1.0.0.joblib",
        "object_paths": ("lab/v1.0.0/lab_model_v1.0.0.joblib", "lab_model_v1.0.0.joblib"),
        "manifest": REPO_ROOT / "docs" / "models" / "lab_model_v1.0.0_manifest.json",
    },
)


def _read_expected_sha256(manifest_path: Path) -> str | None:
    if not manifest_path.is_file():
        return None
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        sha = str(data.get("artifact", {}).get("sha256", "")).strip().lower()
        return sha if len(sha) == 64 else None
    except (OSError, json.JSONDecodeError, AttributeError):
        return None


def _file_sha256(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest().lower()


def _resolve_target_dir() -> Path:
    raw = os.environ.get("MODEL_PATH", "").strip().strip('"').strip("'")
    if not raw:
        return DEFAULT_TARGET_DIR
    candidate = Path(raw)
    return candidate if candidate.is_absolute() else (BACKEND_DIR / candidate)


def _download_object(url: str, bucket: str, key: str, object_paths: tuple[str, ...]) -> tuple[bytes, str]:
    last_error = "Sin respuesta de Supabase Storage."
    headers = {"Authorization": f"Bearer {key}", "apikey": key}
    for obj_path in object_paths:
        for prefix in ("storage/v1/object/authenticated", "storage/v1/object"):
            endpoint = f"{url}/{prefix}/{bucket}/{obj_path.lstrip('/')}"
            request = urllib.request.Request(endpoint, headers=headers)
            try:
                with urllib.request.urlopen(request, timeout=180) as response:
                    data = response.read()
                    if data:
                        return data, obj_path
            except urllib.error.HTTPError as exc:
                last_error = f"HTTP {exc.code} en {obj_path}"
            except urllib.error.URLError as exc:
                last_error = f"Error de conexión a Supabase Storage: {exc.reason}"
    raise RuntimeError(last_error)


def main() -> int:
    url = os.environ.get("SUPABASE_URL", "").strip().strip('"').strip("'").rstrip("/")
    key = os.environ.get("SUPABASE_STORAGE_KEY", "").strip().strip('"').strip("'")
    bucket = os.environ.get("SUPABASE_STORAGE_BUCKET", "sanova-models").strip().strip('"').strip("'")

    if not url or not key:
        print("[models] SUPABASE_URL o SUPABASE_STORAGE_KEY sin configurar; se omite la descarga.")
        return 0

    target = _resolve_target_dir()
    target.mkdir(parents=True, exist_ok=True)

    for spec in ARTIFACTS:
        name = str(spec["filename"])
        object_paths = tuple(spec["object_paths"])  # type: ignore[arg-type]
        manifest_path = Path(spec["manifest"])  # type: ignore[arg-type]
        expected_sha = _read_expected_sha256(manifest_path)
        dest_file = target / name

        if dest_file.is_file() and expected_sha and _file_sha256(dest_file) == expected_sha:
            print(f"[models] {name}: ya presente y verificado por SHA-256.")
            continue

        try:
            data, matched_path = _download_object(url, bucket, key, object_paths)
        except RuntimeError as exc:
            print(f"[models] Error al descargar {name}: {exc}", file=sys.stderr)
            return 1

        digest = hashlib.sha256(data).hexdigest().lower()
        if expected_sha and digest != expected_sha:
            print(
                f"[models] SHA-256 inválido para {name} desde {matched_path}: "
                f"obtenido={digest} esperado={expected_sha}",
                file=sys.stderr,
            )
            return 1

        tmp_file = target / f".{name}.tmp"
        tmp_file.write_bytes(data)
        tmp_file.replace(dest_file)
        print(f"[models] {name} ({matched_path}): {len(data) / 1_000_000:.2f} MB  sha256={digest}")

    print(f"[models] Artefactos verificados y guardados en {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())