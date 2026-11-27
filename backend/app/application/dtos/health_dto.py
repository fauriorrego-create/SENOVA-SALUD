from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class ComponentStatusDTO:
    """Data transfer object representing a component health entry."""

    status: str
    detail: str


@dataclass(frozen=True, slots=True)
class ModelsHealthDTO:
    """Data transfer object representing model availability by module."""

    xray: ComponentStatusDTO
    lab: ComponentStatusDTO


@dataclass(frozen=True, slots=True)
class HealthStatusDTO:
    """Data transfer object returned by the health check use case."""

    service: str
    version: str
    status: str
    api: ComponentStatusDTO
    database: ComponentStatusDTO
    lab_rules: ComponentStatusDTO
    models: ModelsHealthDTO
    timestamp: datetime
