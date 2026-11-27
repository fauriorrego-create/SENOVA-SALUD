"""Idempotent setup and verification for the private Supabase Storage bucket `sanova-models` (T17)."""

from dataclasses import dataclass
import sys

from sqlalchemy import text
from sqlalchemy.engine import Engine

from app.infrastructure.config.settings import Settings
from app.infrastructure.database.session import create_db_engine

SANOVA_MODELS_BUCKET = "sanova-models"
SUPABASE_FREE_MAX_OBJECT_BYTES = 50 * 1024 * 1024  # 50 MB (plan gratuito Supabase)
ALLOWED_ARTIFACT_MIME_TYPES = (
    "application/octet-stream",
    "application/json",
)


@dataclass(frozen=True)
class StorageBucketAudit:
    bucket_id: str
    exists: bool
    is_public: bool
    file_size_limit: int | None
    allowed_mime_types: tuple[str, ...]
    buckets_rls_enabled: bool
    objects_rls_enabled: bool
    public_or_client_policies: tuple[str, ...]

    @property
    def is_secure_private_bucket(self) -> bool:
        return (
            self.exists
            and not self.is_public
            and self.buckets_rls_enabled
            and self.objects_rls_enabled
            and len(self.public_or_client_policies) == 0
            and self.file_size_limit is not None
            and self.file_size_limit <= SUPABASE_FREE_MAX_OBJECT_BYTES
        )


def ensure_private_models_bucket(engine: Engine) -> StorageBucketAudit:
    """Create or harden the private `sanova-models` bucket without exposing any public policies."""

    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
                VALUES (:bucket_id, :bucket_id, false, :size_limit, :mime_types)
                ON CONFLICT (id) DO UPDATE
                SET
                    public = false,
                    file_size_limit = EXCLUDED.file_size_limit,
                    allowed_mime_types = EXCLUDED.allowed_mime_types
                """
            ),
            {
                "bucket_id": SANOVA_MODELS_BUCKET,
                "size_limit": SUPABASE_FREE_MAX_OBJECT_BYTES,
                "mime_types": list(ALLOWED_ARTIFACT_MIME_TYPES),
            },
        )

    return audit_private_models_bucket(engine)


def audit_private_models_bucket(engine: Engine) -> StorageBucketAudit:
    """Inspect bucket metadata, size limit, MIME allowlist, RLS state, and client policies."""

    with engine.connect() as conn:
        row = (
            conn.execute(
                text(
                    """
                    SELECT id, public, file_size_limit, allowed_mime_types
                    FROM storage.buckets
                    WHERE id = :bucket_id
                    """
                ),
                {"bucket_id": SANOVA_MODELS_BUCKET},
            )
            .mappings()
            .first()
        )

        rls_rows = conn.execute(
            text(
                """
                SELECT c.relname, c.relrowsecurity
                FROM pg_class c
                JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE n.nspname = 'storage' AND c.relname IN ('buckets', 'objects')
                """
            )
        ).fetchall()
        rls_map = {str(name): bool(enabled) for name, enabled in rls_rows}

        policy_rows = conn.execute(
            text(
                """
                SELECT policyname, roles::text, qual, with_check
                FROM pg_policies
                WHERE schemaname = 'storage'
                  AND tablename = 'objects'
                  AND (
                    coalesce(qual, '') ILIKE '%' || :bucket_id || '%'
                    OR coalesce(with_check, '') ILIKE '%' || :bucket_id || '%'
                    OR roles::text ILIKE '%anon%'
                    OR roles::text ILIKE '%public%'
                    OR roles::text ILIKE '%authenticated%'
                  )
                """
            ),
            {"bucket_id": SANOVA_MODELS_BUCKET},
        ).fetchall()

    if row is None:
        return StorageBucketAudit(
            bucket_id=SANOVA_MODELS_BUCKET,
            exists=False,
            is_public=False,
            file_size_limit=None,
            allowed_mime_types=(),
            buckets_rls_enabled=rls_map.get("buckets", False),
            objects_rls_enabled=rls_map.get("objects", False),
            public_or_client_policies=tuple(str(r[0]) for r in policy_rows),
        )

    return StorageBucketAudit(
        bucket_id=str(row["id"]),
        exists=True,
        is_public=bool(row["public"]),
        file_size_limit=int(row["file_size_limit"]) if row["file_size_limit"] is not None else None,
        allowed_mime_types=tuple(row["allowed_mime_types"] or ()),
        buckets_rls_enabled=rls_map.get("buckets", False),
        objects_rls_enabled=rls_map.get("objects", False),
        public_or_client_policies=tuple(str(r[0]) for r in policy_rows),
    )


def main() -> int:
    settings = Settings()
    engine = create_db_engine(settings)
    audit = ensure_private_models_bucket(engine)
    print("SANOVA_STORAGE_BUCKET_AUDIT:", audit)
    return 0 if audit.is_secure_private_bucket else 1


if __name__ == "__main__":
    sys.exit(main())
