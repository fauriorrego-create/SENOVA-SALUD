from abc import ABC, abstractmethod

from app.domain.entities.health import ComponentHealth, ModelAvailability


class DatabaseHealthChecker(ABC):
    """Domain contract for checking PostgreSQL/Supabase connectivity."""

    @abstractmethod
    def check(self) -> ComponentHealth:
        """Return the real availability state of the database."""


class ModelAvailabilityChecker(ABC):
    """Domain contract for verifying availability of approved AI models."""

    @abstractmethod
    def check(self) -> ModelAvailability:
        """Return the real availability state of X-ray and lab analysis models."""
