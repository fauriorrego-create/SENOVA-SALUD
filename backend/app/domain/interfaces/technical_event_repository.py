from abc import ABC, abstractmethod


class TechnicalEventRepository(ABC):
    """Domain contract for persisting strictly non-identifiable technical events (RF-036, RN-016)."""

    @abstractmethod
    def record_event(
        self,
        module_code: str,
        event_type: str,
        status: str,
    ) -> None:
        """Persist a technical event without storing any personal or medical user data."""
