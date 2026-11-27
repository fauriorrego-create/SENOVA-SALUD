from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ComponentStatusResponse(BaseModel):
    """Availability status of an individual Sanova subsystem."""

    status: str = Field(
        ...,
        description="Estado actual del componente: operational, degraded, unavailable o not_configured.",
    )
    detail: str = Field(
        ...,
        description="Descripción controlada y comprensible del estado del componente.",
    )


class ModelsStatusResponse(BaseModel):
    """Availability status of the trained and approved AI models (separate from deterministic rules)."""

    xray: ComponentStatusResponse
    lab: ComponentStatusResponse


class HealthCheckResponse(BaseModel):
    """Versioned health check response contract for GET /api/v1/health."""

    model_config = ConfigDict(populate_by_name=True)

    service: str = Field(..., description="Nombre del servicio backend.")
    version: str = Field(..., description="Versión actual de la API.")
    status: str = Field(
        ...,
        description="Estado agregado del sistema (operational solo si todos los componentes están activos).",
    )
    api: ComponentStatusResponse
    database: ComponentStatusResponse
    lab_rules: ComponentStatusResponse = Field(
        ...,
        alias="labRules",
        description="Estado independiente del motor de reglas deterministas de laboratorio.",
    )
    models: ModelsStatusResponse
    timestamp: datetime = Field(..., description="Marca de tiempo UTC de la consulta.")


class ErrorResponse(BaseModel):
    """Standard controlled error response without leaking internal details."""

    code: str = Field(..., description="Código técnico del error.")
    message: str = Field(..., description="Mensaje comprensible para el usuario.")
    details: dict[str, Any] | list[Any] | None = Field(
        default=None,
        description="Detalles controlados de validación cuando apliquen.",
    )
