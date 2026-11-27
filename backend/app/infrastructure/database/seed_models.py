"""Idempotent registry of verified AI models and differentiated metrics in Supabase PostgreSQL.

Strictly separates:
- Published third-party benchmarks (TorchXRayVision `densenet121-res224-all`, splits `pub_*`)
- Own Sanova evaluation metrics (CDC NHANES Logistic Regression, splits `own_*`)

Reads verified SHA-256 digests and metrics directly from `docs/models/` manifests so
no metric or hash is invented or out of sync.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.infrastructure.config.settings import Settings
from app.infrastructure.database.models import (
    AIModelRecord,
    ModelMetricModel,
    ModuleModel,
)
from app.infrastructure.database.session import session_scope

REPO_ROOT = Path(__file__).resolve().parents[4]
XRAY_MANIFEST_PATH = REPO_ROOT / "docs" / "models" / "xray_txrv_densenet121_v1.0.0_manifest.json"
LAB_MANIFEST_PATH = REPO_ROOT / "docs" / "models" / "lab_model_v1.0.0_manifest.json"
LAB_DIAGNOSTICS_PATH = REPO_ROOT / "docs" / "models" / "lab_model_v1.0.0_diagnostics.json"


def _upsert_model(
    session: Session,
    *,
    module_id: int,
    name: str,
    version: str,
    architecture: str,
    artifact_hash: str,
    supported_finding_codes: list[str] | None,
    status: str = "active",
) -> AIModelRecord:
    record = session.scalars(
        select(AIModelRecord).where(
            AIModelRecord.name == name,
            AIModelRecord.version == version,
        )
    ).first()
    codes_json = json.dumps(supported_finding_codes) if supported_finding_codes is not None else None
    if record is None:
        record = AIModelRecord(
            module_id=module_id,
            xray_type_id=None,
            name=name,
            version=version,
            architecture=architecture,
            artifact_hash=artifact_hash,
            supported_finding_codes=codes_json,
            status=status,
        )
        session.add(record)
        session.flush()
    else:
        record.module_id = module_id
        record.architecture = architecture
        record.artifact_hash = artifact_hash
        record.supported_finding_codes = codes_json
        record.status = status
    return record


def _replace_metrics(
    session: Session,
    model_id: int,
    metrics: list[tuple[str, str, float]],
) -> int:
    session.execute(delete(ModelMetricModel).where(ModelMetricModel.model_id == model_id))
    for split_name, metric_name, metric_value in metrics:
        session.add(
            ModelMetricModel(
                model_id=model_id,
                split_name=split_name[:32],
                metric_name=metric_name[:80],
                metric_value=float(metric_value),
            )
        )
    return len(metrics)


def seed_verified_models(session: Session) -> dict[str, object]:
    """Idempotently register the pretrained X-ray model and academic demo lab ML model."""

    mod_xray = session.scalars(select(ModuleModel).where(ModuleModel.code == "xray-analysis")).first()
    mod_lab = session.scalars(select(ModuleModel).where(ModuleModel.code == "lab-analysis")).first()
    if mod_xray is None or mod_lab is None:
        raise RuntimeError("Modules catalog missing; run seed_catalogs.py before seed_models.py.")

    xray_manifest = json.loads(XRAY_MANIFEST_PATH.read_text(encoding="utf-8"))
    lab_manifest = json.loads(LAB_MANIFEST_PATH.read_text(encoding="utf-8"))
    lab_diag = json.loads(LAB_DIAGNOSTICS_PATH.read_text(encoding="utf-8"))

    # 1. Pretrained Chest X-Ray Deep Learning Model (TorchXRayVision DenseNet-121, Apache-2.0)
    xray_model = _upsert_model(
        session,
        module_id=mod_xray.id,
        name=xray_manifest["model_name"],
        version=xray_manifest["model_version"],
        architecture="DenseNet-121 preentrenado (TorchXRayVision Apache-2.0 — demo académica)",
        artifact_hash=xray_manifest["artifact"]["sha256"],
        supported_finding_codes=list(xray_manifest["approved_finding_mapping"].keys()),
        status="active",
    )

    pub_bench = xray_manifest["published_third_party_benchmarks"]
    xray_metrics: list[tuple[str, str, float]] = []
    for finding_code, val in pub_bench["nih_chestxray14_20pct_auroc"].items():
        xray_metrics.append(("pub_nih_cohen2020", f"auroc_{finding_code}", float(val)))
    for finding_code, val in pub_bench["padchest_20pct_auroc"].items():
        xray_metrics.append(("pub_padchest_cohen2020", f"auroc_{finding_code}", float(val)))
    for finding_code, val in pub_bench["rsna_pneumonia_20pct_auroc"].items():
        xray_metrics.append(("pub_rsna_cohen2020", f"auroc_{finding_code}", float(val)))
    xray_metric_count = _replace_metrics(session, xray_model.id, xray_metrics)

    # 2. Controlled Academic Demo Lab ML Model (CDC NHANES 2021-2023 Calibrated Logistic Regression)
    lab_model = _upsert_model(
        session,
        module_id=mod_lab.id,
        name=lab_manifest["model_name"],
        version=lab_manifest["model_version"],
        architecture="LogisticRegression+SigmoidCal (demo experimental controlada NHANES)",
        artifact_hash=lab_manifest["artifact"]["sha256"],
        supported_finding_codes=None,
        status="active",
    )

    test_logreg = lab_manifest["independent_test_comparison"]["logistic_regression"]["at_0_50"]
    cv5x5 = lab_diag["repeated_5x5_cv_train_val_n2355"]["strategies"]["fixed_0_50"]
    delta_auroc = lab_diag["frozen_test_bootstrap_95ci_at_youden"]["delta_auroc_vs_age_sex"]["mean"]

    lab_metrics: list[tuple[str, str, float]] = [
        ("own_nhanes_test", "auroc", float(test_logreg["auroc"])),
        ("own_nhanes_test", "weighted_auroc_wtsaf2yr", float(test_logreg["weighted_auroc_wtsaf2yr"])),
        ("own_nhanes_test", "pr_auc", float(test_logreg["pr_auc"])),
        ("own_nhanes_test", "brier_score", float(test_logreg["brier_score"])),
        ("own_nhanes_test", "delta_auroc_vs_age_sex", float(delta_auroc)),
        ("own_nhanes_cv5x5", "auroc_mean", float(cv5x5["auroc"]["mean"])),
        ("own_nhanes_cv5x5", "brier_score_mean", float(cv5x5["brier_score"]["mean"])),
    ]
    lab_metric_count = _replace_metrics(session, lab_model.id, lab_metrics)

    session.commit()
    return {
        "xray_model": {
            "id": xray_model.id,
            "name": xray_model.name,
            "version": xray_model.version,
            "status": xray_model.status,
            "sha256": xray_model.artifact_hash,
            "metrics_registered": xray_metric_count,
            "metric_origin": "third_party_published_benchmarks (pub_*)",
        },
        "lab_model": {
            "id": lab_model.id,
            "name": lab_model.name,
            "version": lab_model.version,
            "status": lab_model.status,
            "sha256": lab_model.artifact_hash,
            "metrics_registered": lab_metric_count,
            "metric_origin": "sanova_own_nhanes_evaluation (own_*)",
        },
    }


def main() -> int:
    settings = Settings()
    with session_scope(settings) as session:
        summary = seed_verified_models(session)
    print("MODELS_SEED_OK:", json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
