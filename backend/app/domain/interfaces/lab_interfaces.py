from abc import ABC, abstractmethod

from app.domain.entities.lab import LabMLAssessment, LabParameterInput, LabTest


class LabCatalogRepository(ABC):
    """Domain contract for reading authorized laboratory tests, parameters, and reference ranges."""

    @abstractmethod
    def list_active_tests(self) -> list[LabTest]:
        """Return active laboratory test summaries or raise ServiceUnavailableError."""

    @abstractmethod
    def get_test_detail(self, lab_test_id: int) -> LabTest | None:
        """Return a laboratory test with parameters and reference ranges, or None if not found."""


class LabMLInferenceService(ABC):
    """Domain contract for optional, strictly controlled experimental ML laboratory assessment."""

    @abstractmethod
    def is_available(self) -> bool:
        """Return True only when a hash-verified, runtime-compatible artifact is ready."""

    @abstractmethod
    def evaluate_if_applicable(
        self,
        test: LabTest,
        context: str | None,
        inputs: list[LabParameterInput],
        age_years: int | None,
    ) -> LabMLAssessment | None:
        """Return experimental continuous ML output when in-domain, or None without disrupting rules."""


class LabDocumentTextExtractor(ABC):
    """Domain contract for extracting temporary raw text from uploaded PDF/TXT/CSV lab documents."""

    @abstractmethod
    def extract_text(
        self,
        filename: str,
        content_type: str,
        raw_bytes: bytes,
    ) -> tuple[str, str]:
        """Return `(extracted_text, source_type)` strictly in memory without persisting files."""
