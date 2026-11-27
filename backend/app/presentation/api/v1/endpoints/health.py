from fastapi import APIRouter, Depends

from app.application.use_cases.check_health import CheckHealthUseCase
from app.presentation.dependencies.health_dependencies import (
    get_check_health_use_case,
)
from app.presentation.schemas.health_schema import (
    ComponentStatusResponse,
    HealthCheckResponse,
    ModelsStatusResponse,
)

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthCheckResponse,
    summary="Verificar disponibilidad del sistema",
    description=(
        "Consulta el estado real del servicio REST, la conexión a PostgreSQL "
        "(Supabase) y la disponibilidad de los modelos de análisis autorizados "
        "(radiografías y laboratorio), sin simular conexiones ni modelos ausentes."
    ),
)
def check_health(
    use_case: CheckHealthUseCase = Depends(get_check_health_use_case),
) -> HealthCheckResponse:
    result = use_case.execute()
    return HealthCheckResponse(
        service=result.service,
        version=result.version,
        status=result.status,
        api=ComponentStatusResponse(
            status=result.api.status,
            detail=result.api.detail,
        ),
        database=ComponentStatusResponse(
            status=result.database.status,
            detail=result.database.detail,
        ),
        lab_rules=ComponentStatusResponse(
            status=result.lab_rules.status,
            detail=result.lab_rules.detail,
        ),
        models=ModelsStatusResponse(
            xray=ComponentStatusResponse(
                status=result.models.xray.status,
                detail=result.models.xray.detail,
            ),
            lab=ComponentStatusResponse(
                status=result.models.lab.status,
                detail=result.models.lab.detail,
            ),
        ),
        timestamp=result.timestamp,
    )
