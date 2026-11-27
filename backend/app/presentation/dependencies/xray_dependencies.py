from fastapi import Depends

from app.application.use_cases.xray_use_cases import (
    AnalyzeXrayUseCase,
    ListXrayTypesUseCase,
)
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.database.repositories.postgres_catalog_repository import (
    PostgresTechnicalEventRepository,
    PostgresXrayCatalogRepository,
)
from app.infrastructure.imaging.xray_image_processor import PillowXrayImageProcessor
from app.infrastructure.ml.xray_inference_adapter import SafeXrayInferenceAdapter


def get_list_xray_types_use_case(
    settings: Settings = Depends(get_settings),
) -> ListXrayTypesUseCase:
    repository = PostgresXrayCatalogRepository(settings=settings)
    return ListXrayTypesUseCase(catalog_repository=repository)


def get_analyze_xray_use_case(
    settings: Settings = Depends(get_settings),
) -> AnalyzeXrayUseCase:
    processor = PillowXrayImageProcessor(max_upload_size_mb=settings.max_upload_size_mb)
    repository = PostgresXrayCatalogRepository(settings=settings)
    event_repository = PostgresTechnicalEventRepository(settings=settings)
    inference_service = SafeXrayInferenceAdapter(
        model_path=settings.model_path,
        settings=settings,
    )
    return AnalyzeXrayUseCase(
        image_processor=processor,
        catalog_repository=repository,
        inference_service=inference_service,
        technical_event_repository=event_repository,
    )
