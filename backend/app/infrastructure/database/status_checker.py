from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from app.domain.entities.health import ComponentHealth, ServiceStatus
from app.domain.interfaces.health_checker import DatabaseHealthChecker
from app.infrastructure.config.settings import Settings
from app.infrastructure.database.session import create_db_engine, normalize_database_url


class PostgresHealthChecker(DatabaseHealthChecker):
    """Checks real PostgreSQL/Supabase connectivity reusing the shared pooled engine."""

    def __init__(
        self,
        database_url: str,
        connect_timeout: int = 5,
        ssl_mode: str = "require",
        settings: Settings | None = None,
    ) -> None:
        self._database_url = database_url.strip()
        self._connect_timeout = connect_timeout
        self._ssl_mode = ssl_mode
        self._settings = settings

    def check(self) -> ComponentHealth:
        if not self._database_url:
            return ComponentHealth(
                status=ServiceStatus.NOT_CONFIGURED,
                detail="Conexión a PostgreSQL/Supabase aún no configurada.",
            )

        ephemeral_engine = None
        try:
            if self._settings is not None and self._settings.database_url.strip() == self._database_url:
                engine = create_db_engine(self._settings)
            else:
                normalized = normalize_database_url(
                    self._database_url,
                    default_ssl_mode=self._ssl_mode,
                )
                ephemeral_engine = create_engine(
                    normalized,
                    pool_pre_ping=True,
                    pool_size=1,
                    max_overflow=0,
                    connect_args={"connect_timeout": self._connect_timeout},
                )
                engine = ephemeral_engine

            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return ComponentHealth(
                status=ServiceStatus.OPERATIONAL,
                detail="Conexión segura a PostgreSQL verificada correctamente.",
            )
        except (SQLAlchemyError, ValueError):
            return ComponentHealth(
                status=ServiceStatus.UNAVAILABLE,
                detail="No fue posible establecer conexión con la base de datos PostgreSQL.",
            )
        finally:
            if ephemeral_engine is not None:
                ephemeral_engine.dispose()
