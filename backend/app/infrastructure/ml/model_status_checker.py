import importlib.util
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError

from app.domain.entities.health import (
    ComponentHealth,
    ModelAvailability,
    ServiceStatus,
)
from app.domain.interfaces.health_checker import ModelAvailabilityChecker
from app.infrastructure.config.settings import Settings
from app.infrastructure.database.models import (
    AIModelRecord,
    LabTestModel,
    ModuleModel,
    ReferenceRangeModel,
)
from app.infrastructure.database.session import session_scope
from app.infrastructure.ml.lab_inference_adapter import check_runtime_ml_dependencies
from app.infrastructure.ml.model_registry import resolve_models_directory
from app.infrastructure.ml.sha256_verifier import verify_artifact_sha256


def _check_xray_runtime_deps() -> bool:
    return all(
        importlib.util.find_spec(pkg) is not None
        for pkg in ("cv2", "numpy", "torch", "torchvision")
    )


def _verify_matching_artifact(
    base_dir: Path | None,
    glob_pattern: str,
    expected_sha256: str | None,
) -> bool:
    if base_dir is None or not expected_sha256:
        return False
    candidates = [base_dir] if base_dir.is_file() else sorted(base_dir.glob(glob_pattern))
    if not candidates:
        return False
    return verify_artifact_sha256(candidates[-1], expected_sha256)


class LocalModelAvailabilityChecker(ModelAvailabilityChecker):
    """Verifies real availability of deterministic lab rules, pretrained X-ray DL, and demo lab ML."""

    def __init__(
        self,
        model_path: str,
        settings: Settings | None = None,
    ) -> None:
        self._model_path = model_path.strip()
        self._settings = settings

    def check(self) -> ModelAvailability:
        if self._settings is None or not self._settings.database_url.strip():
            return ModelAvailability(
                xray=ComponentHealth(
                    status=ServiceStatus.UNAVAILABLE,
                    detail="Modelo Deep Learning radiográfico no disponible sin configuración de base de datos y artefacto SHA-256.",
                ),
                lab=ComponentHealth(
                    status=ServiceStatus.UNAVAILABLE,
                    detail="Demostración ML experimental de laboratorio no disponible sin configuración de base de datos y artefacto SHA-256.",
                ),
                lab_rules=ComponentHealth(
                    status=ServiceStatus.UNAVAILABLE,
                    detail="El motor de reglas de laboratorio requiere conexión a los intervalos verificados en base de datos.",
                ),
            )

        active_tests = 0
        active_ranges = 0
        active_hashes_by_module: dict[str, str] = {}
        db_ok = False
        try:
            with session_scope(self._settings) as session:
                active_tests = (
                    session.scalar(
                        select(func.count(LabTestModel.id)).where(LabTestModel.status == "active")
                    )
                    or 0
                )
                active_ranges = (
                    session.scalar(
                        select(func.count(ReferenceRangeModel.id)).where(
                            ReferenceRangeModel.status == "active"
                        )
                    )
                    or 0
                )
                rows = session.execute(
                    select(ModuleModel.code, AIModelRecord.artifact_hash)
                    .join(AIModelRecord, AIModelRecord.module_id == ModuleModel.id)
                    .where(AIModelRecord.status == "active")
                    .order_by(AIModelRecord.id.asc())
                ).all()
                for mod_code, artifact_hash in rows:
                    active_hashes_by_module[mod_code] = artifact_hash
                db_ok = True
        except SQLAlchemyError:
            db_ok = False

        base_dir = resolve_models_directory(self._settings, self._model_path)
        xray_ready = (
            db_ok
            and _check_xray_runtime_deps()
            and _verify_matching_artifact(
                base_dir,
                "xray_model_v*.pt",
                active_hashes_by_module.get("xray-analysis"),
            )
        )
        lab_deps_ok, _ = check_runtime_ml_dependencies("1.9.1")
        lab_ml_ready = (
            db_ok
            and lab_deps_ok
            and _verify_matching_artifact(
                base_dir,
                "lab_model_v*.joblib",
                active_hashes_by_module.get("lab-analysis"),
            )
        )

        xray_health = (
            ComponentHealth(
                status=ServiceStatus.OPERATIONAL,
                detail=(
                    "Modelo preentrenado TorchXRayVision DenseNet-121 (Apache-2.0) verificado por "
                    "SHA-256 y operativo para demostración académica (4 hallazgos autorizados)."
                ),
            )
            if xray_ready
            else ComponentHealth(
                status=ServiceStatus.UNAVAILABLE,
                detail=(
                    "No fue posible verificar el modelo radiográfico porque no hay conexión con la "
                    "base de datos PostgreSQL (Supabase). Verifique DATABASE_URL en backend/.env."
                    if not db_ok
                    else "Modelo Deep Learning radiográfico no disponible (requiere registro activo en "
                    "ai_models y artefacto xray_model_v1.0.0.pt con SHA-256 verificado)."
                ),
            )
        )
        lab_ml_health = (
            ComponentHealth(
                status=ServiceStatus.OPERATIONAL,
                detail=(
                    "Demostración ML experimental de laboratorio (Logistic Regression calibrada NHANES) "
                    "verificada por SHA-256; las reglas deterministas siguen siendo el motor principal."
                ),
            )
            if lab_ml_ready
            else ComponentHealth(
                status=ServiceStatus.UNAVAILABLE,
                detail=(
                    "No fue posible verificar el modelo ML de laboratorio porque no hay conexión con "
                    "la base de datos PostgreSQL (Supabase). Verifique DATABASE_URL en backend/.env."
                    if not db_ok
                    else "Demostración ML experimental de laboratorio no disponible (requiere registro activo "
                    "en ai_models y artefacto lab_model_v1.0.0.joblib con SHA-256 verificado)."
                ),
            )
        )
        if not db_ok:
            lab_rules_health = ComponentHealth(
                status=ServiceStatus.UNAVAILABLE,
                detail="No fue posible verificar la disponibilidad de referencias clínicas de laboratorio.",
            )
        elif active_tests > 0 and active_ranges > 0:
            lab_rules_health = ComponentHealth(
                status=ServiceStatus.OPERATIONAL,
                detail=(
                    "Motor de reglas deterministas con intervalos de referencia y límites "
                    "clínicos verificados operativo."
                ),
            )
        else:
            lab_rules_health = ComponentHealth(
                status=ServiceStatus.UNAVAILABLE,
                detail="No existen pruebas ni intervalos de referencia verificados activos en la base de datos.",
            )

        return ModelAvailability(
            xray=xray_health,
            lab=lab_ml_health,
            lab_rules=lab_rules_health,
        )
