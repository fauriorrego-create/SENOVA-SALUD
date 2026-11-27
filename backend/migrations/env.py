from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.infrastructure.config.settings import Settings
from app.infrastructure.database import models  # noqa: F401
from app.infrastructure.database.base import Base
from app.infrastructure.database.session import normalize_database_url

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _get_runtime_database_url() -> str:
    settings = Settings()
    url = normalize_database_url(
        settings.database_url,
        default_ssl_mode=settings.db_ssl_mode,
    )
    if not url:
        raise RuntimeError(
            "DATABASE_URL no está configurada en el entorno. "
            "Configure backend/.env antes de ejecutar migraciones de Alembic."
        )
    return url


def run_migrations_offline() -> None:
    """Ejecuta migraciones en modo offline utilizando DATABASE_URL o dialecto PostgreSQL."""

    settings = Settings()
    url = normalize_database_url(
        settings.database_url,
        default_ssl_mode=settings.db_ssl_mode,
    ) or "postgresql+psycopg://localhost/sanova_offline"

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Ejecuta migraciones online sobre PostgreSQL/Supabase mediante Psycopg 3."""

    configuration = config.get_section(config.config_ini_section, {})
    configuration["sqlalchemy.url"] = _get_runtime_database_url()

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
