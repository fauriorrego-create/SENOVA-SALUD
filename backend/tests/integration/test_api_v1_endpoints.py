from datetime import datetime, timezone
from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image

from app.application.use_cases.lab_use_cases import (
    AnalyzeLabResultsUseCase,
    ExtractLabDocumentUseCase,
    GetLabTestDetailUseCase,
    ListLabTestsUseCase,
)
from app.application.use_cases.xray_use_cases import (
    AnalyzeXrayUseCase,
    ListXrayTypesUseCase,
)
from app.domain.entities.lab import LabParameter, LabTest, ReferenceRange
from app.domain.entities.xray import (
    ValidatedXrayImage,
    XrayAnalysisResult,
    XrayFindingResult,
    XrayType,
)
from app.domain.interfaces.lab_interfaces import LabCatalogRepository
from app.domain.interfaces.xray_interfaces import (
    XrayCatalogRepository,
    XrayModelInferenceService,
)
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.documents.lab_document_extractor import (
    InMemoryLabDocumentExtractor,
)
from app.infrastructure.imaging.xray_image_processor import PillowXrayImageProcessor
from app.main import create_app
from app.presentation.dependencies.lab_dependencies import (
    get_analyze_lab_results_use_case,
    get_extract_lab_document_use_case,
    get_lab_test_detail_use_case,
    get_list_lab_tests_use_case,
)
from app.presentation.dependencies.xray_dependencies import (
    get_analyze_xray_use_case,
    get_list_xray_types_use_case,
)


def _build_unconfigured_client() -> TestClient:
    settings = Settings(app_env="development", database_url="", model_path="")
    app = create_app(settings=settings)
    app.dependency_overrides[get_settings] = lambda: settings
    return TestClient(app)


def _sample_png_bytes() -> bytes:
    img = Image.new("L", (128, 128), color=90)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_openapi_publishes_all_six_authorized_v1_endpoints() -> None:
    client = _build_unconfigured_client()
    openapi = client.get("/openapi.json").json()
    paths = set(openapi["paths"].keys())

    expected_paths = {
        "/api/v1/health",
        "/api/v1/xray/types",
        "/api/v1/xray/analyze",
        "/api/v1/lab-results/tests",
        "/api/v1/lab-results/tests/{test_id}",
        "/api/v1/lab-results/analyze",
    }
    assert expected_paths.issubset(paths)


def test_unconfigured_catalog_and_analysis_endpoints_return_controlled_503() -> None:
    client = _build_unconfigured_client()

    for url in (
        "/api/v1/xray/types",
        "/api/v1/lab-results/tests",
        "/api/v1/lab-results/tests/1",
    ):
        resp = client.get(url)
        assert resp.status_code == 503
        body = resp.json()
        assert body["code"] == "SERVICE_UNAVAILABLE"

    # Valid PNG uploaded when model is unavailable -> validated first, then returns honest 503
    xray_resp = client.post(
        "/api/v1/xray/analyze",
        files={"file": ("sample.png", _sample_png_bytes(), "image/png")},
        data={"xray_type_id": "1"},
    )
    assert xray_resp.status_code == 503
    assert xray_resp.json()["code"] == "SERVICE_UNAVAILABLE"

    # Invalid file uploaded -> rejected with 415 BEFORE checking model availability
    bad_file_resp = client.post(
        "/api/v1/xray/analyze",
        files={"file": ("fake.pdf", b"%PDF-1.4", "application/pdf")},
        data={"xray_type_id": "1"},
    )
    assert bad_file_resp.status_code == 415
    assert bad_file_resp.json()["code"] == "UNSUPPORTED_MEDIA_TYPE"

    # Lab analyze when DB is unconfigured -> honest 503
    lab_resp = client.post(
        "/api/v1/lab-results/analyze",
        json={
            "lab_test_id": 1,
            "context": "Adulto",
            "parameters": [{"parameter_id": 1, "value": 80.0, "unit": "mg/dL"}],
        },
    )
    assert lab_resp.status_code == 503


class _StubXrayRepo(XrayCatalogRepository):
    def list_active_types(self) -> list[XrayType]:
        return [XrayType(id=1, name="Estudio técnico", description="Fixture", status="active")]

    def get_type_by_id(self, xray_type_id: int) -> XrayType | None:
        return self.list_active_types()[0] if xray_type_id == 1 else None


class _StubXrayInference(XrayModelInferenceService):
    def is_available(self) -> bool:
        return True

    def predict(self, image: ValidatedXrayImage, xray_type: XrayType) -> XrayAnalysisResult:
        return XrayAnalysisResult(
            xray_type=xray_type.name,
            findings=(
                XrayFindingResult(
                    id="f1",
                    label="Hallazgo de fixture técnico",
                    description="Salida exclusivamente de prueba de contrato.",
                    score=0.42,
                    is_calibrated_probability=False,
                ),
            ),
            summary="Prueba de contrato end-to-end.",
            model_name="stub-test-only",
            model_version="0.0.1-test",
            limitations=("Solo para prueba de contrato.",),
            disclaimer="Resultado orientativo.",
            analyzed_at=datetime.now(timezone.utc),
        )


class _StubLabRepo(LabCatalogRepository):
    def _fixture_test(self) -> LabTest:
        return LabTest(
            id=1,
            name="Prueba técnica de contrato",
            description="Fixture de integración",
            status="active",
            contexts=("Adulto",),
            parameters=(
                LabParameter(
                    id=10,
                    lab_test_id=1,
                    name="Parámetro técnico",
                    unit="mg/dL",
                    allowed_units=("mg/dL",),
                    required=True,
                    allow_negative=False,
                    status="active",
                    reference_ranges=(
                        ReferenceRange(
                            id=1,
                            parameter_id=10,
                            min_value=70.0,
                            max_value=100.0,
                            context="Adulto",
                            source="Fixture técnico",
                            version="v1",
                        ),
                    ),
                ),
            ),
        )

    def list_active_tests(self) -> list[LabTest]:
        return [self._fixture_test()]

    def get_test_detail(self, lab_test_id: int) -> LabTest | None:
        return self._fixture_test() if lab_test_id == 1 else None


def test_end_to_end_contracts_match_frontend_camel_case_schema() -> None:
    app = create_app(Settings(app_env="development", database_url="", model_path=""))
    xray_repo = _StubXrayRepo()
    lab_repo = _StubLabRepo()

    app.dependency_overrides[get_list_xray_types_use_case] = lambda: ListXrayTypesUseCase(xray_repo)
    app.dependency_overrides[get_analyze_xray_use_case] = lambda: AnalyzeXrayUseCase(
        image_processor=PillowXrayImageProcessor(max_upload_size_mb=10),
        catalog_repository=xray_repo,
        inference_service=_StubXrayInference(),
    )
    app.dependency_overrides[get_list_lab_tests_use_case] = lambda: ListLabTestsUseCase(lab_repo)
    app.dependency_overrides[get_lab_test_detail_use_case] = lambda: GetLabTestDetailUseCase(lab_repo)
    app.dependency_overrides[get_analyze_lab_results_use_case] = lambda: AnalyzeLabResultsUseCase(lab_repo)

    client = TestClient(app)

    types_res = client.get("/api/v1/xray/types")
    assert types_res.status_code == 200
    assert types_res.json()[0]["name"] == "Estudio técnico"

    xray_res = client.post(
        "/api/v1/xray/analyze",
        files={"file": ("valid.png", _sample_png_bytes(), "image/png")},
        data={"xray_type_id": "1"},
    )
    assert xray_res.status_code == 200
    xray_body = xray_res.json()
    assert xray_body["xrayType"] == "Estudio técnico"
    assert xray_body["modelVersion"] == "0.0.1-test"
    assert xray_body["findings"][0]["isCalibratedProbability"] is False

    tests_res = client.get("/api/v1/lab-results/tests")
    assert tests_res.status_code == 200
    assert tests_res.json()[0]["id"] == 1

    detail_res = client.get("/api/v1/lab-results/tests/1")
    assert detail_res.status_code == 200
    detail_body = detail_res.json()
    assert detail_body["parameters"][0]["allowedUnits"] == ["mg/dL"]
    assert detail_body["parameters"][0]["referenceRanges"][0]["minValue"] == 70.0

    lab_res = client.post(
        "/api/v1/lab-results/analyze",
        json={
            "lab_test_id": 1,
            "context": "Adulto",
            "parameters": [{"parameter_id": 10, "value": 88.5, "unit": "mg/dL"}],
        },
    )
    assert lab_res.status_code == 200
    lab_body = lab_res.json()
    assert lab_body["testName"] == "Prueba técnica de contrato"
    assert lab_body["parameters"][0]["classification"] == "normal"
    assert lab_body["parameters"][0]["enteredValue"] == 88.5


def test_xray_validate_and_lab_extract_endpoints_enforce_domain_rules() -> None:
    from pathlib import Path

    app = create_app(Settings(app_env="development", database_url="", model_path=""))

    class _RealisticLabRepo(LabCatalogRepository):
        def _test(self) -> LabTest:
            return LabTest(
                id=2,
                name="Perfil metabólico, renal y lipídico",
                description="Fixture",
                status="active",
                contexts=("Adulto masculino (ayuno ≥ 8 h)", "Adulto femenino (ayuno ≥ 8 h)"),
                code="metabolic_renal_lipid",
                supports_age_context=True,
                parameters=(
                    LabParameter(
                        id=10,
                        lab_test_id=2,
                        name="Glucosa en ayunas",
                        unit="mg/dL",
                        allowed_units=("mg/dL",),
                        required=True,
                        allow_negative=False,
                        status="active",
                        reference_ranges=(
                            ReferenceRange(1, 10, 70.0, 99.0, "Adulto masculino (ayuno ≥ 8 h)", "ADA", "v1"),
                        ),
                    ),
                    LabParameter(
                        id=11,
                        lab_test_id=2,
                        name="Colesterol total",
                        unit="mg/dL",
                        allowed_units=("mg/dL",),
                        required=True,
                        allow_negative=False,
                        status="active",
                        reference_ranges=(
                            ReferenceRange(2, 11, None, 200.0, "Adulto masculino (ayuno ≥ 8 h)", "ATP III", "v1"),
                        ),
                    ),
                ),
            )

        def list_active_tests(self) -> list[LabTest]:
            return [self._test()]

        def get_test_detail(self, lab_test_id: int) -> LabTest | None:
            return self._test() if lab_test_id == 2 else None

    app.dependency_overrides[get_extract_lab_document_use_case] = lambda: ExtractLabDocumentUseCase(
        catalog_repository=_RealisticLabRepo(),
        text_extractor=InMemoryLabDocumentExtractor(max_upload_size_mb=10),
    )

    client = TestClient(app)

    # 1. X-ray validate rejects non-chest solid gray image cleanly with valid=False & NOT_A_CHEST_XRAY
    bad_xray = client.post(
        "/api/v1/xray/validate",
        files={"file": ("paisaje.png", _sample_png_bytes(), "image/png")},
    )
    assert bad_xray.status_code == 200
    assert bad_xray.json()["valid"] is False
    assert bad_xray.json()["code"] == "NOT_A_CHEST_XRAY"

    # 2. X-ray validate accepts real frontal chest radiograph
    demo_xray = Path(__file__).resolve().parents[3] / "frontend" / "public" / "demo-xrays" / "sample_chest_xray_01.png"
    if demo_xray.is_file():
        ok_xray = client.post(
            "/api/v1/xray/validate",
            files={"file": (demo_xray.name, demo_xray.read_bytes(), "image/png")},
        )
        assert ok_xray.status_code == 200
        assert ok_xray.json()["valid"] is True

    # 3. Lab extract parses uploaded TXT report into camelCase auto-fill contract
    report_bytes = (
        "Edad: 48 años  Sexo: Masculino  Ayuno\n"
        "Glucosa en ayunas: 94 mg/dL\n"
        "Colesterol total: 212 mg/dL\n"
    ).encode("utf-8")
    ext_res = client.post(
        "/api/v1/lab-results/extract",
        files={"file": ("laboratorio.txt", report_bytes, "text/plain")},
    )
    assert ext_res.status_code == 200
    ext_body = ext_res.json()
    assert ext_body["detectedTestId"] == 2
    assert ext_body["detectedAgeValue"] == 48
    assert ext_body["detectedContext"] == "Adulto masculino (ayuno ≥ 8 h)"
    assert len(ext_body["extractedParameters"]) == 2
