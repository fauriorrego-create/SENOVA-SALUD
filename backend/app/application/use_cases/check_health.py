from datetime import datetime, timezone

from app.application.dtos.health_dto import (
    ComponentStatusDTO,
    HealthStatusDTO,
    ModelsHealthDTO,
)
from app.domain.entities.health import ComponentHealth, ServiceStatus, SystemHealth
from app.domain.interfaces.health_checker import (
    DatabaseHealthChecker,
    ModelAvailabilityChecker,
)


class CheckHealthUseCase:
    """Evaluates real availability of the API, database, and AI models."""

    def __init__(
        self,
        service_name: str,
        service_version: str,
        database_checker: DatabaseHealthChecker,
        model_checker: ModelAvailabilityChecker,
    ) -> None:
        self._service_name = service_name
        self._service_version = service_version
        self._database_checker = database_checker
        self._model_checker = model_checker

    def execute(self) -> HealthStatusDTO:
        api_health = ComponentHealth(
            status=ServiceStatus.OPERATIONAL,
            detail="Servicio REST de Sanova operativo.",
        )
        database_health = self._database_checker.check()
        models_health = self._model_checker.check()

        all_operational = (
            api_health.status == ServiceStatus.OPERATIONAL
            and database_health.status == ServiceStatus.OPERATIONAL
            and models_health.lab_rules.status == ServiceStatus.OPERATIONAL
            and models_health.xray.status == ServiceStatus.OPERATIONAL
            and models_health.lab.status == ServiceStatus.OPERATIONAL
        )
        aggregate_status = (
            ServiceStatus.OPERATIONAL if all_operational else ServiceStatus.DEGRADED
        )

        snapshot = SystemHealth(
            service=self._service_name,
            version=self._service_version,
            status=aggregate_status,
            api=api_health,
            database=database_health,
            lab_rules=models_health.lab_rules,
            models=models_health,
            timestamp=datetime.now(timezone.utc),
        )

        return HealthStatusDTO(
            service=snapshot.service,
            version=snapshot.version,
            status=snapshot.status.value,
            api=ComponentStatusDTO(
                status=snapshot.api.status.value,
                detail=snapshot.api.detail,
            ),
            database=ComponentStatusDTO(
                status=snapshot.database.status.value,
                detail=snapshot.database.detail,
            ),
            lab_rules=ComponentStatusDTO(
                status=snapshot.lab_rules.status.value,
                detail=snapshot.lab_rules.detail,
            ),
            models=ModelsHealthDTO(
                xray=ComponentStatusDTO(
                    status=snapshot.models.xray.status.value,
                    detail=snapshot.models.xray.detail,
                ),
                lab=ComponentStatusDTO(
                    status=snapshot.models.lab.status.value,
                    detail=snapshot.models.lab.detail,
                ),
            ),
            timestamp=snapshot.timestamp,
        )
