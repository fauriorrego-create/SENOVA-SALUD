from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class ServiceStatus(StrEnum):
    """Canonical availability states for Sanova system components."""

    OPERATIONAL = "operational"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"
    NOT_CONFIGURED = "not_configured"


@dataclass(frozen=True, slots=True)
class ComponentHealth:
    """Health status of a single technical component."""

    status: ServiceStatus
    detail: str


@dataclass(frozen=True, slots=True)
class ModelAvailability:
    """Availability status of each authorized AI analysis module and rules engine."""

    xray: ComponentHealth
    lab: ComponentHealth
    lab_rules: ComponentHealth = ComponentHealth(
        status=ServiceStatus.UNAVAILABLE,
        detail="Motor de reglas deterministas de laboratorio aún no disponible.",
    )


@dataclass(frozen=True, slots=True)
class SystemHealth:
    """Aggregate health snapshot for the Sanova backend service."""

    service: str
    version: str
    status: ServiceStatus
    api: ComponentHealth
    database: ComponentHealth
    lab_rules: ComponentHealth
    models: ModelAvailability
    timestamp: datetime
