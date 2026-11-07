# MIND-DM — Database Migration Strategy & Zero-Downtime Pipeline

**Document Identifier:** `V2-P10-MIG-01`  
**Version:** 1.0 (Authoritative Migration Protocol)  
**Tooling Stack:** Alembic 1.13+, SQLAlchemy 2.0+, PostgreSQL 16  
**Status:** Approved for Implementation  

---

## 1. Migration Philosophy & Zero-Downtime Invariants

In outpatient healthcare applications, database downtime during clinic hours ($07:00\text{ to }22:00\text{ IST}$) directly disrupts patient consultations and lab reviews. All database schema migrations must adhere to the **Expand/Contract Pattern**, guaranteeing zero-downtime deployments.

### Non-Negotiable Invariants
1. **Never Rename or Drop a Column in a Single Release:** Renaming a column causes immediate SQL exceptions for active container instances running the previous application version during rolling ECS updates.
2. **Never Add a Column with a Heavy Non-Null Default without Default Fast Path:** In PostgreSQL 11+, `ADD COLUMN ... DEFAULT` is instant unless using volatile functions. Volatile expressions must be backfilled asynchronously.
3. **Always Decouple Index Creation:** Heavy index creation must use `CREATE INDEX CONCURRENTLY` outside of migration transactions to prevent locking tables during consultations.
4. **Bidirectional Migration Scripts:** Every Alembic revision script MUST implement both `upgrade()` and a fully tested `downgrade()` function.

---

## 2. Four-Phase Expand/Contract Migration Lifecycle

```
+---------------------------------------------------------------------------------------+
| PHASE 1: EXPAND (Release N)                                                           |
| Add new nullable column or new table. Old application continues operating normally.   |
+---------------------------------------------------------------------------------------+
                                  │
                                  ▼
+---------------------------------------------------------------------------------------+
| PHASE 2: DUAL WRITE (Release N+1)                                                     |
| Application writes to both Old Column and New Column. Reads from Old Column.          |
+---------------------------------------------------------------------------------------+
                                  │
                                  ▼
+---------------------------------------------------------------------------------------+
| PHASE 3: ASYNCHRONOUS BACKFILL                                                        |
| Background worker backfills historical data from Old Column to New Column in batches. |
+---------------------------------------------------------------------------------------+
                                  │
                                  ▼
+---------------------------------------------------------------------------------------+
| PHASE 4: CONTRACT (Release N+2)                                                       |
| Application reads and writes exclusively to New Column. Drop Old Column safely.       |
+---------------------------------------------------------------------------------------+
```

---

## 3. Alembic Migration Script Template & Structure

Migrations are organized chronologically in `src/mind_dm/data_platform/migrations/versions/`:

$$\text{Migration Filename} = \langle\text{YYYYMMDD}\rangle\text{\_}\langle\text{HHMM}\rangle\text{\_}\langle\text{slug}\rangle\text{.py}$$

```python
"""20261107_1200_create_canonical_data_model.py

Revision ID: 018f1a234b5c
Revises: None
Create Date: 2026-11-07 12:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '018f1a234b5c'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # 1. Create tenants table
    op.create_table(
        'tenants',
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('org_name', sa.String(150), nullable=False),
        sa.Column('clinic_registration_no', sa.String(100), nullable=False, unique=True),
        sa.Column('address', sa.Text(), nullable=False),
        sa.Column('default_timezone', sa.String(50), nullable=False, server_default='Asia/Kolkata'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('TRUE')),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('NOW()'))
    )

    # 2. Create patients table with RLS
    op.create_table(
        'patients',
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tenants.tenant_id', ondelete='RESTRICT'), nullable=False),
        sa.Column('full_name', sa.String(150), nullable=False),
        sa.Column('year_of_birth', sa.Integer(), nullable=False),
        sa.Column('biological_sex', sa.String(20), nullable=False),
        sa.Column('phone_hash', sa.CHAR(64), nullable=False),
        sa.Column('status', sa.String(30), nullable=False, server_default='ACTIVE'),
        sa.Column('merged_into_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('patients.patient_id'), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('NOW()'))
    )
    
    # Enable Row-Level Security
    op.execute("ALTER TABLE patients ENABLE ROW LEVEL SECURITY;")
    op.execute("""
        CREATE POLICY tenant_isolation_patients ON patients
        FOR ALL TO mind_dm_app
        USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::UUID)
        WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::UUID);
    """)

def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS tenant_isolation_patients ON patients;")
    op.drop_table('patients')
    op.drop_table('tenants')
```

---

## 4. Automated Migration Verification in CI/CD

Before any pull request modifying database schemas can merge:
1. **Fresh Migration Test:** CI starts a temporary PostgreSQL 16 container, applies all migrations (`alembic upgrade head`), and verifies zero errors.
2. **Idempotency & Downgrade Test:** CI executes `alembic downgrade base` and verifies that all tables and policies drop cleanly without leftover artifacts.
3. **Re-Upgrade Test:** CI re-executes `alembic upgrade head` and runs the complete 338-test test suite (`py -3.12 -m pytest tests/`).
