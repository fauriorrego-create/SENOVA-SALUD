from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.domain.exceptions.domain_exceptions import SanovaDomainError
from app.presentation.schemas.health_schema import ErrorResponse


def register_exception_handlers(app: FastAPI) -> None:
    """Register safe, uniform HTTP error handlers without exposing internals."""

    @app.exception_handler(SanovaDomainError)
    async def handle_domain_error(
        _request: Request, exc: SanovaDomainError
    ) -> JSONResponse:
        payload = ErrorResponse(
            code=exc.code,
            message=exc.message,
            details=exc.details,
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=payload.model_dump(),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        sanitized_errors = [
            {
                "field": ".".join(str(part) for part in err.get("loc", [])),
                "message": err.get("msg", "Valor inválido."),
            }
            for err in exc.errors()
        ]
        payload = ErrorResponse(
            code="VALIDATION_ERROR",
            message="Los datos enviados no cumplen las validaciones requeridas.",
            details=sanitized_errors,
        )
        return JSONResponse(status_code=422, content=payload.model_dump())

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(
        _request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        payload = ErrorResponse(
            code=f"HTTP_{exc.status_code}",
            message=str(exc.detail) if exc.detail else "Solicitud no procesable.",
            details=None,
        )
        return JSONResponse(status_code=exc.status_code, content=payload.model_dump())

    @app.exception_handler(Exception)
    async def handle_unexpected_error(
        _request: Request, _exc: Exception
    ) -> JSONResponse:
        payload = ErrorResponse(
            code="INTERNAL_SERVER_ERROR",
            message="Ocurrió un error interno controlado. Intente nuevamente más tarde.",
            details=None,
        )
        return JSONResponse(status_code=500, content=payload.model_dump())
