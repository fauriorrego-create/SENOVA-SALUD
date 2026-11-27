from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class XrayType:
    """Authorized radiographic study type from the technical catalog."""

    id: int
    name: str
    description: str
    status: str
    code: str = ""
    supported_population_groups: tuple[str, ...] = ("adult", "older_adult")
    automated_analysis_available: bool = True
    population_scope_note: str | None = None


@dataclass(frozen=True, slots=True)
class XrayImagePayload:
    """Temporary in-memory representation of an uploaded radiograph."""

    filename: str
    content_type: str
    size_bytes: int
    raw_bytes: bytes


@dataclass(frozen=True, slots=True)
class ValidatedXrayImage:
    """Validated and metadata-stripped radiograph ready for model inference."""

    width: int
    height: int
    format_name: str
    size_bytes: int
    sanitized_bytes: bytes


@dataclass(frozen=True, slots=True)
class XrayFindingResult:
    """Single orientative finding returned by an approved X-ray model."""

    id: str
    label: str
    description: str | None
    score: float
    is_calibrated_probability: bool = False


@dataclass(frozen=True, slots=True)
class XrayAnalysisResult:
    """Complete orientative result of a radiographic inference execution."""

    xray_type: str
    findings: tuple[XrayFindingResult, ...]
    summary: str
    model_name: str
    model_version: str
    limitations: tuple[str, ...]
    disclaimer: str
    analyzed_at: datetime
    population_group: str | None = None
    population_group_label: str | None = None
