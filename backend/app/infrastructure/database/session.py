from collections.abc import Generator
from contextlib import contextmanager
from functools import lru_cache
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.domain.exceptions.domain_exceptions import ServiceUnavailableError
from app.infrastructure.config.settings import Settings

LOCAL_DB_HOSTS = {"localhost", "127.0.0.1", "::1"}


def normalize_database_url(raw_url: str, default_ssl_mode: str = "require") -> str:
    """Normalize PostgreSQL URLs to SQLAlchemy Psycopg 3 driver and enforce TLS for remote hosts."""

    cleaned = raw_url.strip().strip('"').strip("'")
    if not cleaned:
        return ""

    if cleaned.startswith("postgres://"):
        cleaned = "postgresql+psycopg://" + cleaned[len("postgres://") :]
    elif cleaned.startswith("postgresql://"):
        cleaned = "postgresql+psycopg://" + cleaned[len("postgresql://") :]

    parsed = urlsplit(cleaned)
    hostname = (parsed.hostname or "").lower()
    query_params = dict(parse_qsl(parsed.query, keep_blank_values=True))

    if (
        hostname
        and hostname not in LOCAL_DB_HOSTS
        and default_ssl_mode
        and "sslmode" not in query_params
    ):
        query_params["sslmode"] = default_ssl_mode

    normalized_query = urlencode(query_params)
    return urlunsplit(
        (parsed.scheme, parsed.netloc, parsed.path, normalized_query, parsed.fragment)
    )


@lru_cache(maxsize=4)
def _get_cached_engine(
    normalized_url: str,
    pool_size: int,
    max_overflow: int,
    connect_timeout: int,
) -> Engine:
    parsed = urlsplit(normalized_url)
    hostname = (parsed.hostname or "").lower()
    connect_args: dict[str, object] = {"connect_timeout": connect_timeout}

    # Disable Psycopg 3 auto-prepared statements on Supabase/PgBouncer transaction poolers (port 6543)
    if parsed.port == 6543 or "pooler.supabase.com" in hostname:
        connect_args["prepare_threshold"] = None

    return create_engine(
        normalized_url,
        pool_pre_ping=True,
        pool_recycle=300,
        pool_size=pool_size,
        max_overflow=max_overflow,
        connect_args=connect_args,
    )


def create_db_engine(settings: Settings) -> Engine:
    """Build or retrieve a pooled SQLAlchemy engine for PostgreSQL/Supabase via Psycopg 3."""

    normalized_url = normalize_database_url(
        settings.database_url,
        default_ssl_mode=settings.db_ssl_mode,
    )
    if not normalized_url:
        raise ServiceUnavailableError(
            "La conexión a la base de datos no se encuentra configurada."
        )

    return _get_cached_engine(
        normalized_url=normalized_url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        connect_timeout=settings.db_connect_timeout,
    )


def create_session_factory(settings: Settings) -> sessionmaker[Session]:
    """Create a SQLAlchemy session factory bound to the pooled PostgreSQL engine."""

    engine = create_db_engine(settings)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


@contextmanager
def session_scope(
    settings: Settings,
    session_factory: sessionmaker[Session] | None = None,
) -> Generator[Session, None, None]:
    """Open a managed SQLAlchemy session backed by the shared connection pool."""

    factory = session_factory if session_factory is not None else create_session_factory(settings)
    session = factory()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_db_session(settings: Settings) -> Generator[Session, None, None]:
    """Yield a controlled database session, closing cleanly after use."""

    with session_scope(settings) as session:
        yield session
