from app.application.dtos.xray_dto import (
    XrayAnalysisDTO,
    XrayFindingDTO,
    XrayTypeDTO,
)
from app.domain.entities.xray import XrayImagePayload
from app.domain.exceptions.domain_exceptions import (
    ResourceNotFoundError,
    ServiceUnavailableError,
)
from app.domain.interfaces.technical_event_repository import TechnicalEventRepository
from app.domain.interfaces.xray_interfaces import (
    ChestXrayDomainValidator,
    XrayCatalogRepository,
    XrayImageProcessor,
    XrayModelInferenceService,
)
from app.domain.services.population_group import resolve_age_profile


class ListXrayTypesUseCase:
    """Returns authorized X-ray types available in PostgreSQL with population coverage metadata."""

    def __init__(self, catalog_repository: XrayCatalogRepository) -> None:
        self._catalog_repository = catalog_repository

    def execute(self) -> list[XrayTypeDTO]:
        items = self._catalog_repository.list_active_types()
        return [
            XrayTypeDTO(
                id=item.id,
                name=item.name,
                description=item.description,
                status=item.status,
                code=item.code,
                supported_population_groups=list(item.supported_population_groups),
                automated_analysis_available=item.automated_analysis_available,
                population_scope_note=item.population_scope_note,
            )
            for item in items
        ]


class ValidateXrayImageUseCase:
    """Validates file format, safety, and frontal chest radiograph visual criteria before inference."""

    def __init__(
        self,
        image_processor: XrayImageProcessor,
        domain_validator: ChestXrayDomainValidator,
    ) -> None:
        self._image_processor = image_processor
        self._domain_validator = domain_validator

    def execute(self, payload: XrayImagePayload) -> dict[str, object]:
        validated = self._image_processor.validate_and_sanitize(payload)
        self._domain_validator.validate_chest_radiograph(validated)
        return {
            "valid": True,
            "width": validated.width,
            "height": validated.height,
            "format": validated.format_name,
            "message": "Imagen compatible con radiografía frontal de tórax en escala de grises.",
        }


class AnalyzeXrayUseCase:
    """Orchestrates validation, chest X-ray domain check, population guard, and Deep Learning inference."""

    def __init__(
        self,
        image_processor: XrayImageProcessor,
        catalog_repository: XrayCatalogRepository,
        inference_service: XrayModelInferenceService,
        technical_event_repository: TechnicalEventRepository | None = None,
        domain_validator: ChestXrayDomainValidator | None = None,
    ) -> None:
        self._image_processor = image_processor
        self._catalog_repository = catalog_repository
        self._inference_service = inference_service
        self._technical_event_repository = technical_event_repository
        self._domain_validator = domain_validator

    def execute(
        self,
        payload: XrayImagePayload,
        xray_type_id: int,
        age_value: int | None = None,
        age_unit: str | None = None,
    ) -> XrayAnalysisDTO:
        # 1. Always validate format, size, magic bytes, integrity, dimensions, and strip metadata first
        validated_image = self._image_processor.validate_and_sanitize(payload)

        # 2. Validate optional temporary age and determine population group
        age_profile = (
            resolve_age_profile(age_value=age_value, age_unit=age_unit or "years")
            if age_value is not None
            else None
        )

        # 3. Verify model availability before querying catalog when completely offline (RN-012, RN-013)
        if not self._inference_service.is_available():
            raise ServiceUnavailableError(
                "El modelo de análisis radiográfico aún no se encuentra disponible. "
                "La imagen fue validada correctamente y los datos temporales fueron eliminados."
            )

        # 3b. Verify frontal chest X-ray visual & anatomical domain before inference (reject photos/landscapes)
        if self._domain_validator is not None:
            self._domain_validator.validate_chest_radiograph(validated_image)

        # 4. Verify the requested X-ray type exists in the authorized catalog (RN-001)
        xray_type = self._catalog_repository.get_type_by_id(xray_type_id)
        if xray_type is None:
            raise ResourceNotFoundError(
                "El tipo de radiografía seleccionado no existe o no se encuentra habilitado."
            )

        # 5. Strictly block DenseNet-121 inference for pediatric/neonatal studies or ages < 18
        if not xray_type.automated_analysis_available:
            raise ServiceUnavailableError(
                "El análisis automatizado con Deep Learning no está disponible para "
                f"{xray_type.name.lower()}. No existe un modelo pediátrico/neonatal abierto "
                "validado para estas poblaciones; puede usar el visor clínico para inspección visual."
            )

        if (
            age_profile is not None
            and xray_type.supported_population_groups
            and age_profile.population_group.value not in xray_type.supported_population_groups
        ):
            raise ServiceUnavailableError(
                f"El análisis automatizado con DenseNet-121 no está disponible para "
                f"{age_profile.population_label}. El modelo cuenta con respaldo únicamente en "
                "adultos y adultos mayores (≥ 18 años); puede inspeccionar la radiografía en el visor."
            )

        # 6. Run real inference on the validated, metadata-stripped image in memory only
        result = self._inference_service.predict(validated_image, xray_type)

        # 7. Strictly non-identifiable technical event: NEVER persist images, age, or scores (RNF-004)
        if self._technical_event_repository is not None:
            self._technical_event_repository.record_event(
                module_code="xray-analysis",
                event_type="xray_dl_inference",
                status="completed",
            )

        return XrayAnalysisDTO(
            xray_type=result.xray_type,
            findings=[
                XrayFindingDTO(
                    id=finding.id,
                    label=finding.label,
                    description=finding.description,
                    score=finding.score,
                    is_calibrated_probability=finding.is_calibrated_probability,
                )
                for finding in result.findings
            ],
            summary=result.summary,
            model_name=result.model_name,
            model_version=result.model_version,
            limitations=list(result.limitations),
            disclaimer=result.disclaimer,
            analyzed_at=result.analyzed_at,
            population_group=(
                age_profile.population_group.value if age_profile is not None else "adult"
            ),
            population_group_label=(
                age_profile.population_label
                if age_profile is not None
                else "Adulto / Adulto mayor (≥ 18 años)"
            ),
        )
