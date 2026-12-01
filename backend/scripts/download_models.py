"""Descarga los artefactos de modelos aprobados desde Supabase Storage (bucket privado).

Se ejecuta en el build de Render, porque los modelos no se suben a Git.
Lee SUPABASE_URL, SUPABASE_STORAGE_KEY, SUPABASE_STORAGE_BUCKET y MODEL_PATH.
Imprime el SHA-256 de cada archivo para compararlo con ai_models.artifact_hash.
"""

from __future__ import annotations

import hashlib
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
DEFAULT_TARGET_DIR = BACKEND_DIR / "model_artifacts"
ARTIFACTS = ("xray_model_v1.0.0.pt", "lab_model_v1.0.0.joblib")


def main() -> int:
    url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    key = os.environ.get("SUPABASE_STORAGE_KEY", "").strip()
    bucket = os.environ.get("SUPABASE_STORAGE_BUCKET", "sanova-models").strip()

    if not url or not key:
        print("[models] SUPABASE_URL o SUPABASE_STORAGE_KEY sin configurar; se omite la descarga.")
        return 0

    target = Path(os.environ.get("MODEL_PATH", "").strip() or DEFAULT_TARGET_DIR)
    target.mkdir(parents=True, exist_ok=True)

    for name in ARTIFACTS:
        request = urllib.request.Request(
            f"{url}/storage/v1/object/{bucket}/{name}",
            headers={"Authorization": f"Bearer {key}", "apikey": key},
        )
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                data = response.read()
        except urllib.error.HTTPError as exc:
            print(f"[models] Error HTTP {exc.code} al descargar {name}", file=sys.stderr)
            return 1
        except urllib.error.URLError as exc:
            print(f"[models] No se pudo conectar a Supabase Storage: {exc.reason}", file=sys.stderr)
            return 1

        (target / name).write_bytes(data)
        digest = hashlib.sha256(data).hexdigest()
        print(f"[models] {name}: {len(data) / 1_000_000:.2f} MB  sha256={digest}")

    print(f"[models] Artefactos guardados en {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())