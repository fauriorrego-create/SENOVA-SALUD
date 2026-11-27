from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class XrayTypeDTO:
    id: int
    name: str
    description: str
    status: str
    code: str = ""
    supported_population_groups: list[str] | None = None
    automated_analysis_available: bool = True
    population_scope_note: str | None = None


@dataclass(frozen=True, slots=True)
class XrayFindingDTO:
    id: str
    label: str
    description: str | None
    score: float
    is_calibrated_probability: bool


@dataclass(frozen=True, slots=True)
class XrayAnalysisDTO:
    xray_type: str
    findings: list[XrayFindingDTO]
    summary: str
    model_name: str
    model_version: str
    limitations: list[str]
    disclaimer: str
    analyzed_at: datetime
    population_group: str | None = None
    population_group_label: str | None = None
