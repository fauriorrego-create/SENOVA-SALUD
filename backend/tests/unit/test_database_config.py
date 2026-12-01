from pathlib import Path
import re

from alembic.config import Config

from app.domain.entities.health import ServiceStatus
from app.infrastructure.config.settings import Settings
from app.infrastructure.database.session import normalize_database_url
from app.infrastructure.database.status_checker import PostgresHealthChecker
from app.infrastructure.ml.model_status_checker import LocalModelAvailabilityChecker


def test_normalize_database_url_switches_to_psycopg_and_enforces_tls_for_supabase() -> None:
    raw = "postgresql://postgres.ref:secret@aws-0-us-east-1.pooler.supabase.com:6543/postgres"
    normalized = normalize_database_url(raw)

    assert normalized.startswith("postgresql+psycopg://")
    assert "sslmode=require" in normalized


def test_normalize_database_url_converts_legacy_postgres_scheme_without_forcing_local_ssl() -> None:
    raw = "postgres://postgres:localpass@127.0.0.1:5432/sanova_local"
    normalized = normalize_database_url(raw)

    assert normalized == "postgresql+psycopg://postgres:localpass@127.0.0.1:5432/sanova_local"


def test_health_checker_handles_missing_and_unreachable_database_without_leaking_secrets() -> None:
    empty_checker = PostgresHealthChecker(database_url="")
    empty_result = empty_checker.check()
    assert empty_result.status == ServiceStatus.NOT_CONFIGURED

    secret_token = "SUPER_SECRET_PASSWORD_999"
    bad_checker = PostgresHealthChecker(
        database_url=f"postgresql://user:{secret_token}@127.0.0.1:1/nonexistent",
        connect_timeout=1,
    )
    bad_result = bad_checker.check()
    assert bad_result.status == ServiceStatus.UNAVAILABLE
    assert secret_token not in bad_result.detail


def test_alembic_ini_loads_cleanly_without_hardcoded_credentials() -> None:
    alembic_ini_path = Path(__file__).resolve().parents[2] / "alembic.ini"
    alembic_config = Config(str(alembic_ini_path))

    script_location = alembic_config.get_main_option("script_location")
    assert script_location is not None
    assert Path(script_location).name == "migrations"
    assert not alembic_config.get_main_option("sqlalchemy.url")


def test_user_facing_status_messages_do_not_expose_internal_task_codes() -> None:
    db_result = PostgresHealthChecker(database_url="").check()
    ml_result = LocalModelAvailabilityChecker(model_path="").check()
    task_code_pattern = re.compile(r"\bT\d{2}\b")

    for message in (db_result.detail, ml_result.xray.detail, ml_result.lab.detail):
        assert not task_code_pattern.search(message), f"Internal task code leaked: {message}"


def test_settings_assembles_encoded_database_url_from_db_components() -> None:
    settings = Settings(
        _env_file=None,
        db_host="aws-2-us-east-1.pooler.supabase.com",
        db_port=5432,
        db_name="postgres",
        db_user="postgres.glvkomhwitsasvdyhklb",
        db_password="p@ss:w/ord#123%+",
        db_ssl_mode="require",
    )

    assert settings.database_url == (
        "postgresql+psycopg://postgres.glvkomhwitsasvdyhklb:"
        "p%40ss%3Aw%2Ford%23123%25%2B"
        "@aws-2-us-east-1.pooler.supabase.com:5432/postgres?sslmode=require"
    )


def test_settings_respects_explicit_empty_database_url_over_db_components() -> None:
    settings = Settings(
        _env_file=None,
        database_url="",
        db_host="aws-2-us-east-1.pooler.supabase.com",
        db_port=5432,
        db_name="postgres",
        db_user="postgres.glvkomhwitsasvdyhklb",
        db_password="secret",
        db_ssl_mode="require",
    )

    assert settings.database_url == ""


def test_settings_preserves_explicit_database_url_over_db_components() -> None:
    explicit_url = "postgresql+psycopg://custom:pass@localhost:5432/customdb"
    settings = Settings(
        _env_file=None,
        database_url=explicit_url,
        db_host="aws-2-us-east-1.pooler.supabase.com",
        db_user="postgres.glvkomhwitsasvdyhklb",
        db_password="secret",
    )

    assert settings.database_url == explicit_url


def test_settings_normalizes_cors_origins_with_trailing_slashes_quotes_and_semicolons() -> None:
    settings = Settings(
        _env_file=None,
        database_url="",
        cors_origins=' "https://sanova.vercel.app/", \'http://localhost:5173/\'; https://sanova.vercel.app ',
    )
    assert settings.cors_origins_list == [
        "https://sanova.vercel.app",
        "http://localhost:5173",
    ]


def test_resolve_models_directory_supports_backend_model_artifacts_and_relative_paths(
    tmp_path: Path,
    monkeypatch,
) -> None:
    from app.infrastructure.ml import model_registry

    artifacts_dir = tmp_path / "model_artifacts"
    artifacts_dir.mkdir()
    (artifacts_dir / "xray_model_v1.0.0.pt").write_bytes(b"weights")

    monkeypatch.setattr(model_registry, "BACKEND_ROOT", tmp_path)
    monkeypatch.setattr(model_registry, "DEFAULT_BACKEND_MODELS_DIR", artifacts_dir)

    settings = Settings(
        _env_file=None,
        database_url="postgresql+psycopg://u:p@localhost:5432/db",
        model_path="",
    )
    assert model_registry.resolve_models_directory(settings) == artifacts_dir

    rel_settings = Settings(
        _env_file=None,
        database_url="",
        model_path="model_artifacts",
    )
    assert model_registry.resolve_models_directory(rel_settings) == artifacts_dir

