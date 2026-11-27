import sys

from app.domain.entities.health import ServiceStatus
from app.infrastructure.config.settings import Settings
from app.infrastructure.database.status_checker import PostgresHealthChecker


def main() -> int:
    """Verify PostgreSQL/Supabase connectivity from environment without printing secrets."""

    settings = Settings()
    checker = PostgresHealthChecker(
        database_url=settings.database_url,
        connect_timeout=settings.db_connect_timeout,
        ssl_mode=settings.db_ssl_mode,
    )
    result = checker.check()
    print(f"Database status: {result.status.value} — {result.detail}")
    return 0 if result.status == ServiceStatus.OPERATIONAL else 1


if __name__ == "__main__":
    sys.exit(main())
