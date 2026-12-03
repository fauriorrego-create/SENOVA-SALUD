from fastapi import Depends

from app.application.use_cases.lab_use_cases import (
    AnalyzeLabResultsUseCase,
    ExtractLabDocumentUseCase,
    GetLabTestDetailUseCase,
    ListLabTestsUseCase,
)
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.database.repositories.postgres_catalog_repository import (
    PostgresLabCatalogRepository,
    PostgresTechnicalEventRepository,
)
from app.infrastructure.documents.lab_document_extractor import (
    InMemoryLabDocumentExtractor,
)
from app.infrastructure.ml.lab_inference_adapter import SafeLabMLInferenceAdapter


def get_list_lab_tests_use_case(
    settings: Settings = Depends(get_settings),
) -> ListLabTestsUseCase:
    repository = PostgresLabCatalogRepository(settings=settings)
    return ListLabTestsUseCase(catalog_repository=repository)


def get_lab_test_detail_use_case(
    settings: Settings = Depends(get_settings),
) -> GetLabTestDetailUseCase:
    repository = PostgresLabCatalogRepository(settings=settings)
    return GetLabTestDetailUseCase(catalog_repository=repository)


def get_analyze_lab_results_use_case(
    settings: Settings = Depends(get_settings),
) -> AnalyzeLabResultsUseCase:
    repository = PostgresLabCatalogRepository(settings=settings)
    event_repository = PostgresTechnicalEventRepository(settings=settings)
    ml_demo_service = SafeLabMLInferenceAdapter(
        model_path=settings.model_path,
        approved_for_production=False,
        authorized_for_academic_demo=True,
        settings=settings,
    )
    return AnalyzeLabResultsUseCase(
        catalog_repository=repository,
        technical_event_repository=event_repository,
        ml_demo_service=ml_demo_service,
    )


def get_extract_lab_document_use_case(
    settings: Settings = Depends(get_settings),
) -> ExtractLabDocumentUseCase:
    repository = PostgresLabCatalogRepository(settings=settings)
    extractor = InMemoryLabDocumentExtractor(max_upload_size_mb=settings.max_upload_size_mb)
    event_repository = PostgresTechnicalEventRepository(settings=settings)
    return ExtractLabDocumentUseCase(
        catalog_repository=repository,
        text_extractor=extractor,
        technical_event_repository=event_repository,
    )
