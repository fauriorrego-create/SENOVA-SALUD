from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class CamelSchema(BaseModel):
    """Base schema serializing snake_case Python attributes to camelCase REST JSON."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class XrayTypeResponse(CamelSchema):
    id: int = Field(..., description="Identificador del tipo de radiografía.")
    name: str = Field(..., description="Nombre oficial del estudio radiográfico.")
    description: str = Field(..., description="Descripción técnica del estudio.")
    status: str = Field(..., description="Estado del elemento en el catálogo.")
    code: str = Field(default="", description="Código técnico del tipo de radiografía.")
    supported_population_groups: list[str] = Field(
        default_factory=lambda: ["adult", "older_adult"],
        description="Grupos poblacionales admitidos por el tipo de estudio.",
    )
    automated_analysis_available: bool = Field(
        default=True,
        description="Indica si existe modelo Deep Learning validado para análisis automatizado.",
    )
    population_scope_note: str | None = Field(
        default=None,
        description="Explicación transparente sobre el alcance poblacional del estudio y modelo.",
    )


class XrayFindingResponse(CamelSchema):
    id: str = Field(..., description="Identificador del hallazgo evaluado.")
    label: str = Field(..., description="Nombre del hallazgo orientativo.")
    description: str | None = Field(default=None, description="Detalle orientativo.")
    score: float = Field(..., ge=0.0, le=1.0, description="Puntuación numérica emitida por el modelo.")
    is_calibrated_probability: bool = Field(
        default=False,
        description="Indica si la puntuación fue calibrada y validada como probabilidad clínica.",
    )


class XrayValidationResponse(CamelSchema):
    valid: bool = Field(..., description="Indica si la imagen cumple validación de radiografía frontal de tórax.")
    width: int | None = Field(default=None, description="Ancho de la imagen validada en píxeles.")
    height: int | None = Field(default=None, description="Alto de la imagen validada en píxeles.")
    format: str | None = Field(default=None, description="Formato detectado (JPEG o PNG).")
    code: str | None = Field(default=None, description="Código de resultado o rechazo de validación.")
    message: str = Field(..., description="Mensaje descriptivo de la validación.")


class XrayAnalysisResponse(CamelSchema):
    xray_type: str = Field(..., description="Tipo de radiografía analizada.")
    findings: list[XrayFindingResponse] = Field(..., description="Hallazgos orientativos evaluados.")
    summary: str = Field(..., description="Resumen comprensible del análisis.")
    model_name: str = Field(..., description="Nombre del modelo de Deep Learning utilizado.")
    model_version: str = Field(..., description="Versión aprobada del modelo.")
    limitations: list[str] = Field(..., description="Limitaciones conocidas del análisis.")
    disclaimer: str = Field(..., description="Aviso obligatorio de responsabilidad médica.")
    analyzed_at: datetime = Field(..., description="Marca temporal UTC del procesamiento.")
    population_group: str | None = Field(default=None, description="Grupo poblacional clasificado.")
    population_group_label: str | None = Field(
        default=None, description="Etiqueta descriptiva del grupo poblacional."
    )
