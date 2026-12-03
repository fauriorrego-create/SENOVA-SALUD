from fastapi import APIRouter, Depends, File, Form, Path, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.application.use_cases.lab_use_cases import (
    AnalyzeLabResultsUseCase,
    ExtractLabDocumentUseCase,
    GetLabTestDetailUseCase,
    ListLabTestsUseCase,
)
from app.domain.entities.lab import LabParameterInput
from app.presentation.dependencies.lab_dependencies import (
    get_analyze_lab_results_use_case,
    get_extract_lab_document_use_case,
    get_lab_test_detail_use_case,
    get_list_lab_tests_use_case,
)
from app.presentation.schemas.health_schema import ErrorResponse
from app.presentation.schemas.lab_schema import (
    ExtractedLabParameterResponse,
    LabAnalysisRequest,
    LabAnalysisResponse,
    LabAnalyzedParameterResponse,
    LabDocumentExtractionResponse,
    LabMLAssessmentResponse,
    LabParameterResponse,
    LabReferenceRangeResponse,
    LabTestDetailResponse,
    LabTestSummaryResponse,
)

router = APIRouter(prefix="/lab-results", tags=["Laboratory Analysis"])


@router.get(
    "/tests",
    response_model=list[LabTestSummaryResponse],
    responses={
        503: {"model": ErrorResponse, "description": "Catálogo o base de datos no disponible."},
    },
    summary="Consultar pruebas de laboratorio admitidas",
    description=(
        "Devuelve el catálogo vigente de pruebas de laboratorio autorizadas desde PostgreSQL. "
        "Si la base de datos aún no está configurada, devuelve HTTP 503."
    ),
)
def list_lab_tests(
    use_case: ListLabTestsUseCase = Depends(get_list_lab_tests_use_case),
) -> list[LabTestSummaryResponse]:
    items = use_case.execute()
    return [
        LabTestSummaryResponse(
            id=item.id,
            name=item.name,
            description=item.description,
            status=item.status,
        )
        for item in items
    ]


@router.get(
    "/tests/{test_id}",
    response_model=LabTestDetailResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Prueba de laboratorio no encontrada."},
        503: {"model": ErrorResponse, "description": "Catálogo o base de datos no disponible."},
    },
    summary="Consultar parámetros e intervalos de una prueba",
    description=(
        "Obtiene los parámetros, unidades admitidas y los intervalos de referencia verificados "
        "correspondientes a una prueba de laboratorio específica."
    ),
)
def get_lab_test_detail(
    test_id: int = Path(..., gt=0, description="Identificador de la prueba de laboratorio."),
    use_case: GetLabTestDetailUseCase = Depends(get_lab_test_detail_use_case),
) -> LabTestDetailResponse:
    detail = use_case.execute(lab_test_id=test_id)
    return LabTestDetailResponse(
        id=detail.id,
        name=detail.name,
        description=detail.description,
        status=detail.status,
        contexts=detail.contexts,
        supports_age_context=detail.supports_age_context,
        age_min=detail.age_min,
        age_max=detail.age_max,
        age_ml_min=detail.age_ml_min,
        age_ml_max_uncensored=detail.age_ml_max_uncensored,
        parameters=[
            LabParameterResponse(
                id=p.id,
                name=p.name,
                unit=p.unit,
                allowed_units=p.allowed_units,
                required=p.required,
                allow_negative=p.allow_negative,
                reference_ranges=[
                    LabReferenceRangeResponse(
                        id=r.id,
                        min_value=r.min_value,
                        max_value=r.max_value,
                        context=r.context,
                        source=r.source,
                        version=r.version,
                        methodology_note=r.methodology_note,
                    )
                    for r in p.reference_ranges
                ],
            )
            for p in detail.parameters
        ],
    )


@router.post(
    "/analyze",
    response_model=LabAnalysisResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Prueba de laboratorio no encontrada."},
        422: {"model": ErrorResponse, "description": "Datos o unidades incompatibles."},
        429: {"model": ErrorResponse, "description": "Demasiadas solicitudes."},
        503: {"model": ErrorResponse, "description": "Referencias o base de datos no disponibles."},
    },
    summary="Analizar resultados de laboratorio",
    description=(
        "Valida valores y unidades, consulta los intervalos de referencia verificados aplicables "
        "y devuelve una interpretación orientativa sin sustituir el diagnóstico profesional ni "
        "almacenar los valores ingresados."
    ),
)
def analyze_lab_results(
    request_body: LabAnalysisRequest,
    use_case: AnalyzeLabResultsUseCase = Depends(get_analyze_lab_results_use_case),
) -> LabAnalysisResponse:
    domain_inputs = [
        LabParameterInput(
            parameter_id=item.parameter_id,
            value=item.value,
            unit=item.unit,
        )
        for item in request_body.parameters
    ]
    result = use_case.execute(
        lab_test_id=request_body.lab_test_id,
        context=request_body.context,
        inputs=domain_inputs,
        age_years=request_body.age_years,
        age_value=request_body.age_value,
        age_unit=request_body.age_unit,
        include_experimental_ml_demo=request_body.include_experimental_ml_demo,
    )
    ml_response = (
        LabMLAssessmentResponse(
            status=result.ml_assessment.status,
            model_name=result.ml_assessment.model_name,
            model_version=result.ml_assessment.model_version,
            probability=result.ml_assessment.probability,
            calibrated=result.ml_assessment.calibrated,
            threshold=result.ml_assessment.threshold,
            pattern_label=result.ml_assessment.pattern_label,
            summary=result.ml_assessment.summary,
            limitations=result.ml_assessment.limitations,
            disclaimer=result.ml_assessment.disclaimer,
        )
        if result.ml_assessment is not None
        else None
    )
    return LabAnalysisResponse(
        test_name=result.test_name,
        context=result.context,
        summary=result.summary,
        parameters=[
            LabAnalyzedParameterResponse(
                parameter_id=p.parameter_id,
                parameter_name=p.parameter_name,
                entered_value=p.entered_value,
                unit=p.unit,
                reference_min=p.reference_min,
                reference_max=p.reference_max,
                reference_context=p.reference_context,
                reference_source=p.reference_source,
                classification=p.classification,
                observation=p.observation,
            )
            for p in result.parameters
        ],
        observations=result.observations,
        limitations=result.limitations,
        method_version=result.method_version,
        disclaimer=result.disclaimer,
        analyzed_at=result.analyzed_at,
        ml_assessment=ml_response,
        population_group=result.population_group,
        population_group_label=result.population_group_label,
    )


@router.post(
    "/extract",
    response_model=LabDocumentExtractionResponse,
    responses={
        413: {"model": ErrorResponse, "description": "Archivo supera el tamaño máximo (10 MB)."},
        415: {"model": ErrorResponse, "description": "Formato de archivo no admitido."},
        422: {"model": ErrorResponse, "description": "Documento sin texto legible o sin parámetros compatibles."},
        503: {"model": ErrorResponse, "description": "Catálogo o base de datos no disponibles."},
    },
    summary="Extraer automáticamente resultados desde un examen de laboratorio (PDF, TXT, CSV u OCR)",
    description=(
        "Procesa temporalmente en memoria un documento de laboratorio (PDF digital, TXT, CSV o texto "
        "extraído por OCR local desde imagen), identifica el examen aplicable, normaliza unidades "
        "y devuelve los valores estructurados para autocompletar el formulario sin almacenar datos personales."
    ),
)
async def extract_lab_document(
    file: UploadFile | None = File(
        default=None,
        description="Documento de resultados de laboratorio (PDF, TXT o CSV).",
    ),
    raw_text: str | None = Form(
        default=None,
        description="Texto sin procesar obtenido por OCR local en el navegador desde una imagen del examen.",
    ),
    lab_test_id: int | None = Form(
        default=None,
        gt=0,
        description="Identificador opcional de la prueba actualmente seleccionada.",
    ),
    use_case: ExtractLabDocumentUseCase = Depends(get_extract_lab_document_use_case),
) -> LabDocumentExtractionResponse:
    raw_bytes = await file.read() if file is not None else None
    result = await run_in_threadpool(
        use_case.execute,
        filename=file.filename if file is not None else None,
        content_type=file.content_type if file is not None else None,
        raw_bytes=raw_bytes,
        raw_text=raw_text,
        preferred_test_id=lab_test_id,
    )
    return LabDocumentExtractionResponse(
        detected_test_id=result.detected_test_id,
        detected_test_name=result.detected_test_name,
        detected_context=result.detected_context,
        detected_age_value=result.detected_age_value,
        detected_age_unit=result.detected_age_unit,
        detected_sex=result.detected_sex,
        detected_fasting=result.detected_fasting,
        extracted_parameters=[
            ExtractedLabParameterResponse(
                parameter_id=item.parameter_id,
                parameter_name=item.parameter_name,
                value=item.value,
                unit=item.unit,
                raw_value=item.raw_value,
                raw_unit=item.raw_unit,
                converted_unit=item.converted_unit,
                conversion_note=item.conversion_note,
            )
            for item in result.extracted_parameters
        ],
        missing_required_parameters=result.missing_required_parameters,
        warnings=result.warnings,
        source_type=result.source_type,
    )
