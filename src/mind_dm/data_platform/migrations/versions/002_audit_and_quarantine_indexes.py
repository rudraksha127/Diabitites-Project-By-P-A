"""Add audit ledger and quarantine management tables.

Revision ID: 002_audit_quarantine
Revises: 001_canonical
Create Date: 2026-11-08 13:00:00

Conforms to V2-P37 chained audit ledger and V2-P39 zero-silent-drop quarantine invariants.
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "002_audit_quarantine"
down_revision: Union[str, None] = "001_canonical"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Chained tamper-evident audit ledger
    op.create_table(
        "chained_audit_ledger",
        sa.Column("sequence_num", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("user_id", sa.String(64), nullable=False),
        sa.Column("action", sa.String(64), nullable=False),
        sa.Column("resource_type", sa.String(64), nullable=False),
        sa.Column("resource_id", sa.String(64), nullable=False),
        sa.Column("prev_entry_hash", sa.String(64), nullable=False),
        sa.Column("entry_hash", sa.String(64), nullable=False),
        sa.Column("timestamp_utc", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_audit_tenant_seq", "chained_audit_ledger", ["tenant_id", "sequence_num"])

    # 2. Medication / Ingestion Quarantine Table
    op.create_table(
        "quarantine_records",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("batch_id", sa.String(64), nullable=False),
        sa.Column("source_filename", sa.String(255), nullable=False),
        sa.Column("reason_code", sa.String(64), nullable=False),
        sa.Column("raw_payload_masked", sa.Text(), nullable=False),
        sa.Column("status", sa.String(32), server_default="QUARANTINED", nullable=False),
        sa.Column("resolution_rationale", sa.Text(), nullable=True),
        sa.Column("resolved_by", sa.String(64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_quarantine_tenant_batch", "quarantine_records", ["tenant_id", "batch_id"])


def downgrade() -> None:
    op.drop_table("quarantine_records")
    op.drop_table("chained_audit_ledger")
