from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class LabTestSummaryDTO:
    id: int
    name: str
    description: str
    status: str


@dataclass(frozen=True, slots=True)
class LabReferenceRangeDTO:
    id: int
    min_value: float | None
    max_value: float
    context: str
    source: str
    version: str
    methodology_note: str | None = None


@dataclass(frozen=True, slots=True)
class LabParameterDTO:
    id: int
    name: str
    unit: str
    allowed_units: list[str]
    required: bool
    allow_negative: bool
    reference_ranges: list[LabReferenceRangeDTO]


@dataclass(frozen=True, slots=True)
class LabTestDetailDTO:
    id: int
    name: str
    description: str
    status: str
    contexts: list[str]
    parameters: list[LabParameterDTO]
    supports_age_context: bool = True
    age_min: int = 0
    age_max: int = 110
    age_ml_min: int = 18
    age_ml_max_uncensored: int = 80


@dataclass(frozen=True, slots=True)
class LabMLAssessmentDTO:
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


@dataclass(frozen=True, slots=True)
class LabAnalyzedParameterDTO:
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


@dataclass(frozen=True, slots=True)
class LabAnalysisDTO:
    test_name: str
    context: str | None
    summary: str
    parameters: list[LabAnalyzedParameterDTO]
    observations: list[str]
    limitations: list[str]
    method_version: str
    disclaimer: str
    analyzed_at: datetime
    ml_assessment: LabMLAssessmentDTO | None = None
    population_group: str | None = None
    population_group_label: str | None = None


@dataclass(frozen=True, slots=True)
class ExtractedLabParameterDTO:
    parameter_id: int
    parameter_name: str
    value: float
    unit: str
    raw_value: str
    raw_unit: str | None = None
    converted_unit: bool = False
    conversion_note: str | None = None


@dataclass(frozen=True, slots=True)
class LabDocumentExtractionDTO:
    detected_test_id: int | None
    detected_test_name: str | None
    detected_context: str | None
    detected_age_value: int | None
    detected_age_unit: str | None
    detected_sex: str | None
    detected_fasting: bool
    extracted_parameters: list[ExtractedLabParameterDTO]
    missing_required_parameters: list[str]
    warnings: list[str]
    source_type: str
