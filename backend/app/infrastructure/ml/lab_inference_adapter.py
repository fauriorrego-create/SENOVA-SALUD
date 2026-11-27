"""Controlled inference adapter for SHA-256-verified laboratory Scikit-learn models (T16/T19).

Strictly keeps deterministic rules separate from experimental Machine Learning inference.
Verifies explicit authorization flag (production OR controlled academic demo), SHA-256 integrity,
runtime dependency compatibility, exact feature order, clinical units (mg/dL), fasting context
(>= 8 h), adult age bounds (18-80 without extrapolation), and biological sex mapping.
Never emits binary clinical decisions or arbitrary clinical bands, and never persists inputs.
"""

from __future__ import annotations

import importlib.metadata
from pathlib import Path
import threading
from typing import TYPE_CHECKING, Any

from app.domain.entities.lab import LabMLAssessment, LabParameterInput, LabTest
from app.domain.interfaces.lab_interfaces import LabMLInferenceService
from app.infrastructure.ml.sha256_verifier import verify_artifact_sha256

if TYPE_CHECKING:
    from app.infrastructure.config.settings import Settings

EXPECTED_FEATURE_ORDER = (
    "total_cholesterol",
    "triglycerides",
    "serum_creatinine",
    "age_years",
    "sex",
)
REQUIRED_NUMERIC_FEATURES = (
    "total_cholesterol",
    "triglycerides",
    "serum_creatinine",
    "age_years",
)
REQUIRED_BIOMARKER_UNITS = {
    "total_cholesterol": "mg/dL",
    "triglycerides": "mg/dL",
    "serum_creatinine": "mg/dL",
}
PARAMETER_NAME_TO_FEATURE = {
    "colesterol total": "total_cholesterol",
    "triglicéridos": "triglycerides",
    "trigliceridos": "triglycerides",
    "creatinina sérica": "serum_creatinine",
    "creatinina serica": "serum_creatinine",
}
EXPERIMENTAL_ML_DISCLAIMER = (
    "Demostración académica experimental basada en CDC NHANES 2021–2023 (EE. UU.). "
    "No constituye diagnóstico de diabetes, predicción de riesgo futuro, decisión clínica "
    "ni probabilidad individual validada en población colombiana."
)

_BUNDLE_LOCK = threading.Lock()
_CACHED_BUNDLE: dict[str, Any] | None = None
_CACHED_BUNDLE_KEY: tuple[str, str] | None = None


def parse_sex_and_fasting_context(context: str | None) -> tuple[str | None, bool]:
    """Extract biological sex ('male'/'female') and verified fasting flag (>= 8 h) from context."""

    if not context or not context.strip():
        return None, False
    normalized = context.strip().lower()
    sex: str | None = None
    if "masculino" in normalized or "male" in normalized:
        sex = "male"
    elif "femenino" in normalized or "female" in normalized:
        sex = "female"
    has_fasting = "ayuno" in normalized or "fasting" in normalized
    return sex, has_fasting


def check_runtime_ml_dependencies(expected_sklearn_version: str | None = None) -> tuple[bool, str]:
    """Verify optional inference dependencies (joblib, scikit-learn, pandas) and version compatibility."""

    missing: list[str] = []
    versions: dict[str, str] = {}
    for pkg in ("joblib", "scikit-learn", "pandas"):
        try:
            versions[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            missing.append(pkg)

    if missing:
        return False, f"Dependencias opcionales de inferencia no instaladas: {', '.join(missing)}."

    if expected_sklearn_version and versions["scikit-learn"] != expected_sklearn_version:
        return (
            False,
            f"Incompatibilidad de versión scikit-learn (instalada {versions['scikit-learn']}, "
            f"esperada {expected_sklearn_version}).",
        )

    return True, f"Dependencias compatibles ({versions})."


class SafeLabMLInferenceAdapter(LabMLInferenceService):
    """Executes Joblib laboratory ML pipelines ONLY when explicitly authorized and hash-verified."""

    NHANES_MIN_ADULT_AGE = 18
    NHANES_MAX_AGE_NO_EXTRAPOLATION = 80

    def __init__(
        self,
        model_path: str = "",
        approved_sha256: str = "",
        approved_for_production: bool = False,
        authorized_for_academic_demo: bool = False,
        expected_sklearn_version: str | None = "1.9.1",
        settings: Settings | None = None,
    ) -> None:
        self._model_path = model_path.strip()
        self._approved_sha256 = approved_sha256.strip()
        self._approved_for_production = approved_for_production
        self._authorized_for_academic_demo = authorized_for_academic_demo
        self._expected_sklearn_version = expected_sklearn_version
        self._settings = settings

    @property
    def _is_execution_authorized(self) -> bool:
        return self._approved_for_production or self._authorized_for_academic_demo

    def _resolve_verified_artifact(self) -> tuple[Path, str] | None:
        if not self._is_execution_authorized:
            return None

        expected_sha = self._approved_sha256
        if not expected_sha and self._settings is not None:
            from app.infrastructure.ml.model_registry import get_active_model_metadata

            meta = get_active_model_metadata(self._settings, "lab-analysis")
            if meta is not None:
                expected_sha = meta.artifact_hash
        if not expected_sha:
            return None

        if self._model_path:
            base_path: Path | None = Path(self._model_path)
            if not base_path.exists():
                base_path = None
        elif self._settings is not None:
            from app.infrastructure.ml.model_registry import resolve_models_directory

            base_path = resolve_models_directory(self._settings, self._model_path)
        else:
            base_path = None
        if base_path is None:
            return None

        candidate = base_path
        if candidate.is_dir():
            matches = sorted(candidate.glob("lab_model_v*.joblib"))
            candidate = matches[-1] if matches else candidate
        if not candidate.is_file():
            return None
        if not verify_artifact_sha256(candidate, expected_sha):
            return None
        return candidate, expected_sha

    def is_available(self) -> bool:
        if self._resolve_verified_artifact() is None:
            return False
        deps_ok, _ = check_runtime_ml_dependencies(self._expected_sklearn_version)
        return deps_ok

    def _load_bundle(self, artifact_path: Path, expected_sha: str) -> dict[str, Any] | None:
        global _CACHED_BUNDLE, _CACHED_BUNDLE_KEY
        cache_key = (str(artifact_path.resolve()), expected_sha.lower())
        with _BUNDLE_LOCK:
            if _CACHED_BUNDLE is not None and _CACHED_BUNDLE_KEY == cache_key:
                return _CACHED_BUNDLE

            deps_ok, _ = check_runtime_ml_dependencies(self._expected_sklearn_version)
            if not deps_ok:
                return None

            import joblib  # lazy import to keep base API lightweight when ML is inactive

            bundle = joblib.load(artifact_path)
            if not isinstance(bundle, dict) or "estimator" not in bundle:
                return None
            num_features = tuple(bundle.get("numeric_features", ()))
            cat_features = tuple(bundle.get("categorical_features", ()))
            if num_features != REQUIRED_NUMERIC_FEATURES or cat_features != ("sex",):
                return None

            _CACHED_BUNDLE = bundle
            _CACHED_BUNDLE_KEY = cache_key
            return bundle

    def _extract_feature_row(
        self,
        test: LabTest,
        inputs: list[LabParameterInput],
        age_years: int,
        sex: str,
    ) -> tuple[dict[str, object] | None, str | None]:
        params_by_id = {p.id: p for p in test.parameters}
        extracted: dict[str, float] = {}

        for item in inputs:
            param = params_by_id.get(item.parameter_id)
            if param is None:
                continue
            feature_key = PARAMETER_NAME_TO_FEATURE.get(param.name.strip().lower())
            if feature_key is None:
                # Deliberately ignores fasting_glucose and any non-predictor parameters
                continue
            expected_unit = REQUIRED_BIOMARKER_UNITS[feature_key]
            if item.unit.strip() != expected_unit:
                return None, f"Unidad incompatible para {param.name} en ML (se requiere {expected_unit})."
            extracted[feature_key] = float(item.value)

        missing = [k for k in REQUIRED_BIOMARKER_UNITS if k not in extracted]
        if missing:
            return None, f"Faltan biomarcadores requeridos para evaluación ML: {', '.join(missing)}."

        return (
            {
                "total_cholesterol": extracted["total_cholesterol"],
                "triglycerides": extracted["triglycerides"],
                "serum_creatinine": extracted["serum_creatinine"],
                "age_years": int(age_years),
                "sex": sex,
            },
            None,
        )

    def evaluate_if_applicable(
        self,
        test: LabTest,
        context: str | None,
        inputs: list[LabParameterInput],
        age_years: int | None,
    ) -> LabMLAssessment | None:
        """Return experimental continuous ML index ONLY when authorized, verified, and strictly in-domain."""

        if (
            (test.code and test.code != "metabolic_renal_lipid")
            or not test.supports_age_context
            or not self._is_execution_authorized
        ):
            return None

        resolved = self._resolve_verified_artifact()
        if resolved is None:
            return None
        artifact, expected_sha = resolved

        if age_years is None:
            return None

        # Never extrapolate NHANES model beyond top-coded 80 years or below 18 years
        if age_years < self.NHANES_MIN_ADULT_AGE or age_years > self.NHANES_MAX_AGE_NO_EXTRAPOLATION:
            return LabMLAssessment(
                status="out_of_domain",
                model_name="sanova_lab_hba1c_pattern_nhanes",
                model_version="1.0.0",
                probability=None,
                calibrated=True,
                threshold=None,
                pattern_label="Fuera del rango etario representado en CDC NHANES (sin extrapolación)",
                summary=(
                    "CDC NHANES agrupa las edades iguales o superiores a 80 años en una categoría "
                    "censurada. Para evitar extrapolaciones indebidas, la demostración experimental de "
                    "Machine Learning no ejecuta inferencia por fuera del rango 18–80 años."
                ),
                limitations=(
                    "Rango etario admitido por el modelo NHANES: 18 a 80 años (80 = categoría censurada ≥ 80).",
                    "Confusión terapéutica observada en colesterol total por uso de estatinas en adultos mayores (NHANES).",
                    "Sin validación externa en población colombiana; las reglas deterministas siguen operando con normalidad.",
                ),
                disclaimer=EXPERIMENTAL_ML_DISCLAIMER,
            )

        sex, has_fasting = parse_sex_and_fasting_context(context)
        if sex is None or not has_fasting:
            return LabMLAssessment(
                status="out_of_domain",
                model_name="sanova_lab_hba1c_pattern_nhanes",
                model_version="1.0.0",
                probability=None,
                calibrated=True,
                threshold=None,
                pattern_label="Contexto clínico no compatible con la cohorte NHANES",
                summary=(
                    "La demostración experimental de Machine Learning requiere contexto de sexo biológico "
                    "adulto y condición de ayuno (≥ 8 h) compatible con la cohorte de entrenamiento."
                ),
                limitations=(
                    "El modelo fue entrenado exclusivamente en adultos en ayuno ≥ 8 h (CDC NHANES 2021–2023).",
                ),
                disclaimer=EXPERIMENTAL_ML_DISCLAIMER,
            )

        feature_row, err_msg = self._extract_feature_row(test, inputs, age_years, sex)
        if err_msg or feature_row is None:
            return None

        try:
            bundle = self._load_bundle(artifact, expected_sha)
            if bundle is None:
                return None

            import pandas as pd

            frame = pd.DataFrame([feature_row], columns=list(EXPECTED_FEATURE_ORDER))
            prob = float(bundle["estimator"].predict_proba(frame)[0, 1])
            prob = max(0.0, min(1.0, prob))

            return LabMLAssessment(
                status="experimental_completed",
                model_name=str(bundle.get("model_name", "sanova_lab_hba1c_pattern_nhanes")),
                model_version=str(bundle.get("model_version", "1.0.0")),
                probability=round(prob, 4),
                calibrated=bool(bundle.get("calibrated_probabilities", True)),
                threshold=None,
                pattern_label="Índice estadístico experimental continuo de asociación con HbA1c ≥ 5.7 %",
                summary=(
                    "Estimación estadística continua generada mediante Logistic Regression calibrada "
                    "(CDC NHANES 2021–2023) a partir de colesterol total, triglicéridos en ayunas, "
                    "creatinina sérica, edad y sexo (excluyendo glucosa en ayunas y HbA1c). Se presenta "
                    "sin clasificación binaria ni bandas clínicas arbitrarias, separada de las reglas deterministas."
                ),
                limitations=(
                    "Limitación por edad: rango 18–80 años (edad domina el peso del modelo, OR 2.33/DE; >80 años bloqueado sin extrapolación y discriminación reducida dentro de bandas estrechas de edad).",
                    "Confusión terapéutica por estatinas: en NHANES el colesterol total presenta asociación inversa aparente (β = -0.349, OR = 0.71) atribuible a tratamiento hipolipemiante no registrado.",
                    "Ausencia de validación externa en población colombiana: entrenado exclusivamente en 2 944 adultos de EE. UU. (AUROC prueba = 0.7500; IC 95 % [0.7104, 0.7893]).",
                    "No representa diagnóstico de diabetes, riesgo futuro ni reemplaza una medición directa de HbA1c.",
                ),
                disclaimer=EXPERIMENTAL_ML_DISCLAIMER,
            )
        except Exception:
            # Fault isolation (RNF-010): ML inference failure must never disrupt deterministic lab rules
            return None
