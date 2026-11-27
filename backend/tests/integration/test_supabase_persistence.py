from pathlib import Path
import time

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import inspect, text

from app.infrastructure.config.settings import Settings
from app.infrastructure.database.session import create_db_engine
from app.main import create_app

REPO_ROOT = Path(__file__).resolve().parents[3]
DEMO_XRAY_SAMPLE = REPO_ROOT / "frontend" / "public" / "demo-xrays" / "sample_chest_xray_01.png"


def _has_supabase_env() -> bool:
    return bool(Settings().database_url.strip())


@pytest.mark.skipif(not _has_supabase_env(), reason="backend/.env DATABASE_URL not configured")
def test_supabase_live_schema_rls_models_and_end_to_end_inference() -> None:
    settings = Settings()
    engine = create_db_engine(settings)
    try:
        insp = inspect(engine)
        tables = set(insp.get_table_names(schema="public"))
        expected = {
            "modules",
            "xray_types",
            "xray_findings",
            "lab_tests",
            "lab_parameters",
            "reference_ranges",
            "ai_models",
            "model_metrics",
            "technical_events",
            "alembic_version",
        }
        assert expected.issubset(tables)

        with engine.connect() as conn:
            rls_states = dict(
                conn.execute(
                    text(
                        "SELECT tablename, rowsecurity FROM pg_tables "
                        "WHERE schemaname = 'public'"
                    )
                ).all()
            )
            for tbl in expected:
                assert rls_states.get(tbl) is True, f"RLS not enabled on {tbl}"

            # Verify registered AI models and differentiated metric splits (pub_* vs own_*)
            registered_models = conn.execute(
                text(
                    "SELECT m.code, a.name, a.version, a.status, length(a.artifact_hash) "
                    "FROM ai_models a JOIN modules m ON m.id = a.module_id"
                )
            ).all()
            models_by_mod = {row[0]: row for row in registered_models}
            assert "xray-analysis" in models_by_mod
            assert "lab-analysis" in models_by_mod
            assert models_by_mod["xray-analysis"][1] == "torchxrayvision-densenet121-res224-all"
            assert models_by_mod["xray-analysis"][3] == "active"
            assert models_by_mod["xray-analysis"][4] == 64
            assert models_by_mod["lab-analysis"][1] == "sanova_lab_hba1c_pattern_nhanes"
            assert models_by_mod["lab-analysis"][3] == "active"
            assert models_by_mod["lab-analysis"][4] == 64

            metric_splits = {
                row[0]
                for row in conn.execute(text("SELECT DISTINCT split_name FROM model_metrics")).all()
            }
            assert "pub_nih_cohen2020" in metric_splits
            assert "own_nhanes_test" in metric_splits

        from app.infrastructure.ml.storage_setup import audit_private_models_bucket

        bucket_audit = audit_private_models_bucket(engine)
        assert bucket_audit.is_secure_private_bucket is True
        assert bucket_audit.bucket_id == "sanova-models"
        assert bucket_audit.is_public is False
        assert bucket_audit.file_size_limit == 50 * 1024 * 1024
        assert bucket_audit.public_or_client_policies == ()
    finally:
        engine.dispose()

    app = create_app(settings=settings)
    client = TestClient(app)

    # 1. Health reports all 5 subsystems accurately when DB + SHA-256-verified models are active
    health_res = client.get("/api/v1/health")
    assert health_res.status_code == 200
    health = health_res.json()
    assert health["api"]["status"] == "operational"
    assert health["database"]["status"] == "operational"
    assert health["labRules"]["status"] == "operational"
    assert health["models"]["lab"]["status"] == "operational"
    assert health["models"]["xray"]["status"] == "operational"
    assert health["status"] == "operational"

    # 2. X-ray types catalog loaded from Supabase (4 types: PA, AP, pediatric, neonatal)
    xray_types_res = client.get("/api/v1/xray/types")
    assert xray_types_res.status_code == 200
    xray_types = xray_types_res.json()
    assert len(xray_types) == 4
    assert any("PA" in t["name"] and t["automatedAnalysisAvailable"] is True for t in xray_types)
    assert any("AP" in t["name"] and t["automatedAnalysisAvailable"] is True for t in xray_types)
    pediatric_xray = next(t for t in xray_types if t["code"] == "chest_pediatric")
    neonatal_xray = next(t for t in xray_types if t["code"] == "chest_neonatal")
    assert pediatric_xray["automatedAnalysisAvailable"] is False
    assert neonatal_xray["automatedAnalysisAvailable"] is False

    # 2b. Real pretrained DenseNet-121 E2E X-ray inference on adult/older-adult PA chest X-ray
    assert DEMO_XRAY_SAMPLE.is_file(), f"Missing demo sample X-ray at {DEMO_XRAY_SAMPLE}"
    pa_type = next(t for t in xray_types if t["code"] == "chest_pa")
    t0_xray = time.perf_counter()
    xray_res = client.post(
        "/api/v1/xray/analyze",
        files={"file": (DEMO_XRAY_SAMPLE.name, DEMO_XRAY_SAMPLE.read_bytes(), "image/png")},
        data={"xray_type_id": str(pa_type["id"]), "age_value": "68", "age_unit": "years"},
    )
    xray_elapsed_s = time.perf_counter() - t0_xray
    assert xray_res.status_code == 200
    assert xray_elapsed_s < 15.0
    xray_body = xray_res.json()
    assert xray_body["modelName"] == "torchxrayvision-densenet121-res224-all"
    assert xray_body["modelVersion"] == "1.0.0"
    assert xray_body["populationGroup"] == "older_adult"
    assert len(xray_body["findings"]) == 4
    finding_ids = {f["id"] for f in xray_body["findings"]}
    assert finding_ids == {"pneumonia", "pneumothorax", "cardiomegaly", "pleural_effusion"}
    for f in xray_body["findings"]:
        assert 0.0 <= f["score"] <= 1.0
        assert f["isCalibratedProbability"] is False
    assert "orientativo" in xray_body["disclaimer"].lower()
    assert len(xray_body["limitations"]) >= 3

    # 2c. Pediatric/neonatal X-ray types and ages < 18 are safely refused for automated DL inference (HTTP 503)
    ped_refused = client.post(
        "/api/v1/xray/analyze",
        files={"file": (DEMO_XRAY_SAMPLE.name, DEMO_XRAY_SAMPLE.read_bytes(), "image/png")},
        data={"xray_type_id": str(pediatric_xray["id"]), "age_value": "7", "age_unit": "years"},
    )
    assert ped_refused.status_code == 503
    age_mismatch_refused = client.post(
        "/api/v1/xray/analyze",
        files={"file": (DEMO_XRAY_SAMPLE.name, DEMO_XRAY_SAMPLE.read_bytes(), "image/png")},
        data={"xray_type_id": str(pa_type["id"]), "age_value": "10", "age_unit": "days"},
    )
    assert age_mismatch_refused.status_code == 503

    # 3. Lab tests catalog loaded from Supabase (2 approved groups, multi-population contexts)
    lab_tests_res = client.get("/api/v1/lab-results/tests")
    assert lab_tests_res.status_code == 200
    lab_tests = lab_tests_res.json()
    assert len(lab_tests) == 2

    cbc_test = next(t for t in lab_tests if "hemograma" in t["name"].lower())
    cbc_detail = client.get(f"/api/v1/lab-results/tests/{cbc_test['id']}").json()
    assert cbc_detail["supportsAgeContext"] is True
    assert cbc_detail["ageMin"] == 0
    assert len(cbc_detail["contexts"]) == 9

    metabolic_test = next(t for t in lab_tests if "metab" in t["name"].lower())
    detail_res = client.get(f"/api/v1/lab-results/tests/{metabolic_test['id']}")
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert detail["supportsAgeContext"] is True
    assert detail["ageMin"] == 0
    assert detail["ageMax"] == 110
    assert detail["ageMlMin"] == 18
    assert detail["ageMlMaxUncensored"] == 80
    assert len(detail["parameters"]) == 4
    assert len(detail["contexts"]) == 8

    adult_male_ctx = next(c for c in detail["contexts"] if c == "Adulto masculino (ayuno ≥ 8 h)")
    newborn_ctx = next(c for c in detail["contexts"] if "recién nacido" in c.lower())
    child_ctx = next(c for c in detail["contexts"] if "niño" in c.lower())

    # 4. Real deterministic rules evaluation against verified Supabase ranges (default: ML stays None)
    params_by_name = {p["name"]: p for p in detail["parameters"]}
    analyze_res = client.post(
        "/api/v1/lab-results/analyze",
        json={
            "lab_test_id": metabolic_test["id"],
            "context": adult_male_ctx,
            "parameters": [
                {"parameter_id": params_by_name["Glucosa en ayunas"]["id"], "value": 92.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Colesterol total"]["id"], "value": 225.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Triglicéridos"]["id"], "value": 130.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Creatinina sérica"]["id"], "value": 0.95, "unit": "mg/dL"},
            ],
        },
    )
    assert analyze_res.status_code == 200
    body = analyze_res.json()
    assert body["methodVersion"] == "deterministic-rules-v1"
    assert body["mlAssessment"] is None
    classifications = {p["parameterName"]: p["classification"] for p in body["parameters"]}
    assert classifications["Glucosa en ayunas"] == "normal"
    assert classifications["Colesterol total"] == "high"
    assert classifications["Triglicéridos"] == "normal"
    assert classifications["Creatinina sérica"] == "normal"

    # 4b. Multi-population checks: newborn omits unverified fasting lipids/glucose (indeterminate) while evaluating creatinine
    newborn_res = client.post(
        "/api/v1/lab-results/analyze",
        json={
            "lab_test_id": metabolic_test["id"],
            "context": newborn_ctx,
            "age_value": 10,
            "age_unit": "days",
            "include_experimental_ml_demo": True,
            "parameters": [
                {"parameter_id": params_by_name["Glucosa en ayunas"]["id"], "value": 65.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Colesterol total"]["id"], "value": 110.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Triglicéridos"]["id"], "value": 70.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Creatinina sérica"]["id"], "value": 0.65, "unit": "mg/dL"},
            ],
        },
    )
    assert newborn_res.status_code == 200
    nb_body = newborn_res.json()
    assert nb_body["populationGroup"] == "newborn"
    nb_class = {p["parameterName"]: p["classification"] for p in nb_body["parameters"]}
    assert nb_class["Creatinina sérica"] == "normal"
    assert nb_class["Glucosa en ayunas"] == "indeterminate"
    assert nb_class["Colesterol total"] == "indeterminate"
    assert nb_body["mlAssessment"]["status"] == "out_of_domain"
    assert nb_body["mlAssessment"]["probability"] is None

    # 4c. Child metabolic panel uses NHLBI pediatric lipid cutoffs (<170 TC, <75 TG) and blocks NHANES ML (<18)
    child_res = client.post(
        "/api/v1/lab-results/analyze",
        json={
            "lab_test_id": metabolic_test["id"],
            "context": child_ctx,
            "age_value": 8,
            "age_unit": "years",
            "include_experimental_ml_demo": True,
            "parameters": [
                {"parameter_id": params_by_name["Glucosa en ayunas"]["id"], "value": 88.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Colesterol total"]["id"], "value": 175.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Triglicéridos"]["id"], "value": 82.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Creatinina sérica"]["id"], "value": 0.5, "unit": "mg/dL"},
            ],
        },
    )
    assert child_res.status_code == 200
    ch_body = child_res.json()
    assert ch_body["populationGroup"] == "child"
    ch_class = {p["parameterName"]: p["classification"] for p in ch_body["parameters"]}
    assert ch_class["Colesterol total"] == "high"
    assert ch_class["Triglicéridos"] == "high"
    assert ch_class["Creatinina sérica"] == "normal"
    assert ch_body["mlAssessment"]["status"] == "out_of_domain"

    # 5. Exact threshold boundaries & invalid context rejection on live Supabase catalog
    boundary_res = client.post(
        "/api/v1/lab-results/analyze",
        json={
            "lab_test_id": metabolic_test["id"],
            "context": adult_male_ctx,
            "parameters": [
                {"parameter_id": params_by_name["Glucosa en ayunas"]["id"], "value": 99.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Colesterol total"]["id"], "value": 200.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Triglicéridos"]["id"], "value": 150.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Creatinina sérica"]["id"], "value": 1.3, "unit": "mg/dL"},
            ],
        },
    )
    assert boundary_res.status_code == 200
    b_class = {p["parameterName"]: p["classification"] for p in boundary_res.json()["parameters"]}
    assert b_class["Glucosa en ayunas"] == "normal"
    assert b_class["Colesterol total"] == "high"
    assert b_class["Triglicéridos"] == "high"
    assert b_class["Creatinina sérica"] == "normal"

    bad_ctx_res = client.post(
        "/api/v1/lab-results/analyze",
        json={
            "lab_test_id": metabolic_test["id"],
            "context": "Contexto inexistente",
            "parameters": [
                {"parameter_id": params_by_name["Glucosa en ayunas"]["id"], "value": 90.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Colesterol total"]["id"], "value": 180.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Triglicéridos"]["id"], "value": 120.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Creatinina sérica"]["id"], "value": 1.0, "unit": "mg/dL"},
            ],
        },
    )
    assert bad_ctx_res.status_code == 422

    # 6. Normal user submission with age=85 keeps mlAssessment=None (rules only)
    valid_age_res = client.post(
        "/api/v1/lab-results/analyze",
        json={
            "lab_test_id": metabolic_test["id"],
            "context": adult_male_ctx,
            "age_years": 85,
            "parameters": [
                {"parameter_id": params_by_name["Glucosa en ayunas"]["id"], "value": 92.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Colesterol total"]["id"], "value": 185.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Triglicéridos"]["id"], "value": 120.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Creatinina sérica"]["id"], "value": 1.0, "unit": "mg/dL"},
            ],
        },
    )
    assert valid_age_res.status_code == 200
    valid_age_body = valid_age_res.json()
    assert valid_age_body["mlAssessment"] is None
    assert any("80 años" in lim for lim in valid_age_body["limitations"])

    # 7. Controlled academic ML demonstration (explicit opt-in) executes real calibrated NHANES model
    demo_payload = {
        "lab_test_id": metabolic_test["id"],
        "context": adult_male_ctx,
        "age_years": 54,
        "include_experimental_ml_demo": True,
        "parameters": [
            {"parameter_id": params_by_name["Glucosa en ayunas"]["id"], "value": 98.0, "unit": "mg/dL"},
            {"parameter_id": params_by_name["Colesterol total"]["id"], "value": 215.0, "unit": "mg/dL"},
            {"parameter_id": params_by_name["Triglicéridos"]["id"], "value": 210.0, "unit": "mg/dL"},
            {"parameter_id": params_by_name["Creatinina sérica"]["id"], "value": 1.05, "unit": "mg/dL"},
        ],
    }
    demo_in_domain_res = client.post("/api/v1/lab-results/analyze", json=demo_payload)
    assert demo_in_domain_res.status_code == 200

    t0_lab_warm = time.perf_counter()
    demo_warm_res = client.post("/api/v1/lab-results/analyze", json=demo_payload)
    lab_warm_elapsed_s = time.perf_counter() - t0_lab_warm
    assert demo_warm_res.status_code == 200
    assert lab_warm_elapsed_s < 3.0
    demo_body = demo_warm_res.json()
    assert demo_body["mlAssessment"] is not None
    assert demo_body["mlAssessment"]["status"] == "experimental_completed"
    assert demo_body["mlAssessment"]["modelName"] == "sanova_lab_hba1c_pattern_nhanes"
    assert demo_body["mlAssessment"]["threshold"] is None
    assert 0.0 <= demo_body["mlAssessment"]["probability"] <= 1.0
    assert any("estatinas" in lim.lower() for lim in demo_body["mlAssessment"]["limitations"])
    assert any("colombiana" in lim.lower() for lim in demo_body["mlAssessment"]["limitations"])

    # 8. Controlled academic ML demo blocks extrapolation for age > 80
    demo_over80_res = client.post(
        "/api/v1/lab-results/analyze",
        json={
            "lab_test_id": metabolic_test["id"],
            "context": adult_male_ctx,
            "age_years": 85,
            "include_experimental_ml_demo": True,
            "parameters": [
                {"parameter_id": params_by_name["Glucosa en ayunas"]["id"], "value": 92.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Colesterol total"]["id"], "value": 185.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Triglicéridos"]["id"], "value": 120.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Creatinina sérica"]["id"], "value": 1.0, "unit": "mg/dL"},
            ],
        },
    )
    assert demo_over80_res.status_code == 200
    over80_ml = demo_over80_res.json()["mlAssessment"]
    assert over80_ml is not None
    assert over80_ml["status"] == "out_of_domain"
    assert over80_ml["probability"] is None

    # 9. Adult context with legacy underage age_years=15 is still rejected with 422
    underage_res = client.post(
        "/api/v1/lab-results/analyze",
        json={
            "lab_test_id": metabolic_test["id"],
            "context": adult_male_ctx,
            "age_years": 15,
            "parameters": [
                {"parameter_id": params_by_name["Glucosa en ayunas"]["id"], "value": 92.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Colesterol total"]["id"], "value": 185.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Triglicéridos"]["id"], "value": 120.0, "unit": "mg/dL"},
                {"parameter_id": params_by_name["Creatinina sérica"]["id"], "value": 1.0, "unit": "mg/dL"},
            ],
        },
    )
    assert underage_res.status_code == 422
