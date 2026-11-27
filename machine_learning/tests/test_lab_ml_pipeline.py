import ast
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest

from machine_learning.evaluation.evaluate_xray_model import (
    compute_roc_curves,
    evaluate_multilabel_predictions,
    select_validation_thresholds,
)
from machine_learning.training.lab_ml_pipeline import (
    LabMLConfig,
    benchmark_and_select_lab_model,
    export_lab_pipeline_with_manifest,
    validate_no_target_leakage,
)
from machine_learning.training.xray_preprocessing import CANONICAL_FINDING_CODES


def _build_synthetic_lab_dataframe(n_rows: int = 180, seed: int = 42) -> pd.DataFrame:
    """Tiny synthetic numeric fixture strictly for verifying pipeline mechanics (never clinical claims)."""

    rng = np.random.default_rng(seed)
    chol = rng.normal(195.0, 35.0, size=n_rows)
    trig = rng.normal(145.0, 50.0, size=n_rows)
    creat = rng.normal(0.95, 0.22, size=n_rows)
    sex = rng.choice(["male", "female"], size=n_rows)

    # Inject realistic missing values to verify train-only imputation
    trig[rng.choice(n_rows, size=10, replace=False)] = np.nan
    creat[rng.choice(n_rows, size=8, replace=False)] = np.nan

    latent = 0.025 * (np.nan_to_num(trig, nan=145.0) - 140.0) + 0.015 * (chol - 190.0) + rng.normal(0, 0.8, size=n_rows)
    target = (latent > 0.35).astype(int)

    return pd.DataFrame(
        {
            "total_cholesterol": chol,
            "triglycerides": trig,
            "serum_creatinine": creat,
            "sex": sex,
            "glycemic_alteration_hba1c": target,
        }
    )


def test_lab_ml_pipeline_blocks_direct_target_leakage_columns() -> None:
    with pytest.raises(ValueError, match="fuga directa"):
        validate_no_target_leakage(["total_cholesterol", "LBXGH", "triglycerides"])

    with pytest.raises(ValueError, match="fuga directa"):
        validate_no_target_leakage(["total_cholesterol", "hba1c"])


def test_lab_ml_benchmark_compares_three_algorithms_and_exports_joblib_with_sha256(
    tmp_path: Path,
) -> None:
    df = _build_synthetic_lab_dataframe()
    result = benchmark_and_select_lab_model(
        df=df,
        numeric_features=["total_cholesterol", "triglycerides", "serum_creatinine"],
        categorical_features=["sex"],
        target_column="glycemic_alteration_hba1c",
        config=LabMLConfig(model_version="0.0.1-test", cv_splits=3, random_state=42),
    )

    assert set(result["cv_comparison"].keys()) == {
        "logistic_regression",
        "random_forest",
        "hist_gradient_boosting",
    }
    assert result["selected_algorithm"] in result["cv_comparison"]
    assert result["is_calibrated"] is True
    assert result["independent_test_metrics"]["auroc"] is not None
    assert 0.0 <= result["independent_test_metrics"]["brier_score"] <= 1.0

    artifact_path, manifest_path, digest = export_lab_pipeline_with_manifest(
        benchmark_result=result,
        output_dir=tmp_path,
        dataset_info={"name": "synthetic-unit-test-only"},
    )
    assert artifact_path.exists()
    assert manifest_path.exists()
    assert len(digest) == 64

    loaded = joblib.load(artifact_path)
    sample = df[["total_cholesterol", "triglycerides", "serum_creatinine", "sex"]].head(3)
    probs = loaded["estimator"].predict_proba(sample)[:, 1]
    assert probs.shape == (3,)
    assert np.all((probs >= 0.0) & (probs <= 1.0))

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["artifact_sha256"] == digest
    assert manifest["storage_object_path"] == "lab/v0.0.1-test/lab_model_v0.0.1-test.joblib"
    assert manifest["artifact_size_bytes"] < 50 * 1024 * 1024


def test_xray_validation_threshold_tuning_and_roc_curves() -> None:
    y_val = np.array(
        [
            [1, 0, 1, 0],
            [0, 1, 0, 1],
            [1, 0, 0, 0],
            [0, 0, 1, 1],
            [0, 1, 0, 0],
            [0, 0, 0, 1],
        ],
        dtype=int,
    )
    y_scores = np.array(
        [
            [0.72, 0.12, 0.65, 0.20],
            [0.18, 0.78, 0.14, 0.81],
            [0.64, 0.25, 0.28, 0.10],
            [0.21, 0.16, 0.71, 0.74],
            [0.12, 0.69, 0.19, 0.15],
            [0.25, 0.11, 0.15, 0.88],
        ],
        dtype=float,
    )
    thresholds = select_validation_thresholds(y_val, y_scores, CANONICAL_FINDING_CODES)
    assert set(thresholds.keys()) == set(CANONICAL_FINDING_CODES)
    metrics = evaluate_multilabel_predictions(y_val, y_scores, CANONICAL_FINDING_CODES, threshold=thresholds)
    assert metrics["auroc_macro"] == 1.0
    assert metrics["f1_macro"] == 1.0

    curves = compute_roc_curves(y_val, y_scores, CANONICAL_FINDING_CODES)
    assert set(curves.keys()) == set(CANONICAL_FINDING_CODES)
    for code in CANONICAL_FINDING_CODES:
        assert curves[code]["auroc"] == 1.0
        assert len(curves[code]["fpr"]) >= 2


def test_colab_notebook_has_all_14_sections_and_valid_python_syntax() -> None:
    notebook_path = (
        Path(__file__).resolve().parents[1] / "notebooks" / "xray_densenet121_colab.ipynb"
    )
    nb = json.loads(notebook_path.read_text(encoding="utf-8"))
    markdown_text = "\n".join(
        "".join(cell["source"]) for cell in nb["cells"] if cell["cell_type"] == "markdown"
    )
    expected_headings = [
        "## 1. Verificación del entorno y GPU",
        "## 2. Instalación de dependencias",
        "## 3. Obtención autorizada del dataset",
        "## 4. Verificación de archivos y etiquetas",
        "## 5. Exploración de datos",
        "## 6. Limpieza y preprocesamiento",
        "## 7. División por paciente",
        "## 8. Configuración de DenseNet-121",
        "## 9. Entrenamiento",
        "## 10. Validación",
        "## 11. Evaluación independiente",
        "## 12. Generación de gráficas y métricas",
        "## 13. Exportación del modelo",
        "## 14. Generación del manifiesto y SHA-256",
    ]
    for heading in expected_headings:
        assert heading in markdown_text, f"Falta la sección obligatoria en notebook: {heading}"

    code_cells = [cell for cell in nb["cells"] if cell["cell_type"] == "code"]
    assert len(code_cells) == 14
    for idx, cell in enumerate(code_cells, start=1):
        source = "".join(cell["source"])
        ast.parse(source, filename=f"colab_cell_{idx}.py")


def test_real_candidate_joblib_loads_safely_in_backend_adapter_under_python_314() -> None:
    import sys

    repo_root = Path(__file__).resolve().parents[2]
    artifact = repo_root / "machine_learning" / "models" / "lab_model_v1.0.0.joblib"
    manifest_path = repo_root / "docs" / "models" / "lab_model_v1.0.0_manifest.json"
    if not artifact.is_file() or not manifest_path.is_file():
        pytest.skip("Candidate artifact not present in environment")

    backend_dir = str(repo_root / "backend")
    if backend_dir not in sys.path:
        sys.path.insert(0, backend_dir)

    from app.domain.entities.lab import LabParameter, LabParameterInput, LabTest
    from app.infrastructure.ml.lab_inference_adapter import SafeLabMLInferenceAdapter

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["approved_for_production"] is False

    # Test-only controlled evaluation with explicit flag (production keeps approved_for_production=False)
    adapter = SafeLabMLInferenceAdapter(
        model_path=str(artifact),
        approved_sha256=manifest["artifact"]["sha256"],
        approved_for_production=True,
        expected_sklearn_version=manifest["runtime_environment"]["scikit_learn"],
    )
    assert adapter.is_available() is True

    test_def = LabTest(
        id=2,
        name="Perfil metabólico, renal y lipídico (adultos)",
        description="Prueba de inferencia controlada",
        status="active",
        contexts=("Adulto masculino (ayuno ≥ 8 h)", "Adulto femenino (ayuno ≥ 8 h)"),
        code="metabolic_renal_lipid",
        supports_age_context=True,
        parameters=(
            LabParameter(6, 2, "Glucosa en ayunas", "mg/dL", ("mg/dL",), True, False, "active", ()),
            LabParameter(7, 2, "Colesterol total", "mg/dL", ("mg/dL",), True, False, "active", ()),
            LabParameter(8, 2, "Triglicéridos", "mg/dL", ("mg/dL",), True, False, "active", ()),
            LabParameter(9, 2, "Creatinina sérica", "mg/dL", ("mg/dL",), True, False, "active", ()),
        ),
    )
    sample_inputs = [
        LabParameterInput(6, 95.0, "mg/dL"),
        LabParameterInput(7, 190.0, "mg/dL"),
        LabParameterInput(8, 130.0, "mg/dL"),
        LabParameterInput(9, 0.95, "mg/dL"),
    ]
    res = adapter.evaluate_if_applicable(
        test=test_def,
        context="Adulto masculino (ayuno ≥ 8 h)",
        inputs=sample_inputs,
        age_years=52,
    )
    assert res is not None
    assert res.status == "experimental_completed"
    assert res.probability is not None and 0.0 <= res.probability <= 1.0
    assert res.threshold is None  # No arbitrary clinical bands
    assert "no constituye diagnóstico" in res.disclaimer.lower()

    # Verify changing fasting_glucose alone does NOT change ML output (zero glycemic leakage)
    sample_inputs_high_glu = [
        LabParameterInput(6, 250.0, "mg/dL"),
        LabParameterInput(7, 190.0, "mg/dL"),
        LabParameterInput(8, 130.0, "mg/dL"),
        LabParameterInput(9, 0.95, "mg/dL"),
    ]
    res_high_glu = adapter.evaluate_if_applicable(
        test=test_def,
        context="Adulto masculino (ayuno ≥ 8 h)",
        inputs=sample_inputs_high_glu,
        age_years=52,
    )
    assert res_high_glu is not None
    assert res_high_glu.probability == res.probability
