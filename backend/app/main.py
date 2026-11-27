from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.infrastructure.config.settings import Settings, get_settings
from app.presentation.api.v1.router import api_v1_router
from app.presentation.middleware.error_handlers import register_exception_handlers
from app.presentation.middleware.rate_limit import InMemoryRateLimitMiddleware


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the Sanova FastAPI application instance."""

    runtime_settings = settings or get_settings()

    app = FastAPI(
        title=runtime_settings.app_name,
        version=runtime_settings.app_version,
        description=(
            "API REST de Sanova (prototipo académico de apoyo al análisis de "
            "radiografías y resultados de laboratorio). Los resultados son "
            "orientativos y no sustituyen el diagnóstico médico profesional."
        ),
        docs_url="/docs" if runtime_settings.is_docs_enabled else None,
        redoc_url="/redoc" if runtime_settings.is_docs_enabled else None,
        openapi_url="/openapi.json" if runtime_settings.is_docs_enabled else None,
    )

    app.add_middleware(
        InMemoryRateLimitMiddleware,
        max_requests=120,
        window_seconds=60,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=runtime_settings.cors_origins_list,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "Accept"],
    )

    register_exception_handlers(app)
    app.include_router(api_v1_router, prefix="/api/v1")

    return app


app = create_app()
