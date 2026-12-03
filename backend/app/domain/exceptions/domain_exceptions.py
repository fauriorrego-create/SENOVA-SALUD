class SanovaDomainError(Exception):
    """Base exception for controlled domain-level errors."""

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = 400,
        details: dict[str, object] | list[object] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details


class InvalidInputError(SanovaDomainError):
    """Raised when clinical or technical input violates domain rules."""

    def __init__(
        self,
        message: str,
        details: dict[str, object] | list[object] | None = None,
    ) -> None:
        super().__init__(
            code="INVALID_INPUT",
            message=message,
            status_code=422,
            details=details,
        )


class InvalidRadiographError(SanovaDomainError):
    """Raised when an uploaded image does not correspond to a valid frontal chest radiograph."""

    def __init__(
        self,
        message: str,
        details: dict[str, object] | list[object] | None = None,
    ) -> None:
        super().__init__(
            code="NOT_A_CHEST_XRAY",
            message=message,
            status_code=422,
            details=details,
        )


class UnsupportedMediaError(SanovaDomainError):
    """Raised when an uploaded image format or content signature is not supported."""

    def __init__(
        self,
        message: str,
        details: dict[str, object] | list[object] | None = None,
    ) -> None:
        super().__init__(
            code="UNSUPPORTED_MEDIA_TYPE",
            message=message,
            status_code=415,
            details=details,
        )


class PayloadTooLargeError(SanovaDomainError):
    """Raised when an uploaded file exceeds the approved maximum size."""

    def __init__(
        self,
        message: str,
        details: dict[str, object] | list[object] | None = None,
    ) -> None:
        super().__init__(
            code="PAYLOAD_TOO_LARGE",
            message=message,
            status_code=413,
            details=details,
        )


class ResourceNotFoundError(SanovaDomainError):
    """Raised when a requested catalog entity does not exist."""

    def __init__(
        self,
        message: str,
        details: dict[str, object] | list[object] | None = None,
    ) -> None:
        super().__init__(
            code="RESOURCE_NOT_FOUND",
            message=message,
            status_code=404,
            details=details,
        )


class ServiceUnavailableError(SanovaDomainError):
    """Raised when a required model, reference catalog, or database is unavailable."""

    def __init__(
        self,
        message: str,
        details: dict[str, object] | list[object] | None = None,
    ) -> None:
        super().__init__(
            code="SERVICE_UNAVAILABLE",
            message=message,
            status_code=503,
            details=details,
        )


class RateLimitExceededError(SanovaDomainError):
    """Raised when client request volume exceeds allowed limits."""

    def __init__(
        self,
        message: str = "Se recibieron demasiadas solicitudes. Espere unos segundos e intente nuevamente.",
    ) -> None:
        super().__init__(
            code="RATE_LIMIT_EXCEEDED",
            message=message,
            status_code=429,
            details=None,
        )
