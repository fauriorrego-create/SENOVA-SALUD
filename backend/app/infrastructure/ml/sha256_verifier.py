from functools import lru_cache
import hashlib
import hmac
from pathlib import Path


@lru_cache(maxsize=32)
def _cached_sha256(resolved_path: str, mtime_ns: int, size_bytes: int) -> str:
    hasher = hashlib.sha256()
    with Path(resolved_path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def compute_file_sha256(file_path: Path) -> str:
    """Compute hex SHA-256 checksum of a model artifact in streaming chunks (stat-keyed cache)."""

    stat = file_path.stat()
    return _cached_sha256(str(file_path.resolve()), stat.st_mtime_ns, stat.st_size)


def verify_artifact_sha256(file_path: Path, expected_sha256: str) -> bool:
    """Verify artifact integrity using constant-time digest comparison."""

    if not file_path.is_file() or not expected_sha256.strip():
        return False
    actual = compute_file_sha256(file_path)
    return hmac.compare_digest(actual.lower(), expected_sha256.strip().lower())
