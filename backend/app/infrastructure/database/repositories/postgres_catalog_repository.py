from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, selectinload, sessionmaker

from app.domain.entities.lab import LabParameter, LabTest, ReferenceRange
from app.domain.entities.xray import XrayType
from app.domain.exceptions.domain_exceptions import ServiceUnavailableError
from app.domain.interfaces.lab_interfaces import LabCatalogRepository
from app.domain.interfaces.technical_event_repository import TechnicalEventRepository
from app.domain.interfaces.xray_interfaces import XrayCatalogRepository
from app.infrastructure.config.settings import Settings
from app.infrastructure.database.models import (
    LabParameterModel,
    LabTestModel,
    ModuleModel,
    TechnicalEventModel,
    XrayTypeModel,
)
from app.infrastructure.database.session import session_scope


def _xray_population_metadata(code: str) -> tuple[tuple[str, ...], bool, str]:
    if code == "chest_pediatric":
        return (
            ("child", "adolescent"),
            False,
            "Visor clínico y validación activos. El análisis automatizado no está disponible para población infantil ni adolescente al no existir un modelo pediátrico abierto validado.",
        )
    if code == "chest_neonatal":
        return (
            ("newborn",),
            False,
            "Visor clínico y validación activos. El análisis automatizado no está disponible para recién nacidos al no existir un modelo neonatal abierto validado.",
        )
    return (
        ("adult", "older_adult"),
        True,
        "Modelo preentrenado TorchXRayVision DenseNet-121 con respaldo en cohortes adultas (≥ 18 años).",
    )


class PostgresXrayCatalogRepository(XrayCatalogRepository):
    """SQLAlchemy ORM repository for authorized radiographic study types."""

    def __init__(
        self,
        settings: Settings,
        session_factory: sessionmaker[Session] | None = None,
    ) -> None:
        self._settings = settings
        self._session_factory = session_factory

    def _ensure_configured(self) -> None:
        if self._session_factory is None and not self._settings.database_url.strip():
            raise ServiceUnavailableError(
                "El catálogo de radiografías no está disponible porque la base de datos aún no ha sido configurada."
            )

    def list_active_types(self) -> list[XrayType]:
        self._ensure_configured()
        try:
            with session_scope(self._settings, self._session_factory) as session:
                stmt = (
                    select(XrayTypeModel)
                    .where(XrayTypeModel.status == "active")
                    .order_by(XrayTypeModel.id.asc())
                )
                rows = session.scalars(stmt).all()
                results: list[XrayType] = []
                for row in rows:
                    groups, auto_ok, note = _xray_population_metadata(row.code)
                    results.append(
                        XrayType(
                            id=row.id,
                            name=row.name,
                            description=row.description,
                            status=row.status,
                            code=row.code,
                            supported_population_groups=groups,
                            automated_analysis_available=auto_ok,
                            population_scope_note=note,
                        )
                    )
                return results
        except SQLAlchemyError as exc:
            raise ServiceUnavailableError(
                "El catálogo de radiografías aún no se encuentra disponible en PostgreSQL."
            ) from exc

    def get_type_by_id(self, xray_type_id: int) -> XrayType | None:
        self._ensure_configured()
        try:
            with session_scope(self._settings, self._session_factory) as session:
                stmt = select(XrayTypeModel).where(
                    XrayTypeModel.id == xray_type_id,
                    XrayTypeModel.status == "active",
                )
                row = session.scalars(stmt).first()
                if row is None:
                    return None
                groups, auto_ok, note = _xray_population_metadata(row.code)
                return XrayType(
                    id=row.id,
                    name=row.name,
                    description=row.description,
                    status=row.status,
                    code=row.code,
                    supported_population_groups=groups,
                    automated_analysis_available=auto_ok,
                    population_scope_note=note,
                )
        except SQLAlchemyError as exc:
            raise ServiceUnavailableError(
                "No fue posible verificar el tipo de radiografía en PostgreSQL."
            ) from exc


class PostgresLabCatalogRepository(LabCatalogRepository):
    """SQLAlchemy ORM repository for laboratory tests, parameters, and reference ranges."""

    def __init__(
        self,
        settings: Settings,
        session_factory: sessionmaker[Session] | None = None,
    ) -> None:
        self._settings = settings
        self._session_factory = session_factory

    def _ensure_configured(self) -> None:
        if self._session_factory is None and not self._settings.database_url.strip():
            raise ServiceUnavailableError(
                "El catálogo de pruebas de laboratorio no está disponible porque la base de datos aún no ha sido configurada."
            )

    def list_active_tests(self) -> list[LabTest]:
        self._ensure_configured()
        try:
            with session_scope(self._settings, self._session_factory) as session:
                stmt = (
                    select(LabTestModel)
                    .where(LabTestModel.status == "active")
                    .order_by(LabTestModel.id.asc())
                )
                rows = session.scalars(stmt).all()
                return [
                    LabTest(
                        id=row.id,
                        name=row.name,
                        description=row.description,
                        status=row.status,
                        contexts=(),
                        parameters=(),
                        code=row.code,
                        supports_age_context=True,
                    )
                    for row in rows
                ]
        except SQLAlchemyError as exc:
            raise ServiceUnavailableError(
                "El catálogo de pruebas de laboratorio aún no se encuentra disponible en PostgreSQL."
            ) from exc

    def get_test_detail(self, lab_test_id: int) -> LabTest | None:
        self._ensure_configured()
        try:
            with session_scope(self._settings, self._session_factory) as session:
                stmt = (
                    select(LabTestModel)
                    .where(
                        LabTestModel.id == lab_test_id,
                        LabTestModel.status == "active",
                    )
                    .options(
                        selectinload(LabTestModel.parameters).selectinload(
                            LabParameterModel.reference_ranges
                        )
                    )
                )
                test_row = session.scalars(stmt).first()
                if test_row is None:
                    return None

                active_params = sorted(
                    (p for p in test_row.parameters if p.status == "active"),
                    key=lambda p: p.id,
                )

                contexts_seen: list[str] = []
                domain_params: list[LabParameter] = []

                for param in active_params:
                    active_ranges = sorted(
                        (r for r in param.reference_ranges if r.status == "active"),
                        key=lambda r: r.id,
                    )
                    for ref in active_ranges:
                        if ref.context and ref.context not in contexts_seen:
                            contexts_seen.append(ref.context)

                    domain_params.append(
                        LabParameter(
                            id=param.id,
                            lab_test_id=param.lab_test_id,
                            name=param.name,
                            unit=param.unit,
                            allowed_units=(param.unit,),
                            required=param.required,
                            allow_negative=param.allow_negative,
                            status=param.status,
                            reference_ranges=tuple(
                                ReferenceRange(
                                    id=ref.id,
                                    parameter_id=ref.parameter_id,
                                    min_value=ref.min_value,
                                    max_value=ref.max_value,
                                    context=ref.context,
                                    source=ref.source,
                                    version=ref.version,
                                    methodology_note=ref.methodology_note,
                                )
                                for ref in active_ranges
                            ),
                        )
                    )

                return LabTest(
                    id=test_row.id,
                    name=test_row.name,
                    description=test_row.description,
                    status=test_row.status,
                    contexts=tuple(contexts_seen),
                    parameters=tuple(domain_params),
                    code=test_row.code,
                    supports_age_context=True,
                )
        except SQLAlchemyError as exc:
            raise ServiceUnavailableError(
                "No fue posible consultar los parámetros e intervalos de referencia en PostgreSQL."
            ) from exc


class PostgresTechnicalEventRepository(TechnicalEventRepository):
    """Persists strictly non-identifiable technical events into PostgreSQL."""

    def __init__(
        self,
        settings: Settings,
        session_factory: sessionmaker[Session] | None = None,
    ) -> None:
        self._settings = settings
        self._session_factory = session_factory

    def record_event(
        self,
        module_code: str,
        event_type: str,
        status: str,
    ) -> None:
        if self._session_factory is None and not self._settings.database_url.strip():
            return
        try:
            with session_scope(self._settings, self._session_factory) as session:
                module = session.scalars(
                    select(ModuleModel).where(ModuleModel.code == module_code)
                ).first()
                if module is None:
                    return
                event = TechnicalEventModel(
                    module_id=module.id,
                    event_type=event_type[:80],
                    status=status[:32],
                )
                session.add(event)
                session.commit()
        except SQLAlchemyError:
            # Technical telemetry must never disrupt clinical request handling (RNF-010)
            return
