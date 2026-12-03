from app.application.dtos.lab_dto import (
    ExtractedLabParameterDTO,
    LabAnalysisDTO,
    LabAnalyzedParameterDTO,
    LabDocumentExtractionDTO,
    LabMLAssessmentDTO,
    LabParameterDTO,
    LabReferenceRangeDTO,
    LabTestDetailDTO,
    LabTestSummaryDTO,
)
from app.domain.entities.lab import LabParameterInput
from app.domain.exceptions.domain_exceptions import (
    InvalidInputError,
    ResourceNotFoundError,
)
from app.domain.interfaces.lab_interfaces import (
    LabCatalogRepository,
    LabDocumentTextExtractor,
    LabMLInferenceService,
)
from app.domain.interfaces.technical_event_repository import TechnicalEventRepository
from app.domain.services.lab_document_parser import parse_lab_document_text
from app.domain.services.lab_rules import evaluate_lab_results
from app.domain.services.population_group import resolve_age_profile


class ListLabTestsUseCase:
    """Returns authorized laboratory tests stored in PostgreSQL."""

    def __init__(self, catalog_repository: LabCatalogRepository) -> None:
        self._catalog_repository = catalog_repository

    def execute(self) -> list[LabTestSummaryDTO]:
        tests = self._catalog_repository.list_active_tests()
        return [
            LabTestSummaryDTO(
                id=test.id,
                name=test.name,
                description=test.description,
                status=test.status,
            )
            for test in tests
        ]


class GetLabTestDetailUseCase:
    """Returns parameters, units, and verified multi-population reference ranges for a laboratory test."""

    def __init__(self, catalog_repository: LabCatalogRepository) -> None:
        self._catalog_repository = catalog_repository

    def execute(self, lab_test_id: int) -> LabTestDetailDTO:
        test = self._catalog_repository.get_test_detail(lab_test_id)
        if test is None:
            raise ResourceNotFoundError(
                "La prueba de laboratorio solicitada no existe o no se encuentra disponible."
            )

        return LabTestDetailDTO(
            id=test.id,
            name=test.name,
            description=test.description,
            status=test.status,
            contexts=list(test.contexts),
            supports_age_context=test.supports_age_context,
            age_min=0,
            age_max=110,
            age_ml_min=18,
            age_ml_max_uncensored=80,
            parameters=[
                LabParameterDTO(
                    id=param.id,
                    name=param.name,
                    unit=param.unit,
                    allowed_units=list(param.allowed_units),
                    required=param.required,
                    allow_negative=param.allow_negative,
                    reference_ranges=[
                        LabReferenceRangeDTO(
                            id=ref.id,
                            min_value=ref.min_value,
                            max_value=ref.max_value,
                            context=ref.context,
                            source=ref.source,
                            version=ref.version,
                            methodology_note=ref.methodology_note,
                        )
                        for ref in param.reference_ranges
                    ],
                )
                for param in test.parameters
            ],
        )


class AnalyzeLabResultsUseCase:
    """Validates submitted laboratory values and evaluates them against verified intervals.

    Deterministic rules operate across all 5 population groups wherever verified references exist.
    Controlled experimental ML inference (NHANES 18-80) executes ONLY when explicitly requested via
    `include_experimental_ml_demo=True`, without ever extrapolating to minors (< 18) or > 80.
    """

    def __init__(
        self,
        catalog_repository: LabCatalogRepository,
        technical_event_repository: TechnicalEventRepository | None = None,
        ml_demo_service: LabMLInferenceService | None = None,
    ) -> None:
        self._catalog_repository = catalog_repository
        self._technical_event_repository = technical_event_repository
        self._ml_demo_service = ml_demo_service

    def execute(
        self,
        lab_test_id: int,
        context: str | None,
        inputs: list[LabParameterInput],
        age_years: int | None = None,
        age_value: int | None = None,
        age_unit: str | None = None,
        include_experimental_ml_demo: bool = False,
    ) -> LabAnalysisDTO:
        test = self._catalog_repository.get_test_detail(lab_test_id)
        if test is None:
            raise ResourceNotFoundError(
                "La prueba de laboratorio seleccionada no existe o no se encuentra habilitada."
            )

        result = evaluate_lab_results(
            test=test,
            context=context,
            inputs=inputs,
            method_version="deterministic-rules-v1",
            age_years=age_years,
            age_value=age_value,
            age_unit=age_unit,
        )

        # Compute integer whole years for NHANES ML domain enforcement (18-80 only)
        ml_age_years = age_years
        if age_value is not None:
            resolved_age = resolve_age_profile(age_value=age_value, age_unit=age_unit or "years")
            if resolved_age is not None:
                ml_age_years = resolved_age.whole_years

        ml_assessment = result.ml_assessment
        if include_experimental_ml_demo and self._ml_demo_service is not None:
            ml_assessment = self._ml_demo_service.evaluate_if_applicable(
                test=test,
                context=context,
                inputs=inputs,
                age_years=ml_age_years,
            )

        # Strictly non-identifiable technical event: NEVER persist age or lab values (RNF-004)
        if self._technical_event_repository is not None:
            event_type = (
                "lab_rules_and_ml_demo"
                if ml_assessment is not None
                else "lab_rules_evaluation"
            )
            self._technical_event_repository.record_event(
                module_code="lab-analysis",
                event_type=event_type,
                status="completed",
            )

        ml_dto = (
            LabMLAssessmentDTO(
                status=ml_assessment.status,
                model_name=ml_assessment.model_name,
                model_version=ml_assessment.model_version,
                probability=ml_assessment.probability,
                calibrated=ml_assessment.calibrated,
                threshold=ml_assessment.threshold,
                pattern_label=ml_assessment.pattern_label,
                summary=ml_assessment.summary,
                limitations=list(ml_assessment.limitations),
                disclaimer=ml_assessment.disclaimer,
            )
            if ml_assessment is not None
            else None
        )

        return LabAnalysisDTO(
            test_name=result.test_name,
            context=result.context,
            summary=result.summary,
            parameters=[
                LabAnalyzedParameterDTO(
                    parameter_id=item.parameter_id,
                    parameter_name=item.parameter_name,
                    entered_value=item.entered_value,
                    unit=item.unit,
                    reference_min=item.reference_min,
                    reference_max=item.reference_max,
                    reference_context=item.reference_context,
                    reference_source=item.reference_source,
                    classification=item.classification.value,
                    observation=item.observation,
                )
                for item in result.parameters
            ],
            observations=list(result.observations),
            limitations=list(result.limitations),
            method_version=result.method_version,
            disclaimer=result.disclaimer,
            analyzed_at=result.analyzed_at,
            ml_assessment=ml_dto,
            population_group=result.population_group,
            population_group_label=result.population_group_label,
        )


class ExtractLabDocumentUseCase:
    """Extracts structured lab values temporarily from a PDF, TXT/CSV, or OCR text report."""

    MAX_RAW_TEXT_CHARS = 100_000

    def __init__(
        self,
        catalog_repository: LabCatalogRepository,
        text_extractor: LabDocumentTextExtractor,
        technical_event_repository: TechnicalEventRepository | None = None,
    ) -> None:
        self._catalog_repository = catalog_repository
        self._text_extractor = text_extractor
        self._technical_event_repository = technical_event_repository

    def execute(
        self,
        *,
        filename: str | None = None,
        content_type: str | None = None,
        raw_bytes: bytes | None = None,
        raw_text: str | None = None,
        preferred_test_id: int | None = None,
    ) -> LabDocumentExtractionDTO:
        if raw_bytes is not None and len(raw_bytes) > 0:
            extracted_text, source_type = self._text_extractor.extract_text(
                filename=filename or "documento.pdf",
                content_type=content_type or "",
                raw_bytes=raw_bytes,
            )
        elif raw_text is not None and raw_text.strip():
            extracted_text = raw_text[: self.MAX_RAW_TEXT_CHARS]
            source_type = "ocr_image"
        else:
            raise InvalidInputError(
                "Debe adjuntar un archivo de resultados (PDF, TXT o CSV) o texto extraído de una imagen."
            )

        active_summaries = self._catalog_repository.list_active_tests()
        detailed_tests = []
        for summary in active_summaries:
            detail = self._catalog_repository.get_test_detail(summary.id)
            if detail is not None:
                detailed_tests.append(detail)

        parsed = parse_lab_document_text(
            raw_text=extracted_text,
            catalog_tests=detailed_tests,
            preferred_test_id=preferred_test_id,
            source_type=source_type,
        )

        # Strictly non-identifiable technical telemetry: NEVER store extracted lab values or text
        if self._technical_event_repository is not None:
            self._technical_event_repository.record_event(
                module_code="lab-analysis",
                event_type="lab_document_extract",
                status="completed",
            )

        return LabDocumentExtractionDTO(
            detected_test_id=parsed.detected_test_id,
            detected_test_name=parsed.detected_test_name,
            detected_context=parsed.detected_context,
            detected_age_value=parsed.detected_age_value,
            detected_age_unit=parsed.detected_age_unit,
            detected_sex=parsed.detected_sex,
            detected_fasting=parsed.detected_fasting,
            extracted_parameters=[
                ExtractedLabParameterDTO(
                    parameter_id=item.parameter_id,
                    parameter_name=item.parameter_name,
                    value=item.value,
                    unit=item.unit,
                    raw_value=item.raw_value,
                    raw_unit=item.raw_unit,
                    converted_unit=item.converted_unit,
                    conversion_note=item.conversion_note,
                )
                for item in parsed.extracted_parameters
            ],
            missing_required_parameters=list(parsed.missing_required_parameters),
            warnings=list(parsed.warnings),
            source_type=parsed.source_type,
        )
