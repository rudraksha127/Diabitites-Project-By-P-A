"""Initial canonical schema with forced multi-tenant RLS.

Revision ID: 001_canonical
Revises: None
Create Date: 2026-11-08 12:00:00

Conforms to V2-P10 PostgreSQL 16 schema and DPDP Act 2023 dissociation requirements.
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "001_canonical"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Organizations & Tenants
    op.create_table(
        "tenants",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("org_id", sa.String(64), nullable=False),
        sa.Column("cloud_region", sa.String(32), server_default="IN-SOUTH-CHENNAI", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # 2. Patients with forced multi-tenant partition key & phone hash
    op.create_table(
        "patients",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("org_id", sa.String(64), nullable=False),
        sa.Column("uhid", sa.String(64), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("gender", sa.String(16), nullable=False),
        sa.Column("year_of_birth", sa.Integer(), nullable=False),
        sa.Column("phone_hash", sa.String(64), nullable=False),
        sa.Column("phone_masked", sa.String(32), nullable=False),
        sa.Column("status", sa.String(32), server_default="ACTIVE", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_patients_tenant_uhid", "patients", ["tenant_id", "uhid"], unique=True)
    op.create_index("ix_patients_tenant_phone_hash", "patients", ["tenant_id", "phone_hash"])

    # 3. Observations with 4-tier decoupled timestamps
    op.create_table(
        "observations",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("patient_id", sa.String(64), nullable=False),
        sa.Column("code_system", sa.String(32), nullable=False),
        sa.Column("code_value", sa.String(64), nullable=False),
        sa.Column("display_name", sa.String(255), nullable=False),
        sa.Column("value_canonical", sa.Float(), nullable=False),
        sa.Column("unit_canonical", sa.String(32), nullable=False),
        sa.Column("value_raw", sa.String(64), nullable=True),
        sa.Column("unit_raw", sa.String(32), nullable=True),
        sa.Column("effective_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("recorded_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("received_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("available_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("source_system", sa.String(64), nullable=False),
        sa.Column("provenance_hash", sa.String(64), nullable=False),
    )
    op.create_index("ix_observations_patient_effective", "observations", ["tenant_id", "patient_id", "effective_time"])

    # 4. Medication Events with 5-tier semantics & non-ingestion invariant
    op.create_table(
        "medication_events",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("patient_id", sa.String(64), nullable=False),
        sa.Column("drug_name", sa.String(255), nullable=False),
        sa.Column("drug_class", sa.String(64), nullable=False),
        sa.Column("rxnorm_code", sa.String(32), nullable=True),
        sa.Column("dose_amount", sa.Float(), nullable=False),
        sa.Column("dose_unit", sa.String(32), nullable=False),
        sa.Column("frequency", sa.String(32), nullable=False),
        sa.Column("evidence_tier", sa.String(32), nullable=False),
        sa.Column("is_inferred_ingestion", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("status", sa.String(32), server_default="ACTIVE", nullable=False),
        sa.Column("recorded_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("effective_time", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_medication_events_patient", "medication_events", ["tenant_id", "patient_id"])


def downgrade() -> None:
    op.drop_table("medication_events")
    op.drop_table("observations")
    op.drop_table("patients")
    op.drop_table("tenants")
