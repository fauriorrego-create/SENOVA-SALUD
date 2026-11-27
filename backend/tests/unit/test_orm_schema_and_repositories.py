from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.infrastructure.config.settings import Settings
from app.infrastructure.database.base import Base
from app.infrastructure.database.models import (
    AIModelRecord,
    LabParameterModel,
    LabTestModel,
    ModelMetricModel,
    ModuleModel,
    ReferenceRangeModel,
    TechnicalEventModel,
    XrayFindingModel,
    XrayTypeModel,
)
from app.infrastructure.database.repositories.postgres_catalog_repository import (
    PostgresLabCatalogRepository,
    PostgresTechnicalEventRepository,
    PostgresXrayCatalogRepository,
)

EXPECTED_TABLES = {
    "modules",
    "xray_types",
    "xray_findings",
    "lab_tests",
    "lab_parameters",
    "reference_ranges",
    "ai_models",
    "model_metrics",
    "technical_events",
}


def _make_isolated_session_factory():
    engine = create_engine("sqlite+pysqlite:///:memory:", future=True)

    @event.listens_for(engine, "connect")
    def _enable_sqlite_fks(dbapi_conn, _conn_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    return engine, sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def test_metadata_contains_exact_nine_authorized_tables_and_zero_personal_tables() -> None:
    actual_tables = set(Base.metadata.tables.keys())
    assert actual_tables == EXPECTED_TABLES
    forbidden = {"users", "patients", "clinical_histories", "medical_records", "appointments"}
    assert actual_tables.isdisjoint(forbidden)


def test_orm_referential_integrity_checks_and_cascade_rules() -> None:
    engine, session_factory = _make_isolated_session_factory()
    try:
        with session_factory() as session:
            mod_xray = ModuleModel(code="xray", name="Radiografías", description="Módulo técnico")
            mod_lab = ModuleModel(code="lab", name="Laboratorio", description="Módulo técnico")
            session.add_all([mod_xray, mod_lab])
            session.flush()

            xtype = XrayTypeModel(
                module_id=mod_xray.id,
                code="chest_fixture",
                name="Estudio fixture",
                description="Fixture unitario",
            )
            session.add(xtype)
            session.flush()

            finding = XrayFindingModel(
                xray_type_id=xtype.id,
                code="finding_a",
                name="Hallazgo técnico",
                description="Fixture unitario",
            )
            model = AIModelRecord(
                module_id=mod_xray.id,
                xray_type_id=xtype.id,
                name="model_fixture",
                version="0.1.0",
                architecture="candidate_cnn",
                artifact_hash="a" * 64,
                status="inactive",
            )
            session.add_all([finding, model])
            session.flush()

            metric = ModelMetricModel(
                model_id=model.id,
                metric_name="auroc",
                metric_value=0.81,
                split_name="test",
            )
            session.add(metric)
            session.commit()

            # Deleting AIModelRecord cascades to ModelMetricModel
            session.delete(model)
            session.commit()
            assert session.query(ModelMetricModel).count() == 0

            # ReferenceRange CHECK(min_value < max_value) blocks inverted intervals
            lab_test = LabTestModel(
                module_id=mod_lab.id,
                code="lab_fixture",
                name="Prueba técnica",
                description="Fixture",
            )
            session.add(lab_test)
            session.flush()

            param = LabParameterModel(
                lab_test_id=lab_test.id,
                code="param_a",
                name="Parámetro técnico",
                unit="mg/dL",
            )
            session.add(param)
            session.flush()

            bad_range = ReferenceRangeModel(
                parameter_id=param.id,
                min_value=120.0,
                max_value=80.0,
                context="Adulto",
                source="Fixture",
                version="v1",
            )
            session.add(bad_range)
            with pytest.raises(IntegrityError):
                session.commit()
            session.rollback()
    finally:
        engine.dispose()


def test_orm_repositories_map_active_catalogs_and_record_technical_events() -> None:
    engine, session_factory = _make_isolated_session_factory()
    settings = Settings(database_url="")
    try:
        with session_factory() as session:
            mod_xray = ModuleModel(code="xray", name="Radiografías", description="Módulo")
            mod_lab = ModuleModel(code="lab", name="Laboratorio", description="Módulo")
            session.add_all([mod_xray, mod_lab])
            session.flush()

            session.add_all(
                [
                    XrayTypeModel(
                        module_id=mod_xray.id,
                        code="active_type",
                        name="Tipo activo",
                        description="Activo",
                        status="active",
                    ),
                    XrayTypeModel(
                        module_id=mod_xray.id,
                        code="inactive_type",
                        name="Tipo inactivo",
                        description="Inactivo",
                        status="inactive",
                    ),
                ]
            )

            lab_test = LabTestModel(
                module_id=mod_lab.id,
                code="test_active",
                name="Prueba activa",
                description="Activa",
                status="active",
            )
            session.add(lab_test)
            session.flush()

            param = LabParameterModel(
                lab_test_id=lab_test.id,
                code="param_1",
                name="Parámetro 1",
                unit="g/dL",
                status="active",
            )
            session.add(param)
            session.flush()

            session.add(
                ReferenceRangeModel(
                    parameter_id=param.id,
                    min_value=12.0,
                    max_value=16.0,
                    context="Adulto",
                    source="Fuente técnica de prueba",
                    version="v1",
                    status="active",
                )
            )
            session.commit()

        xray_repo = PostgresXrayCatalogRepository(settings=settings, session_factory=session_factory)
        xray_types = xray_repo.list_active_types()
        assert len(xray_types) == 1
        assert xray_types[0].name == "Tipo activo"
        assert xray_repo.get_type_by_id(xray_types[0].id) is not None

        lab_repo = PostgresLabCatalogRepository(settings=settings, session_factory=session_factory)
        tests = lab_repo.list_active_tests()
        assert len(tests) == 1
        detail = lab_repo.get_test_detail(tests[0].id)
        assert detail is not None
        assert detail.contexts == ("Adulto",)
        assert len(detail.parameters) == 1
        assert detail.parameters[0].reference_ranges[0].min_value == 12.0

        event_repo = PostgresTechnicalEventRepository(settings=settings, session_factory=session_factory)
        event_repo.record_event(module_code="xray", event_type="health_check", status="ok")
        with session_factory() as session:
            assert session.query(TechnicalEventModel).count() == 1
    finally:
        engine.dispose()


def test_alembic_initial_revision_is_registered_and_reversible() -> None:
    alembic_ini_path = Path(__file__).resolve().parents[2] / "alembic.ini"
    cfg = Config(str(alembic_ini_path))
    cfg.set_main_option("script_location", str(alembic_ini_path.parent / "migrations"))
    script = ScriptDirectory.from_config(cfg)

    heads = script.get_heads()
    assert heads == ["20261126_0001"]
    rev = script.get_revision("20261126_0001")
    assert rev is not None
    assert rev.down_revision is None
    assert hasattr(rev.module, "upgrade")
    assert hasattr(rev.module, "downgrade")
