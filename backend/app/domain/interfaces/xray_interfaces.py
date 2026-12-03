from abc import ABC, abstractmethod

from app.domain.entities.xray import (
    ValidatedXrayImage,
    XrayAnalysisResult,
    XrayImagePayload,
    XrayType,
)


class XrayCatalogRepository(ABC):
    """Domain contract for reading authorized radiographic study catalogs."""

    @abstractmethod
    def list_active_types(self) -> list[XrayType]:
        """Return active X-ray types from persistence or raise ServiceUnavailableError."""

    @abstractmethod
    def get_type_by_id(self, xray_type_id: int) -> XrayType | None:
        """Return an active X-ray type by ID, or None if not found."""


class XrayImageProcessor(ABC):
    """Domain contract for validating, stripping metadata, and normalizing radiographs."""

    @abstractmethod
    def validate_and_sanitize(self, payload: XrayImagePayload) -> ValidatedXrayImage:
        """Validate format, size, magic bytes, integrity, dimensions, and strip EXIF metadata."""


class ChestXrayDomainValidator(ABC):
    """Domain contract for verifying that an image corresponds to a frontal chest radiograph."""

    @abstractmethod
    def validate_chest_radiograph(self, image: ValidatedXrayImage) -> None:
        """Raise InvalidRadiographError if the image is not a plausible frontal chest X-ray."""


class XrayModelInferenceService(ABC):
    """Domain contract for executing approved Deep Learning inference on radiographs."""

    @abstractmethod
    def is_available(self) -> bool:
        """Return True only when an approved, hash-verified model artifact is loaded."""

    @abstractmethod
    def predict(
        self,
        image: ValidatedXrayImage,
        xray_type: XrayType,
    ) -> XrayAnalysisResult:
        """Run model inference or raise ServiceUnavailableError if no approved model is loaded."""
