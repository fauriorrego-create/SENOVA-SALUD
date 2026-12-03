from io import BytesIO
from pathlib import Path

from PIL import Image
import pytest

from app.domain.entities.lab import (
    LabParameter,
    LabParameterInput,
    LabTest,
    LabValueClassification,
    ReferenceRange,
)
from app.domain.entities.xray import XrayImagePayload
from app.domain.exceptions.domain_exceptions import (
    InvalidInputError,
    PayloadTooLargeError,
    UnsupportedMediaError,
)
from app.domain.services.lab_rules import evaluate_lab_results
from app.infrastructure.imaging.xray_image_processor import PillowXrayImageProcessor
from app.infrastructure.ml.sha256_verifier import (
    compute_file_sha256,
    verify_artifact_sha256,
)


def _make_png_bytes(width: int = 128, height: int = 128) -> bytes:
    img = Image.new("L", (width, height), color=120)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_pillow_image_processor_validates_and_sanitizes_valid_png() -> None:
    processor = PillowXrayImageProcessor(max_upload_size_mb=10)
    raw = _make_png_bytes(256, 256)
    result = processor.validate_and_sanitize(
        XrayImagePayload(
            filename="chest.png",
            content_type="image/png",
            size_bytes=len(raw),
            raw_bytes=raw,
        )
    )
    assert result.width == 256
    assert result.height == 256
    assert result.format_name == "PNG"
    assert len(result.sanitized_bytes) > 0


def test_pillow_image_processor_accepts_jpg_mime_aliases_and_empty_mime_for_valid_jpeg() -> None:
    processor = PillowXrayImageProcessor(max_upload_size_mb=10)
    img = Image.new("L", (192, 192), color=140)
    buf = BytesIO()
    img.save(buf, format="JPEG")
    jpg_bytes = buf.getvalue()

    for content_type in ("image/jpg", "image/pjpeg", ""):
        res = processor.validate_and_sanitize(
            XrayImagePayload(
                filename="thorax_pa.jpg",
                content_type=content_type,
                size_bytes=len(jpg_bytes),
                raw_bytes=jpg_bytes,
            )
        )
        assert res.format_name == "JPEG"
        assert res.width == 192
        assert res.height == 192


def test_pillow_image_processor_rejects_disguised_malicious_payload() -> None:
    processor = PillowXrayImageProcessor(max_upload_size_mb=10)
    fake_bytes = b"%PDF-1.7 fake disguised as png"
    with pytest.raises(UnsupportedMediaError):
        processor.validate_and_sanitize(
            XrayImagePayload(
                filename="malicious.png",
                content_type="image/png",
                size_bytes=len(fake_bytes),
                raw_bytes=fake_bytes,
            )
        )


def test_pillow_image_processor_rejects_oversized_and_too_small_images() -> None:
    processor = PillowXrayImageProcessor(max_upload_size_mb=1)
    with pytest.raises(PayloadTooLargeError):
        processor.validate_and_sanitize(
            XrayImagePayload(
                filename="huge.png",
                content_type="image/png",
                size_bytes=2 * 1024 * 1024,
                raw_bytes=b"\x89PNG\r\n\x1a\n" + b"\x00" * 100,
            )
        )

    tiny = _make_png_bytes(16, 16)
    with pytest.raises(InvalidInputError):
        processor.validate_and_sanitize(
            XrayImagePayload(
                filename="tiny.png",
                content_type="image/png",
                size_bytes=len(tiny),
                raw_bytes=tiny,
            )
        )


def test_sha256_verifier_validates_and_rejects_tampered_artifact(tmp_path: Path) -> None:
    artifact = tmp_path / "model_fixture.bin"
    artifact.write_bytes(b"sanova-technical-fixture")
    digest = compute_file_sha256(artifact)

    assert verify_artifact_sha256(artifact, digest) is True
    assert verify_artifact_sha256(artifact, "0" * 64) is False


def test_lab_domain_rules_evaluate_intervals_and_respect_rn010_and_cp011() -> None:
    synthetic_test = LabTest(
        id=1,
        name="Prueba técnica sintética",
        description="Fixture exclusivamente unitario",
        status="active",
        contexts=("Adulto",),
        parameters=(
            LabParameter(
                id=10,
                lab_test_id=1,
                name="Parámetro sintético A",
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
                        source="Fixture unitario",
                        version="v1",
                    ),
                ),
            ),
        ),
    )

    # RN-010: out-of-range value is accepted and classified orientatively as HIGH
    high_result = evaluate_lab_results(
        test=synthetic_test,
        context="Adulto",
        inputs=[LabParameterInput(parameter_id=10, value=185.0, unit="mg/dL")],
    )
    assert high_result.parameters[0].classification == LabValueClassification.HIGH
    assert "orientativos" in high_result.disclaimer.lower()

    # CP-011: incompatible unit is rejected with 422 domain error
    with pytest.raises(InvalidInputError) as exc_info:
        evaluate_lab_results(
            test=synthetic_test,
            context="Adulto",
            inputs=[LabParameterInput(parameter_id=10, value=85.0, unit="g/L")],
        )
    assert exc_info.value.status_code == 422


def test_lab_domain_rules_exact_thresholds_context_missing_and_decision_limits() -> None:
    from app.infrastructure.database.seed_catalogs import LAB_TESTS_SEED
    from app.infrastructure.ml.artifact_store import validate_versioned_artifact_path

    # Verify every seeded clinical range carries an official URL and interval vs decision-limit note
    for test_seed in LAB_TESTS_SEED:
        for param_seed in test_seed.parameters:
            for range_seed in param_seed.ranges:
                assert "https://" in range_seed.source
                assert (
                    "Intervalo de referencia poblacional" in range_seed.methodology_note
                    or "Límite de decisión clínica" in range_seed.methodology_note
                )

    metabolic_test = LabTest(
        id=2,
        name="Perfil metabólico, renal y lipídico (adultos)",
        description="Prueba de límites exactos",
        status="active",
        contexts=("Adulto masculino (ayuno ≥ 8 h)", "Adulto femenino (ayuno ≥ 8 h)"),
        parameters=(
            LabParameter(
                id=1,
                lab_test_id=2,
                name="Glucosa en ayunas",
                unit="mg/dL",
                allowed_units=("mg/dL",),
                required=True,
                allow_negative=False,
                status="active",
                reference_ranges=(
                    ReferenceRange(
                        id=1,
                        parameter_id=1,
                        min_value=70.0,
                        max_value=99.0,
                        context="Adulto masculino (ayuno ≥ 8 h)",
                        source="ADA",
                        version="v1",
                    ),
                    ReferenceRange(
                        id=2,
                        parameter_id=1,
                        min_value=70.0,
                        max_value=99.0,
                        context="Adulto femenino (ayuno ≥ 8 h)",
                        source="ADA",
                        version="v1",
                    ),
                ),
            ),
            LabParameter(
                id=2,
                lab_test_id=2,
                name="Colesterol total",
                unit="mg/dL",
                allowed_units=("mg/dL",),
                required=True,
                allow_negative=False,
                status="active",
                reference_ranges=(
                    ReferenceRange(
                        id=3,
                        parameter_id=2,
                        min_value=None,
                        max_value=200.0,
                        context="Adulto masculino (ayuno ≥ 8 h)",
                        source="NCEP ATP III",
                        version="v1",
                    ),
                    ReferenceRange(
                        id=4,
                        parameter_id=2,
                        min_value=None,
                        max_value=200.0,
                        context="Adulto femenino (ayuno ≥ 8 h)",
                        source="NCEP ATP III",
                        version="v1",
                    ),
                ),
            ),
            LabParameter(
                id=3,
                lab_test_id=2,
                name="Triglicéridos",
                unit="mg/dL",
                allowed_units=("mg/dL",),
                required=True,
                allow_negative=False,
                status="active",
                reference_ranges=(
                    ReferenceRange(
                        id=5,
                        parameter_id=3,
                        min_value=None,
                        max_value=150.0,
                        context="Adulto masculino (ayuno ≥ 8 h)",
                        source="NCEP ATP III",
                        version="v1",
                    ),
                    ReferenceRange(
                        id=6,
                        parameter_id=3,
                        min_value=None,
                        max_value=150.0,
                        context="Adulto femenino (ayuno ≥ 8 h)",
                        source="NCEP ATP III",
                        version="v1",
                    ),
                ),
            ),
        ),
    )

    # Exact lower/upper inclusive bounds for glucose (70 and 99 -> NORMAL)
    # Exact exclusive decision bounds for cholesterol (200 -> HIGH) and triglycerides (150 -> HIGH)
    exact_bounds = evaluate_lab_results(
        test=metabolic_test,
        context="Adulto masculino (ayuno ≥ 8 h)",
        inputs=[
            LabParameterInput(parameter_id=1, value=99.0, unit="mg/dL"),
            LabParameterInput(parameter_id=2, value=200.0, unit="mg/dL"),
            LabParameterInput(parameter_id=3, value=150.0, unit="mg/dL"),
        ],
    )
    by_name = {p.parameter_name: p.classification for p in exact_bounds.parameters}
    assert by_name["Glucosa en ayunas"] == LabValueClassification.NORMAL
    assert by_name["Colesterol total"] == LabValueClassification.HIGH
    assert by_name["Triglicéridos"] == LabValueClassification.HIGH
    assert any("límites de decisión clínica" in lim.lower() for lim in exact_bounds.limitations)

    just_inside = evaluate_lab_results(
        test=metabolic_test,
        context="Adulto femenino (ayuno ≥ 8 h)",
        inputs=[
            LabParameterInput(parameter_id=1, value=70.0, unit="mg/dL"),
            LabParameterInput(parameter_id=2, value=199.9, unit="mg/dL"),
            LabParameterInput(parameter_id=3, value=149.9, unit="mg/dL"),
        ],
    )
    assert all(p.classification == LabValueClassification.NORMAL for p in just_inside.parameters)

    # Missing context or invalid context must be rejected (never silently default to Male)
    with pytest.raises(InvalidInputError):
        evaluate_lab_results(
            test=metabolic_test,
            context="Pediátrico",
            inputs=[
                LabParameterInput(parameter_id=1, value=85.0, unit="mg/dL"),
                LabParameterInput(parameter_id=2, value=180.0, unit="mg/dL"),
                LabParameterInput(parameter_id=3, value=120.0, unit="mg/dL"),
            ],
        )

    # Missing required parameter must be rejected (422)
    with pytest.raises(InvalidInputError):
        evaluate_lab_results(
            test=metabolic_test,
            context="Adulto masculino (ayuno ≥ 8 h)",
            inputs=[LabParameterInput(parameter_id=1, value=85.0, unit="mg/dL")],
        )

    # Versioned Supabase Storage artifact path validation
    assert (
        validate_versioned_artifact_path("xray/v1.0.0/xray_model_v1.0.0.pt")
        == "xray/v1.0.0/xray_model_v1.0.0.pt"
    )
    assert (
        validate_versioned_artifact_path("lab/v1.0.0/lab_model_v1.0.0.joblib")
        == "lab/v1.0.0/lab_model_v1.0.0.joblib"
    )
    for bad_path in (
        "datasets/nih_chestxray14.zip",
        "xray/v1.0.0/patient_scan.png",
        "../secrets.env",
        "xray/unversioned.pt",
    ):
        with pytest.raises(ValueError):
            validate_versioned_artifact_path(bad_path)

    # SafeLabMLInferenceAdapter refuses unapproved artifacts, validates sex/fasting, and blocks >80 extrapolation
    from app.infrastructure.config.settings import Settings
    from app.infrastructure.ml.artifact_store import PrivateModelArtifactStore
    from app.infrastructure.ml.lab_inference_adapter import (
        SafeLabMLInferenceAdapter,
        parse_sex_and_fasting_context,
    )
    from app.infrastructure.ml.verify_lab_candidate import audit_lab_candidate_readiness

    assert parse_sex_and_fasting_context("Adulto masculino (ayuno ≥ 8 h)") == ("male", True)
    assert parse_sex_and_fasting_context("Adulto femenino") == ("female", False)

    unapproved_adapter = SafeLabMLInferenceAdapter(approved_for_production=False)
    assert unapproved_adapter.is_available() is False
    assert (
        unapproved_adapter.evaluate_if_applicable(
            test=metabolic_test,
            context="Adulto masculino (ayuno ≥ 8 h)",
            inputs=[],
            age_years=45,
        )
        is None
    )

    # Even with an approved test fixture, >80 age and non-fasting context must return controlled out_of_domain
    dummy_artifact = Path(__file__).resolve()
    dummy_sha = compute_file_sha256(dummy_artifact)
    metabolic_with_age = LabTest(
        id=metabolic_test.id,
        name=metabolic_test.name,
        description=metabolic_test.description,
        status=metabolic_test.status,
        contexts=metabolic_test.contexts,
        parameters=metabolic_test.parameters,
        code="metabolic_renal_lipid",
        supports_age_context=True,
    )
    approved_guard_adapter = SafeLabMLInferenceAdapter(
        model_path=str(dummy_artifact),
        approved_sha256=dummy_sha,
        approved_for_production=True,
    )
    over80_res = approved_guard_adapter.evaluate_if_applicable(
        test=metabolic_with_age,
        context="Adulto masculino (ayuno ≥ 8 h)",
        inputs=[],
        age_years=85,
    )
    assert over80_res is not None
    assert over80_res.status == "out_of_domain"
    assert over80_res.probability is None

    non_fasting_res = approved_guard_adapter.evaluate_if_applicable(
        test=metabolic_with_age,
        context="Adulto femenino",
        inputs=[],
        age_years=45,
    )
    assert non_fasting_res is not None
    assert non_fasting_res.status == "out_of_domain"

    # PrivateModelArtifactStore refuses uploading unapproved candidates
    store = PrivateModelArtifactStore(Settings(database_url="", supabase_url="", supabase_storage_key=""))
    with pytest.raises(Exception, match="sin aprobación formal"):
        store.upload_approved_artifact(
            local_file=dummy_artifact,
            object_path="lab/v1.0.0/lab_model_v1.0.0.joblib",
            expected_sha256=dummy_sha,
            approved_for_production=False,
        )

    # Candidate readiness audit verifies SHA-256, <50 MB, and Python 3.14.8 offline
    readiness = audit_lab_candidate_readiness(check_supabase_bucket=False)
    assert readiness["approved_for_production"] is False
    assert readiness["python_exact_match"] is True
    assert readiness["sha256_verified"] is True
    assert readiness["within_50mb_free_limit"] is True


def test_safe_xray_inference_adapter_verifies_sha256_and_maps_four_approved_findings(tmp_path: Path) -> None:
    import json

    from app.domain.entities.xray import XrayType
    from app.infrastructure.ml.xray_inference_adapter import SafeXrayInferenceAdapter

    fake_pt = tmp_path / "xray_model_v1.0.0.pt"
    fake_pt.write_bytes(b"not-a-valid-model")

    # Tampered/wrong SHA-256 must be rejected before loading
    tampered = SafeXrayInferenceAdapter(model_path=str(tmp_path), expected_sha256="0" * 64)
    assert tampered.is_available() is False

    # Real local pretrained artifact (if present) passes SHA-256 and returns exactly 4 uncalibrated findings
    repo_root = Path(__file__).resolve().parents[3]
    manifest_path = repo_root / "docs" / "models" / "xray_txrv_densenet121_v1.0.0_manifest.json"
    artifact_dir = repo_root / "machine_learning" / "models"
    demo_sample = repo_root / "frontend" / "public" / "demo-xrays" / "sample_chest_xray_01.png"
    if (
        manifest_path.is_file()
        and (artifact_dir / "xray_model_v1.0.0.pt").is_file()
        and demo_sample.is_file()
    ):
        from app.domain.exceptions.domain_exceptions import InvalidRadiographError

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        adapter = SafeXrayInferenceAdapter(
            model_path=str(artifact_dir),
            expected_sha256=manifest["artifact"]["sha256"],
        )
        assert adapter.is_available() is True

        processor = PillowXrayImageProcessor(max_upload_size_mb=10)
        raw = demo_sample.read_bytes()
        validated = processor.validate_and_sanitize(
            XrayImagePayload(
                filename=demo_sample.name,
                content_type="image/png",
                size_bytes=len(raw),
                raw_bytes=raw,
            )
        )
        xray_type = XrayType(
            id=1,
            name="Radiografía de tórax PA (adultos)",
            description="Fixture",
            status="active",
        )
        result = adapter.predict(image=validated, xray_type=xray_type)
        assert len(result.findings) == 4
        assert {f.id for f in result.findings} == {
            "pneumonia",
            "pneumothorax",
            "cardiomegaly",
            "pleural_effusion",
        }
        assert all(f.is_calibrated_probability is False for f in result.findings)
        assert all(0.0 <= f.score <= 1.0 for f in result.findings)

        # Stage-2 DenseNet-121 BatchNorm manifold OOD gate must block non-chest grayscale images
        flat_raw = _make_png_bytes(256, 256)
        flat_validated = processor.validate_and_sanitize(
            XrayImagePayload(
                filename="not_chest.png",
                content_type="image/png",
                size_bytes=len(flat_raw),
                raw_bytes=flat_raw,
            )
        )
        with pytest.raises(InvalidRadiographError) as ood_exc:
            adapter.predict(image=flat_validated, xray_type=xray_type)
        assert ood_exc.value.code == "NOT_A_CHEST_XRAY"
        assert ood_exc.value.status_code == 422


def test_population_group_classification_covers_all_five_groups_and_validates_bounds() -> None:
    from app.domain.services.population_group import PopulationGroup, resolve_age_profile

    nb = resolve_age_profile(age_value=14, age_unit="days")
    assert nb is not None and nb.population_group == PopulationGroup.NEWBORN

    infant = resolve_age_profile(age_value=6, age_unit="months")
    assert infant is not None and infant.population_group == PopulationGroup.CHILD and infant.is_infant_under_1_year

    child = resolve_age_profile(age_value=8, age_unit="years")
    assert child is not None and child.population_group == PopulationGroup.CHILD

    teen = resolve_age_profile(age_value=15, age_unit="years")
    assert teen is not None and teen.population_group == PopulationGroup.ADOLESCENT

    adult = resolve_age_profile(age_value=34, age_unit="years")
    assert adult is not None and adult.population_group == PopulationGroup.ADULT

    senior = resolve_age_profile(age_value=72, age_unit="years")
    assert senior is not None and senior.population_group == PopulationGroup.OLDER_ADULT

    with pytest.raises(InvalidInputError):
        resolve_age_profile(age_value=-1, age_unit="years")
    with pytest.raises(InvalidInputError):
        resolve_age_profile(age_value=120, age_unit="years")
    with pytest.raises(InvalidInputError):
        resolve_age_profile(age_value=5, age_unit="weeks")


def test_chest_xray_domain_validator_accepts_real_chest_and_rejects_portraits_and_bw_landscapes() -> None:
    import cv2
    import numpy as np

    from app.domain.exceptions.domain_exceptions import InvalidRadiographError
    from app.infrastructure.imaging.chest_xray_validator import (
        OpenCVChestXrayDomainValidator,
    )

    processor = PillowXrayImageProcessor(max_upload_size_mb=10)
    validator = OpenCVChestXrayDomainValidator()

    def _to_validated(bgr: np.ndarray, name: str = "img.png"):
        ok, buf = cv2.imencode(".png", bgr)
        assert ok
        raw = buf.tobytes()
        return processor.validate_and_sanitize(
            XrayImagePayload(filename=name, content_type="image/png", size_bytes=len(raw), raw_bytes=raw)
        )

    # 1. Real PA chest radiographs (including blue-tinted lightbox film) MUST be accepted
    repo_root = Path(__file__).resolve().parents[3]
    for sample_name in ("sample_chest_xray_01.png", "sample_chest_xray_02.png"):
        sample_path = repo_root / "frontend" / "public" / "demo-xrays" / sample_name
        raw = sample_path.read_bytes()
        validated = processor.validate_and_sanitize(
            XrayImagePayload(filename=sample_name, content_type="image/png", size_bytes=len(raw), raw_bytes=raw)
        )
        validator.validate_chest_radiograph(validated)

    # 2. Color portrait of a dark-skinned person -> REJECTED
    portrait_color = np.full((512, 512, 3), (185, 195, 205), dtype=np.uint8)
    cv2.ellipse(portrait_color, (256, 210), (90, 115), 0, 0, 360, (38, 52, 78), -1)
    cv2.ellipse(portrait_color, (256, 440), (165, 140), 0, 0, 360, (30, 35, 95), -1)
    with pytest.raises(InvalidRadiographError):
        validator.validate_chest_radiograph(_to_validated(portrait_color, "persona_color.png"))

    # 3. Black-and-white portrait of a dark-skinned person -> REJECTED
    portrait_bw = cv2.cvtColor(cv2.cvtColor(portrait_color, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    with pytest.raises(InvalidRadiographError):
        validator.validate_chest_radiograph(_to_validated(portrait_bw, "persona_bn.png"))

    # 4. Black-and-white landscape (bright sky + horizon + dark mountains/terrain) -> REJECTED
    land = np.zeros((512, 512), dtype=np.uint8)
    for y in range(250):
        land[y, :] = int(230 - y * 0.25)
    pts = np.array([[0, 250], [90, 185], [180, 235], [290, 165], [400, 220], [512, 195], [512, 512], [0, 512]])
    cv2.fillPoly(land, [pts], 75)
    land[340:, :] = 48
    with pytest.raises(InvalidRadiographError):
        validator.validate_chest_radiograph(_to_validated(cv2.cvtColor(land, cv2.COLOR_GRAY2BGR), "paisaje_bn.png"))

    # 5. Document screenshot -> REJECTED
    doc = np.full((512, 512), 248, dtype=np.uint8)
    for y in range(40, 460, 28):
        cv2.putText(doc, "LABORATORIO CLINICO 14.2 g/dL", (24, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 20, 1)
    with pytest.raises(InvalidRadiographError):
        validator.validate_chest_radiograph(_to_validated(cv2.cvtColor(doc, cv2.COLOR_GRAY2BGR), "doc.png"))


def test_lab_document_parser_extracts_cbc_and_metabolic_normalizing_units_and_ignoring_distractors() -> None:
    from app.domain.services.lab_document_parser import parse_lab_document_text
    from app.infrastructure.database.seed_catalogs import LAB_TESTS_SEED
    from app.infrastructure.documents.lab_document_extractor import InMemoryLabDocumentExtractor

    # Build pure-domain LabTest objects matching the real verified seed catalog
    catalog_tests: list[LabTest] = []
    param_id = 1
    for test_idx, seed in enumerate(LAB_TESTS_SEED, start=1):
        contexts: list[str] = []
        params: list[LabParameter] = []
        for p_seed in seed.parameters:
            ranges = []
            for r_idx, r_seed in enumerate(p_seed.ranges, start=1):
                if r_seed.context not in contexts:
                    contexts.append(r_seed.context)
                ranges.append(
                    ReferenceRange(
                        id=r_idx,
                        parameter_id=param_id,
                        min_value=r_seed.min_value,
                        max_value=r_seed.max_value,
                        context=r_seed.context,
                        source=r_seed.source,
                        version=r_seed.version,
                        methodology_note=r_seed.methodology_note,
                    )
                )
            params.append(
                LabParameter(
                    id=param_id,
                    lab_test_id=test_idx,
                    name=p_seed.name,
                    unit=p_seed.unit,
                    allowed_units=(p_seed.unit,),
                    required=True,
                    allow_negative=False,
                    status="active",
                    reference_ranges=tuple(ranges),
                )
            )
            param_id += 1
        catalog_tests.append(
            LabTest(
                id=test_idx,
                name=seed.name,
                description=seed.description,
                status="active",
                contexts=tuple(contexts),
                parameters=tuple(params),
                code=seed.code,
                supports_age_context=True,
            )
        )

    # 1. Colombian Hemograma with /mm3 unit conversions + HbA1c/VPM distractors
    cbc_text = """
    LABORATORIO CLINICO DEMO
    Paciente: OMITIDO  Edad: 34 años  Sexo: Femenino
    Hemoglobina glicosilada HbA1c: 5.4 %
    Hemoglobina: 13,6 g/dL  (Ref: 12.0 - 16.0)
    Recuento de eritrocitos: 4.650.000 /uL
    Leucocitos: 7.800 /mm3
    Plaquetas: 245.000 /mm3
    Volumen plaquetario medio (VPM): 9.5 fL
    Hematocrito: 40,8 %
    """
    cbc_res = parse_lab_document_text(cbc_text, catalog_tests, source_type="pdf")
    assert cbc_res.detected_test_id == 1
    assert cbc_res.detected_age_value == 34
    assert cbc_res.detected_age_unit == "years"
    assert cbc_res.detected_context == "Adulto femenino"
    values_cbc = {item.parameter_name: item.value for item in cbc_res.extracted_parameters}
    assert values_cbc["Hemoglobina"] == 13.6
    assert values_cbc["Glóbulos rojos"] == 4.65
    assert values_cbc["Glóbulos blancos"] == 7.8
    assert values_cbc["Plaquetas"] == 245.0
    assert values_cbc["Hematocrito"] == 40.8
    assert not cbc_res.missing_required_parameters

    # 2. Metabolic profile with HDL/LDL/urine-creatinine distractors + SI unit conversions
    metab_text = """
    Edad: 64 años   Sexo: Masculino   Muestra en ayunas
    Glucosa en ayunas: 108 mg/dL
    Colesterol HDL: 42 mg/dL
    Colesterol LDL: 138 mg/dL
    Colesterol total: 222 mg/dL
    Trigliceridos: 185 mg/dL
    Creatinina en orina: 115 mg/dL
    Creatinina serica: 97.2 umol/L
    """
    metab_res = parse_lab_document_text(metab_text, catalog_tests, source_type="ocr_image")
    assert metab_res.detected_test_id == 2
    assert metab_res.detected_context == "Adulto mayor masculino (≥ 60 años, ayuno ≥ 8 h)"
    values_metab = {item.parameter_name: item.value for item in metab_res.extracted_parameters}
    assert values_metab["Glucosa en ayunas"] == 108.0
    assert values_metab["Colesterol total"] == 222.0
    assert values_metab["Triglicéridos"] == 185.0
    assert values_metab["Creatinina sérica"] == pytest.approx(1.1, abs=0.02)

    # 3. InMemoryLabDocumentExtractor handles TXT and rejects fake PDF magic bytes
    extractor = InMemoryLabDocumentExtractor(max_upload_size_mb=10)
    txt_out, src = extractor.extract_text("examen.txt", "text/plain", cbc_text.encode("utf-8"))
    assert src == "text"
    assert "Hemoglobina" in txt_out

    with pytest.raises(UnsupportedMediaError):
        extractor.extract_text("falso.pdf", "application/pdf", b"not-a-real-pdf")
