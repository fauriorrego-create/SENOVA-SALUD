from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class LabValueClassification(StrEnum):
    """Orientative classification relative to an applicable reference interval."""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    INDETERMINATE = "indeterminate"


@dataclass(frozen=True, slots=True)
class ReferenceRange:
    """Verified, contextualized clinical reference interval (min_value may be None for upper-only cutoffs)."""

    id: int
    parameter_id: int
    min_value: float | None
    max_value: float
    context: str
    source: str
    version: str
    methodology_note: str | None = None


@dataclass(frozen=True, slots=True)
class LabParameter:
    """Clinical laboratory parameter belonging to an authorized test."""

    id: int
    lab_test_id: int
    name: str
    unit: str
    allowed_units: tuple[str, ...]
    required: bool
    allow_negative: bool
    status: str
    reference_ranges: tuple[ReferenceRange, ...]


@dataclass(frozen=True, slots=True)
class LabTest:
    """Authorized laboratory test with its parameters and reference contexts."""

    id: int
    name: str
    description: str
    status: str
    contexts: tuple[str, ...]
    parameters: tuple[LabParameter, ...]
    code: str = ""
    supports_age_context: bool = False


@dataclass(frozen=True, slots=True)
class LabMLAssessment:
    """Complementary Machine Learning pattern assessment, strictly separated from deterministic rules."""

    status: str
    model_name: str
    model_version: str
    probability: float | None
    calibrated: bool
    threshold: float | None
    pattern_label: str
    summary: str
    limitations: tuple[str, ...]
    disclaimer: str


@dataclass(frozen=True, slots=True)
class LabParameterInput:
    """Single laboratory value submitted for temporary evaluation."""

    parameter_id: int
    value: float
    unit: str


@dataclass(frozen=True, slots=True)
class LabParameterAnalysisResult:
    """Orientative comparison result for a single laboratory parameter."""

    parameter_id: int
    parameter_name: str
    entered_value: float
    unit: str
    reference_min: float | None
    reference_max: float | None
    reference_context: str | None
    reference_source: str | None
    classification: LabValueClassification
    observation: str


@dataclass(frozen=True, slots=True)
class LabAnalysisResult:
    """Aggregate orientative laboratory analysis response."""

    test_name: str
    context: str | None
    summary: str
    parameters: tuple[LabParameterAnalysisResult, ...]
    observations: tuple[str, ...]
    limitations: tuple[str, ...]
    method_version: str
    disclaimer: str
    analyzed_at: datetime
    ml_assessment: LabMLAssessment | None = None
    population_group: str | None = None
    population_group_label: str | None = None


@dataclass(frozen=True, slots=True)
class ExtractedLabParameter:
    """Single laboratory value automatically extracted from an uploaded clinical report."""

    parameter_id: int
    parameter_name: str
    value: float
    unit: str
    raw_value: str
    raw_unit: str | None = None
    converted_unit: bool = False
    conversion_note: str | None = None


@dataclass(frozen=True, slots=True)
class LabDocumentExtractionResult:
    """Structured non-identifiable extraction from an uploaded lab PDF, image OCR, or text report."""

    detected_test_id: int | None
    detected_test_name: str | None
    detected_context: str | None
    detected_age_value: int | None
    detected_age_unit: str | None
    detected_sex: str | None
    detected_fasting: bool
    extracted_parameters: tuple[ExtractedLabParameter, ...]
    missing_required_parameters: tuple[str, ...]
    warnings: tuple[str, ...]
    source_type: str
