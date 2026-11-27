from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.base import Base

CATALOG_STATUS_CHECK = "status IN ('active', 'inactive', 'deprecated')"


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ModuleModel(Base):
    """Authorized system modules catalog (xray-analysis, lab-analysis)."""

    __tablename__ = "modules"
    __table_args__ = (
        CheckConstraint(CATALOG_STATUS_CHECK, name="valid_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="active")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    xray_types: Mapped[list["XrayTypeModel"]] = relationship(
        back_populates="module", passive_deletes=True
    )
    lab_tests: Mapped[list["LabTestModel"]] = relationship(
        back_populates="module", passive_deletes=True
    )
    ai_models: Mapped[list["AIModelRecord"]] = relationship(
        back_populates="module", passive_deletes=True
    )
    technical_events: Mapped[list["TechnicalEventModel"]] = relationship(
        back_populates="module", passive_deletes=True
    )


class XrayTypeModel(Base):
    """Authorized radiographic study types."""

    __tablename__ = "xray_types"
    __table_args__ = (
        CheckConstraint(CATALOG_STATUS_CHECK, name="valid_status"),
        Index("ix_xray_types_module_status", "module_id", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    module_id: Mapped[int] = mapped_column(
        ForeignKey("modules.id", ondelete="RESTRICT"), nullable=False
    )
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="active")

    module: Mapped["ModuleModel"] = relationship(back_populates="xray_types")
    findings: Mapped[list["XrayFindingModel"]] = relationship(
        back_populates="xray_type", passive_deletes=True
    )
    ai_models: Mapped[list["AIModelRecord"]] = relationship(
        back_populates="xray_type", passive_deletes=True
    )


class XrayFindingModel(Base):
    """Supported orientative radiographic findings linked to each X-ray study type."""

    __tablename__ = "xray_findings"
    __table_args__ = (
        UniqueConstraint("xray_type_id", "code", name="uq_xray_findings_type_code"),
        CheckConstraint(CATALOG_STATUS_CHECK, name="valid_status"),
        Index("ix_xray_findings_type_status", "xray_type_id", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    xray_type_id: Mapped[int] = mapped_column(
        ForeignKey("xray_types.id", ondelete="RESTRICT"), nullable=False
    )
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="active")

    xray_type: Mapped["XrayTypeModel"] = relationship(back_populates="findings")


class LabTestModel(Base):
    """Authorized clinical laboratory tests catalog."""

    __tablename__ = "lab_tests"
    __table_args__ = (
        CheckConstraint(CATALOG_STATUS_CHECK, name="valid_status"),
        Index("ix_lab_tests_module_status", "module_id", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    module_id: Mapped[int] = mapped_column(
        ForeignKey("modules.id", ondelete="RESTRICT"), nullable=False
    )
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="active")

    module: Mapped["ModuleModel"] = relationship(back_populates="lab_tests")
    parameters: Mapped[list["LabParameterModel"]] = relationship(
        back_populates="lab_test", passive_deletes=True
    )


class LabParameterModel(Base):
    """Clinical parameters belonging to an authorized laboratory test."""

    __tablename__ = "lab_parameters"
    __table_args__ = (
        UniqueConstraint("lab_test_id", "code", name="uq_lab_parameters_test_code"),
        CheckConstraint(CATALOG_STATUS_CHECK, name="valid_status"),
        Index("ix_lab_parameters_test_status", "lab_test_id", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    lab_test_id: Mapped[int] = mapped_column(
        ForeignKey("lab_tests.id", ondelete="RESTRICT"), nullable=False
    )
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    unit: Mapped[str] = mapped_column(String(32), nullable=False)
    required: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    allow_negative: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="active")

    lab_test: Mapped["LabTestModel"] = relationship(back_populates="parameters")
    reference_ranges: Mapped[list["ReferenceRangeModel"]] = relationship(
        back_populates="parameter", passive_deletes=True
    )


class ReferenceRangeModel(Base):
    """Verified, versioned, and contextualized clinical reference intervals."""

    __tablename__ = "reference_ranges"
    __table_args__ = (
        CheckConstraint("min_value IS NULL OR min_value < max_value", name="min_lt_max"),
        CheckConstraint(CATALOG_STATUS_CHECK, name="valid_status"),
        Index("ix_reference_ranges_param_context", "parameter_id", "context"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    parameter_id: Mapped[int] = mapped_column(
        ForeignKey("lab_parameters.id", ondelete="RESTRICT"), nullable=False
    )
    min_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    max_value: Mapped[float] = mapped_column(Float, nullable=False)
    context: Mapped[str] = mapped_column(String(120), nullable=False)
    source: Mapped[str] = mapped_column(String(255), nullable=False)
    methodology_note: Mapped[str | None] = mapped_column(String(255), nullable=True)
    version: Mapped[str] = mapped_column(String(48), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="active")

    parameter: Mapped["LabParameterModel"] = relationship(back_populates="reference_ranges")


class AIModelRecord(Base):
    """Technical metadata and SHA-256 verification registry for approved AI models."""

    __tablename__ = "ai_models"
    __table_args__ = (
        UniqueConstraint("name", "version", name="uq_ai_models_name_version"),
        CheckConstraint(CATALOG_STATUS_CHECK, name="valid_status"),
        Index("ix_ai_models_module_status", "module_id", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    module_id: Mapped[int] = mapped_column(
        ForeignKey("modules.id", ondelete="RESTRICT"), nullable=False
    )
    xray_type_id: Mapped[int | None] = mapped_column(
        ForeignKey("xray_types.id", ondelete="SET NULL"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    version: Mapped[str] = mapped_column(String(48), nullable=False)
    architecture: Mapped[str] = mapped_column(String(120), nullable=False)
    artifact_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    supported_finding_codes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="inactive")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    module: Mapped["ModuleModel"] = relationship(back_populates="ai_models")
    xray_type: Mapped["XrayTypeModel | None"] = relationship(back_populates="ai_models")
    metrics: Mapped[list["ModelMetricModel"]] = relationship(
        back_populates="model",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class ModelMetricModel(Base):
    """Independent evaluation metrics associated with an AI model version."""

    __tablename__ = "model_metrics"
    __table_args__ = (
        Index("ix_model_metrics_model_split", "model_id", "split_name"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    model_id: Mapped[int] = mapped_column(
        ForeignKey("ai_models.id", ondelete="CASCADE"), nullable=False
    )
    metric_name: Mapped[str] = mapped_column(String(80), nullable=False)
    metric_value: Mapped[float] = mapped_column(Float, nullable=False)
    split_name: Mapped[str] = mapped_column(String(32), nullable=False, default="test")
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    model: Mapped["AIModelRecord"] = relationship(back_populates="metrics")


class TechnicalEventModel(Base):
    """Non-identifiable technical events log (never stores personal or clinical data)."""

    __tablename__ = "technical_events"
    __table_args__ = (
        Index("ix_technical_events_module_created", "module_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    module_id: Mapped[int] = mapped_column(
        ForeignKey("modules.id", ondelete="RESTRICT"), nullable=False
    )
    event_type: Mapped[str] = mapped_column(String(80), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    module: Mapped["ModuleModel"] = relationship(back_populates="technical_events")
