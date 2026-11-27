from app.application.use_cases.check_health import CheckHealthUseCase
from app.domain.entities.health import (
    ComponentHealth,
    ModelAvailability,
    ServiceStatus,
)
from app.domain.interfaces.health_checker import (
    DatabaseHealthChecker,
    ModelAvailabilityChecker,
)


class StubDatabaseChecker(DatabaseHealthChecker):
    def __init__(self, status: ServiceStatus, detail: str) -> None:
        self._health = ComponentHealth(status=status, detail=detail)

    def check(self) -> ComponentHealth:
        return self._health


class StubModelChecker(ModelAvailabilityChecker):
    def __init__(
        self,
        xray_status: ServiceStatus,
        lab_status: ServiceStatus,
        lab_rules_status: ServiceStatus = ServiceStatus.UNAVAILABLE,
    ) -> None:
        self._availability = ModelAvailability(
            xray=ComponentHealth(status=xray_status, detail="xray"),
            lab=ComponentHealth(status=lab_status, detail="lab"),
            lab_rules=ComponentHealth(status=lab_rules_status, detail="lab_rules"),
        )

    def check(self) -> ModelAvailability:
        return self._availability


def test_check_health_reports_degraded_when_database_and_models_are_not_ready() -> None:
    use_case = CheckHealthUseCase(
        service_name="Sanova API",
        service_version="0.1.0",
        database_checker=StubDatabaseChecker(
            ServiceStatus.NOT_CONFIGURED, "Pending config"
        ),
        model_checker=StubModelChecker(
            ServiceStatus.UNAVAILABLE,
            ServiceStatus.UNAVAILABLE,
            ServiceStatus.UNAVAILABLE,
        ),
    )

    result = use_case.execute()

    assert result.status == "degraded"
    assert result.api.status == "operational"
    assert result.database.status == "not_configured"
    assert result.lab_rules.status == "unavailable"
    assert result.models.xray.status == "unavailable"
    assert result.models.lab.status == "unavailable"


def test_check_health_reports_operational_only_when_all_components_are_operational() -> None:
    use_case = CheckHealthUseCase(
        service_name="Sanova API",
        service_version="0.1.0",
        database_checker=StubDatabaseChecker(ServiceStatus.OPERATIONAL, "Connected"),
        model_checker=StubModelChecker(
            ServiceStatus.OPERATIONAL,
            ServiceStatus.OPERATIONAL,
            ServiceStatus.OPERATIONAL,
        ),
    )

    result = use_case.execute()

    assert result.status == "operational"
    assert result.api.status == "operational"
    assert result.database.status == "operational"
    assert result.lab_rules.status == "operational"
    assert result.models.xray.status == "operational"
    assert result.models.lab.status == "operational"
