from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class CamelSchema(BaseModel):
    """Base schema serializing snake_case Python attributes to camelCase REST JSON."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class LabTestSummaryResponse(CamelSchema):
    id: int = Field(..., description="Identificador de la prueba de laboratorio.")
    name: str = Field(..., description="Nombre de la prueba clínica.")
    description: str = Field(..., description="Descripción general de la prueba.")
    status: str = Field(..., description="Estado en el catálogo.")


class LabReferenceRangeResponse(CamelSchema):
    id: int
    min_value: float | None
    max_value: float
    context: str
    source: str
    version: str
    methodology_note: str | None = None


class LabParameterResponse(CamelSchema):
    id: int
    name: str
    unit: str
    allowed_units: list[str]
    required: bool
    allow_negative: bool
    reference_ranges: list[LabReferenceRangeResponse]


class LabTestDetailResponse(CamelSchema):
    id: int
    name: str
    description: str
    status: str
    contexts: list[str]
    parameters: list[LabParameterResponse]
    supports_age_context: bool = True
    age_min: int = 0
    age_max: int = 110
    age_ml_min: int = 18
    age_ml_max_uncensored: int = 80


class LabParameterValueRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    parameter_id: int = Field(..., gt=0, description="Identificador del parámetro de laboratorio.")
    value: float = Field(..., description="Valor numérico reportado por el laboratorio.")
    unit: str = Field(..., min_length=1, max_length=32, description="Unidad de medida del parámetro.")


class LabAnalysisRequest(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "lab_test_id": 2,
                "context": "Adulto masculino (ayuno ≥ 8 h)",
                "age_years": 45,
                "parameters": [
                    {"parameter_id": 6, "value": 92.0, "unit": "mg/dL"}
                ],
            }
        },
    )

    lab_test_id: int = Field(..., gt=0, description="Identificador de la prueba de laboratorio.")
    context: str | None = Field(
        default=None,
        max_length=120,
        description="Contexto de referencia aplicable cuando la prueba lo requiera.",
    )
    age_years: int | None = Field(
        default=None,
        alias="ageYears",
        description="Edad temporal en años enteros (compatibilidad previa; nunca se almacena ni registra).",
    )
    age_value: int | None = Field(
        default=None,
        alias="ageValue",
        description="Valor entero de edad temporal (en días, meses o años según ageUnit; nunca se almacena).",
    )
    age_unit: str | None = Field(
        default=None,
        alias="ageUnit",
        description="Unidad de edad temporal: 'days' (días), 'months' (meses) o 'years' (años).",
    )
    include_experimental_ml_demo: bool = Field(
        default=False,
        alias="includeExperimentalMlDemo",
        description=(
            "Activa explícitamente la demostración académica controlada del modelo ML experimental "
            "NHANES (desactivada por defecto para mantener reglas deterministas como motor principal)."
        ),
    )
    parameters: list[LabParameterValueRequest] = Field(
        ...,
        min_length=1,
        description="Lista de parámetros clínicos y unidades a evaluar.",
    )


class LabMLAssessmentResponse(CamelSchema):
    status: str
    model_name: str
    model_version: str
    probability: float | None
    calibrated: bool
    threshold: float | None
    pattern_label: str
    summary: str
    limitations: list[str]
    disclaimer: str


class LabAnalyzedParameterResponse(CamelSchema):
    parameter_id: int
    parameter_name: str
    entered_value: float
    unit: str
    reference_min: float | None
    reference_max: float | None
    reference_context: str | None
    reference_source: str | None
    classification: str
    observation: str


class LabAnalysisResponse(CamelSchema):
    test_name: str
    context: str | None
    summary: str
    parameters: list[LabAnalyzedParameterResponse]
    observations: list[str]
    limitations: list[str]
    method_version: str
    disclaimer: str
    analyzed_at: datetime
    ml_assessment: LabMLAssessmentResponse | None = None
    population_group: str | None = None
    population_group_label: str | None = None


class ExtractedLabParameterResponse(CamelSchema):
    parameter_id: int
    parameter_name: str
    value: float
    unit: str
    raw_value: str
    raw_unit: str | None = None
    converted_unit: bool = False
    conversion_note: str | None = None


class LabDocumentExtractionResponse(CamelSchema):
    detected_test_id: int | None
    detected_test_name: str | None
    detected_context: str | None
    detected_age_value: int | None
    detected_age_unit: str | None
    detected_sex: str | None
    detected_fasting: bool
    extracted_parameters: list[ExtractedLabParameterResponse]
    missing_required_parameters: list[str]
    warnings: list[str]
    source_type: str
