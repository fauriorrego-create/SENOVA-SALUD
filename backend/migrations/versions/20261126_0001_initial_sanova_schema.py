"""Initial Sanova catalog and technical metadata schema (9 tables, T12/T13).

Revision ID: 20261126_0001
Revises: None
Create Date: 2026-11-26 16:05:00
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa

revision: str = "20261126_0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

CATALOG_STATUS_CHECK = "status IN ('active', 'inactive', 'deprecated')"


def upgrade() -> None:
    op.create_table(
        "modules",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint(CATALOG_STATUS_CHECK, name=op.f("ck_modules_valid_status")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_modules")),
        sa.UniqueConstraint("code", name=op.f("uq_modules_code")),
    )

    op.create_table(
        "xray_types",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("module_id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=140), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="active"),
        sa.CheckConstraint(CATALOG_STATUS_CHECK, name=op.f("ck_xray_types_valid_status")),
        sa.ForeignKeyConstraint(
            ["module_id"], ["modules.id"], name=op.f("fk_xray_types_module_id_modules"), ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_xray_types")),
        sa.UniqueConstraint("code", name=op.f("uq_xray_types_code")),
    )
    op.create_index("ix_xray_types_module_status", "xray_types", ["module_id", "status"])

    op.create_table(
        "xray_findings",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("xray_type_id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=140), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="active"),
        sa.CheckConstraint(CATALOG_STATUS_CHECK, name=op.f("ck_xray_findings_valid_status")),
        sa.ForeignKeyConstraint(
            ["xray_type_id"],
            ["xray_types.id"],
            name=op.f("fk_xray_findings_xray_type_id_xray_types"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_xray_findings")),
        sa.UniqueConstraint("xray_type_id", "code", name="uq_xray_findings_type_code"),
    )
    op.create_index("ix_xray_findings_type_status", "xray_findings", ["xray_type_id", "status"])

    op.create_table(
        "lab_tests",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("module_id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=140), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="active"),
        sa.CheckConstraint(CATALOG_STATUS_CHECK, name=op.f("ck_lab_tests_valid_status")),
        sa.ForeignKeyConstraint(
            ["module_id"], ["modules.id"], name=op.f("fk_lab_tests_module_id_modules"), ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_lab_tests")),
        sa.UniqueConstraint("code", name=op.f("uq_lab_tests_code")),
    )
    op.create_index("ix_lab_tests_module_status", "lab_tests", ["module_id", "status"])

    op.create_table(
        "lab_parameters",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("lab_test_id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=140), nullable=False),
        sa.Column("unit", sa.String(length=32), nullable=False),
        sa.Column("required", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("allow_negative", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="active"),
        sa.CheckConstraint(CATALOG_STATUS_CHECK, name=op.f("ck_lab_parameters_valid_status")),
        sa.ForeignKeyConstraint(
            ["lab_test_id"],
            ["lab_tests.id"],
            name=op.f("fk_lab_parameters_lab_test_id_lab_tests"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_lab_parameters")),
        sa.UniqueConstraint("lab_test_id", "code", name="uq_lab_parameters_test_code"),
    )
    op.create_index("ix_lab_parameters_test_status", "lab_parameters", ["lab_test_id", "status"])

    op.create_table(
        "reference_ranges",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("parameter_id", sa.Integer(), nullable=False),
        sa.Column("min_value", sa.Float(), nullable=True),
        sa.Column("max_value", sa.Float(), nullable=False),
        sa.Column("context", sa.String(length=120), nullable=False),
        sa.Column("source", sa.String(length=255), nullable=False),
        sa.Column("methodology_note", sa.String(length=255), nullable=True),
        sa.Column("version", sa.String(length=48), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="active"),
        sa.CheckConstraint(
            "min_value IS NULL OR min_value < max_value",
            name=op.f("ck_reference_ranges_min_lt_max"),
        ),
        sa.CheckConstraint(CATALOG_STATUS_CHECK, name=op.f("ck_reference_ranges_valid_status")),
        sa.ForeignKeyConstraint(
            ["parameter_id"],
            ["lab_parameters.id"],
            name=op.f("fk_reference_ranges_parameter_id_lab_parameters"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_reference_ranges")),
    )
    op.create_index("ix_reference_ranges_param_context", "reference_ranges", ["parameter_id", "context"])

    op.create_table(
        "ai_models",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("module_id", sa.Integer(), nullable=False),
        sa.Column("xray_type_id", sa.Integer(), nullable=True),
        sa.Column("name", sa.String(length=140), nullable=False),
        sa.Column("version", sa.String(length=48), nullable=False),
        sa.Column("architecture", sa.String(length=120), nullable=False),
        sa.Column("artifact_hash", sa.String(length=64), nullable=False),
        sa.Column("supported_finding_codes", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="inactive"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint(CATALOG_STATUS_CHECK, name=op.f("ck_ai_models_valid_status")),
        sa.ForeignKeyConstraint(
            ["module_id"], ["modules.id"], name=op.f("fk_ai_models_module_id_modules"), ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["xray_type_id"],
            ["xray_types.id"],
            name=op.f("fk_ai_models_xray_type_id_xray_types"),
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_ai_models")),
        sa.UniqueConstraint("name", "version", name="uq_ai_models_name_version"),
    )
    op.create_index("ix_ai_models_module_status", "ai_models", ["module_id", "status"])

    op.create_table(
        "model_metrics",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("model_id", sa.Integer(), nullable=False),
        sa.Column("metric_name", sa.String(length=80), nullable=False),
        sa.Column("metric_value", sa.Float(), nullable=False),
        sa.Column("split_name", sa.String(length=32), nullable=False, server_default="test"),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(
            ["model_id"],
            ["ai_models.id"],
            name=op.f("fk_model_metrics_model_id_ai_models"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_model_metrics")),
    )
    op.create_index("ix_model_metrics_model_split", "model_metrics", ["model_id", "split_name"])

    op.create_table(
        "technical_events",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("module_id", sa.Integer(), nullable=False),
        sa.Column("event_type", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(
            ["module_id"],
            ["modules.id"],
            name=op.f("fk_technical_events_module_id_modules"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_technical_events")),
    )
    op.create_index("ix_technical_events_module_created", "technical_events", ["module_id", "created_at"])

    # Supabase security lockdown: enable Row Level Security (default-deny) and revoke public API roles
    for table_name in (
        "modules",
        "xray_types",
        "xray_findings",
        "lab_tests",
        "lab_parameters",
        "reference_ranges",
        "ai_models",
        "model_metrics",
        "technical_events",
    ):
        op.execute(sa.text(f"ALTER TABLE public.{table_name} ENABLE ROW LEVEL SECURITY"))
        op.execute(
            sa.text(
                "DO $$ BEGIN "
                "IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'anon') THEN "
                f"EXECUTE 'REVOKE ALL ON TABLE public.{table_name} FROM anon'; "
                "END IF; "
                "IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'authenticated') THEN "
                f"EXECUTE 'REVOKE ALL ON TABLE public.{table_name} FROM authenticated'; "
                "END IF; "
                "END $$;"
            )
        )


def downgrade() -> None:
    op.drop_index("ix_technical_events_module_created", table_name="technical_events")
    op.drop_table("technical_events")

    op.drop_index("ix_model_metrics_model_split", table_name="model_metrics")
    op.drop_table("model_metrics")

    op.drop_index("ix_ai_models_module_status", table_name="ai_models")
    op.drop_table("ai_models")

    op.drop_index("ix_reference_ranges_param_context", table_name="reference_ranges")
    op.drop_table("reference_ranges")

    op.drop_index("ix_lab_parameters_test_status", table_name="lab_parameters")
    op.drop_table("lab_parameters")

    op.drop_index("ix_lab_tests_module_status", table_name="lab_tests")
    op.drop_table("lab_tests")

    op.drop_index("ix_xray_findings_type_status", table_name="xray_findings")
    op.drop_table("xray_findings")

    op.drop_index("ix_xray_types_module_status", table_name="xray_types")
    op.drop_table("xray_types")

    op.drop_table("modules")
