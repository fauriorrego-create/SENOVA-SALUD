from fastapi import Depends

from app.application.use_cases.check_health import CheckHealthUseCase
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.database.status_checker import PostgresHealthChecker
from app.infrastructure.ml.model_status_checker import LocalModelAvailabilityChecker


def get_check_health_use_case(
    settings: Settings = Depends(get_settings),
) -> CheckHealthUseCase:
    """Wire Clean Architecture use case with infrastructure adapters."""

    database_checker = PostgresHealthChecker(
        database_url=settings.database_url,
        connect_timeout=settings.db_connect_timeout,
        ssl_mode=settings.db_ssl_mode,
        settings=settings,
    )
    model_checker = LocalModelAvailabilityChecker(
        model_path=settings.model_path,
        settings=settings,
    )
    return CheckHealthUseCase(
        service_name=settings.app_name,
        service_version=settings.app_version,
        database_checker=database_checker,
        model_checker=model_checker,
    )
