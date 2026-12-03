from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.application.use_cases.xray_use_cases import (
    AnalyzeXrayUseCase,
    ListXrayTypesUseCase,
    ValidateXrayImageUseCase,
)
from app.domain.entities.xray import XrayImagePayload
from app.domain.exceptions.domain_exceptions import SanovaDomainError
from app.presentation.dependencies.xray_dependencies import (
    get_analyze_xray_use_case,
    get_list_xray_types_use_case,
    get_validate_xray_image_use_case,
)
from app.presentation.schemas.health_schema import ErrorResponse
from app.presentation.schemas.xray_schema import (
    XrayAnalysisResponse,
    XrayFindingResponse,
    XrayTypeResponse,
    XrayValidationResponse,
)

router = APIRouter(prefix="/xray", tags=["X-ray Analysis"])


@router.get(
    "/types",
    response_model=list[XrayTypeResponse],
    responses={
        503: {"model": ErrorResponse, "description": "Catálogo o base de datos no disponible."},
    },
    summary="Consultar tipos de radiografías admitidos",
    description=(
        "Devuelve el catálogo vigente de tipos de radiografías soportados por Sanova "
        "desde PostgreSQL, diferenciando estudios adultos, pediátricos y neonatales."
    ),
)
def list_xray_types(
    use_case: ListXrayTypesUseCase = Depends(get_list_xray_types_use_case),
) -> list[XrayTypeResponse]:
    items = use_case.execute()
    return [
        XrayTypeResponse(
            id=item.id,
            name=item.name,
            description=item.description,
            status=item.status,
            code=item.code,
            supported_population_groups=item.supported_population_groups or ["adult", "older_adult"],
            automated_analysis_available=item.automated_analysis_available,
            population_scope_note=item.population_scope_note,
        )
        for item in items
    ]


@router.post(
    "/validate",
    response_model=XrayValidationResponse,
    responses={
        413: {"model": ErrorResponse, "description": "Archivo supera el tamaño máximo (10 MB)."},
        415: {"model": ErrorResponse, "description": "Formato o contenido binario no admitido."},
        422: {
            "model": ErrorResponse,
            "description": "La imagen no corresponde a una radiografía frontal de tórax válida.",
        },
    },
    summary="Validar si una imagen corresponde a una radiografía frontal de tórax",
    description=(
        "Verifica formato, integridad, ausencia de color fotográfico y estructura radiográfica "
        "torácica sin ejecutar todavía el modelo Deep Learning ni almacenar el archivo."
    ),
)
async def validate_xray_image(
    file: UploadFile = File(..., description="Archivo de imagen radiográfica en formato JPG o PNG."),
    use_case: ValidateXrayImageUseCase = Depends(get_validate_xray_image_use_case),
) -> XrayValidationResponse:
    raw_bytes = await file.read()
    payload = XrayImagePayload(
        filename=file.filename or "",
        content_type=file.content_type or "",
        size_bytes=len(raw_bytes),
        raw_bytes=raw_bytes,
    )
    try:
        outcome = await run_in_threadpool(use_case.execute, payload=payload)
    except SanovaDomainError as exc:
        return XrayValidationResponse(
            valid=False,
            width=None,
            height=None,
            format=None,
            code=exc.code,
            message=exc.message,
        )
    return XrayValidationResponse(
        valid=bool(outcome["valid"]),
        width=int(outcome["width"]),
        height=int(outcome["height"]),
        format=str(outcome["format"]),
        code="VALID_CHEST_XRAY",
        message=str(outcome["message"]),
    )


@router.post(
    "/analyze",
    response_model=XrayAnalysisResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Tipo de radiografía no encontrado."},
        413: {"model": ErrorResponse, "description": "Archivo supera el tamaño máximo (10 MB)."},
        415: {"model": ErrorResponse, "description": "Formato o contenido binario no admitido."},
        422: {"model": ErrorResponse, "description": "Imagen corrupta, dimensiones o edad inválida."},
        429: {"model": ErrorResponse, "description": "Demasiadas solicitudes."},
        503: {
            "model": ErrorResponse,
            "description": "Modelo no disponible o población fuera de respaldo del modelo.",
        },
    },
    summary="Validar y analizar una radiografía",
    description=(
        "Valida formato (JPG/PNG), tamaño (≤ 10 MB), firma binaria, integridad, dimensiones y "
        "grupo poblacional, elimina metadatos EXIF y temporales, y ejecuta la inferencia con "
        "TorchXRayVision DenseNet-121 exclusivamente en poblaciones con respaldo (adultos y adultos mayores)."
    ),
)
async def analyze_xray(
    file: UploadFile = File(..., description="Archivo de imagen radiográfica en formato JPG o PNG."),
    xray_type_id: int = Form(..., gt=0, description="Identificador del tipo de radiografía."),
    age_value: int | None = Form(
        default=None,
        description="Edad temporal entera opcional (nunca se almacena ni registra).",
    ),
    age_unit: str | None = Form(
        default=None,
        description="Unidad de edad temporal: 'days', 'months' o 'years'.",
    ),
    use_case: AnalyzeXrayUseCase = Depends(get_analyze_xray_use_case),
) -> XrayAnalysisResponse:
    raw_bytes = await file.read()
    payload = XrayImagePayload(
        filename=file.filename or "",
        content_type=file.content_type or "",
        size_bytes=len(raw_bytes),
        raw_bytes=raw_bytes,
    )
    result = await run_in_threadpool(
        use_case.execute,
        payload=payload,
        xray_type_id=xray_type_id,
        age_value=age_value,
        age_unit=age_unit,
    )
    return XrayAnalysisResponse(
        xray_type=result.xray_type,
        findings=[
            XrayFindingResponse(
                id=f.id,
                label=f.label,
                description=f.description,
                score=f.score,
                is_calibrated_probability=f.is_calibrated_probability,
            )
            for f in result.findings
        ],
        summary=result.summary,
        model_name=result.model_name,
        model_version=result.model_version,
        limitations=result.limitations,
        disclaimer=result.disclaimer,
        analyzed_at=result.analyzed_at,
        population_group=result.population_group,
        population_group_label=result.population_group_label,
    )
