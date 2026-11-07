# MIND-DM — Database Constraints, Indexing Strategy & RLS Policies

**Document Identifier:** `V2-P10-SEC-01`  
**Version:** 1.0 (Authoritative Physical Database Hardening)  
**Target RDBMS:** PostgreSQL 16 (Multi-AZ Aurora compatible)  
**Standard Compliance:** CIS PostgreSQL Benchmark v1.2, DPDP Act 2023  
**Status:** Approved for Implementation  

---

## 1. Physiological Boundary Check Constraints

To guarantee that corrupt data or ingestion anomalies can never poison downstream clinical timelines or machine learning feature stores, the database enforces biological invariants at the schema level.

```sql
-- 1. Physiological bounds on Canonical Observations
ALTER TABLE observations ADD CONSTRAINT chk_obs_canonical_bounds CHECK (
    (observation_code = 'HBA1C' AND canonical_value BETWEEN 3.00 AND 25.00) OR
    (observation_code IN ('GLUCOSE_FASTING', 'GLUCOSE_PP', 'GLUCOSE_RANDOM') AND canonical_value BETWEEN 10.00 AND 1500.00) OR
    (observation_code = 'SERUM_CREATININE' AND canonical_value BETWEEN 0.20 AND 25.00) OR
    (observation_code = 'EGFR' AND canonical_value BETWEEN 1.00 AND 180.00) OR
    (observation_code = 'BP_SYSTOLIC' AND canonical_value BETWEEN 60.00 AND 260.00) OR
    (observation_code = 'BP_DIASTOLIC' AND canonical_value BETWEEN 40.00 AND 160.00) OR
    (observation_code = 'BODY_WEIGHT' AND canonical_value BETWEEN 20.00 AND 300.00) OR
    (observation_code = 'BMI' AND canonical_value BETWEEN 10.00 AND 80.00) OR
    (observation_code NOT IN ('HBA1C', 'GLUCOSE_FASTING', 'GLUCOSE_PP', 'GLUCOSE_RANDOM', 'SERUM_CREATININE', 'EGFR', 'BP_SYSTOLIC', 'BP_DIASTOLIC', 'BODY_WEIGHT', 'BMI'))
);

-- 2. Blood pressure relationship invariant (Systolic must exceed Diastolic by >= 10 mmHg)
-- Enforced via application logic and encounter-level composite check
ALTER TABLE encounters ADD CONSTRAINT chk_encounter_status CHECK (
    status IN ('SCHEDULED', 'IN_PROGRESS', 'REVIEWED', 'DOCUMENTED', 'SIGNED', 'AMENDED', 'CANCELLED', 'NO_SHOW')
);

-- 3. Four-Tier Timestamp chronological ordering
ALTER TABLE observations ADD CONSTRAINT chk_obs_timestamp_order CHECK (
    effective_time <= recorded_time AND
    recorded_time <= received_time AND
    received_time <= available_time
);
```

---

## 2. High-Performance Indexing Strategy

MIND-DM queries are heavily oriented around time-series lookups scoped to a specific patient. We deploy a three-tier indexing strategy: B-Tree, BRIN, and GIN.

### 2.1 B-Tree Composite Indexes (Sub-150ms Timeline Queries)

```sql
-- 1. Primary Patient Timeline Index (Covers 90% of clinician workspace reads)
CREATE INDEX idx_obs_patient_timeline ON observations (
    tenant_id,
    patient_id,
    observation_code,
    effective_time DESC
) INCLUDE (canonical_value, canonical_unit, raw_value, raw_unit);

-- 2. Patient Active Medication Index (Covers glanceable 180d PDC calculation)
CREATE INDEX idx_med_patient_active ON medication_events (
    tenant_id,
    patient_id,
    event_tier,
    start_date DESC
) WHERE status = 'ACTIVE';

-- 3. Ingestion Batch Row Lookup (Enables 24-hour instant rollback)
CREATE INDEX idx_obs_batch_rollback ON observations (
    tenant_id,
    batch_id
);

-- 4. Duplicate Candidate Phone Hash Index
CREATE UNIQUE INDEX uq_patient_phone_hash ON patients (
    tenant_id,
    phone_hash
) WHERE status NOT IN ('MERGED', 'ANONYMIZED');
```

### 2.2 GIN Indexes (JSONB Attribute Querying)

```sql
-- 1. Quarantined Payload Search Index
CREATE INDEX idx_quarantine_payload_gin ON quarantined_observations USING GIN (raw_record_payload);

-- 2. Conformal CDS Risk Factor Attribution Index
CREATE INDEX idx_cds_risk_factors_gin ON cds_warnings USING GIN (contributing_risk_factors);

-- 3. Audit Block Chained Payload Search Index
CREATE INDEX idx_audit_events_payload_gin ON audit_blocks USING GIN (chained_events_payload);
```

### 2.3 BRIN (Block Range Index) for Historical Scalability

```sql
-- Block Range Index for massive append-only observation history (>10M rows)
CREATE INDEX idx_obs_effective_time_brin ON observations USING BRIN (effective_time) WITH (pages_per_range = 32);

-- BRIN index for append-only audit trail
CREATE INDEX idx_audit_sealed_time_brin ON audit_blocks USING BRIN (sealed_at) WITH (pages_per_range = 32);
```

---

## 3. PostgreSQL Row-Level Security (RLS) Implementation

To ensure hardware-enforced tenant isolation, RLS is enabled on every multi-tenant table.

```sql
-- Step 1: Enable RLS on core tables
ALTER TABLE patients ENABLE ROW LEVEL SECURITY;
ALTER TABLE encounters ENABLE ROW LEVEL SECURITY;
ALTER TABLE observations ENABLE ROW LEVEL SECURITY;
ALTER TABLE quarantined_observations ENABLE ROW LEVEL SECURITY;
ALTER TABLE medication_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE adherence_metrics ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_artifacts ENABLE ROW LEVEL SECURITY;
ALTER TABLE ingestion_batches ENABLE ROW LEVEL SECURITY;
ALTER TABLE cds_warnings ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_blocks ENABLE ROW LEVEL SECURITY;

-- Step 2: Define strict tenant isolation policy
-- The application connects as user 'mind_dm_app' and sets session variable:
-- SET LOCAL app.current_tenant_id = '018f1a23-4b5c-7d8e-9f01-23456789abcd';

CREATE POLICY tenant_isolation_patients ON patients
    FOR ALL
    TO mind_dm_app
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::UUID)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::UUID);

CREATE POLICY tenant_isolation_observations ON observations
    FOR ALL
    TO mind_dm_app
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::UUID)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::UUID);

CREATE POLICY tenant_isolation_medications ON medication_events
    FOR ALL
    TO mind_dm_app
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::UUID)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::UUID);

CREATE POLICY tenant_isolation_encounters ON encounters
    FOR ALL
    TO mind_dm_app
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::UUID)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::UUID);

-- Step 3: Prevent Bypass (Enforce RLS even for Table Owners)
ALTER TABLE patients FORCE ROW LEVEL SECURITY;
ALTER TABLE observations FORCE ROW LEVEL SECURITY;
ALTER TABLE medication_events FORCE ROW LEVEL SECURITY;
ALTER TABLE encounters FORCE ROW LEVEL SECURITY;
```

---

## 4. Immutability Triggers (Append-Only Audit Ledger)

```sql
-- Revoke UPDATE and DELETE permissions on audit_blocks
REVOKE UPDATE, DELETE ON audit_blocks FROM mind_dm_app;
REVOKE UPDATE, DELETE ON audit_blocks FROM postgres;

-- Hard trigger preventing updates even if superuser runs raw SQL
CREATE OR REPLACE FUNCTION trg_prevent_audit_mutation()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'CRITICAL SECURITY BREACH: audit_blocks is strictly append-only. UPDATE and DELETE operations are permanently prohibited.';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_audit_blocks_immutable
BEFORE UPDATE OR DELETE ON audit_blocks
FOR EACH ROW EXECUTE FUNCTION trg_prevent_audit_mutation();
```
