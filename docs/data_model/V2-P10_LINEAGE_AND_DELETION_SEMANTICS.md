# MIND-DM — Data Lineage & Deletion Semantics Specification

**Document Identifier:** `V2-P10-LIN-01`  
**Version:** 1.0 (Authoritative Lifecycle & Traceability Model)  
**Standard Compliance:** W3C PROV-O (Provenance Ontology), DPDP Act 2023  
**Status:** Approved for Implementation  

---

## 1. End-to-End Data Lineage Architecture

Every clinical insight, trajectory curve point, and CDS warning displayed in MIND-DM can be traced backwards through an unbroken chain of cryptographic provenance to its originating physical document or point-of-care event.

```mermaid
flowchart LR
    subgraph S1 [Physical Source]
        P1[Physical Blood Sample] --> L1[Diagnostic Lab: Dr. Lal PathLabs]
        L1 --> D1[Certified Lab PDF Report]
    end

    subgraph S2 [Ingestion & Vault]
        D1 --> A1[source_artifacts: SHA-256 Hash]
        A1 --> B1[ingestion_batches: Parse & Validate]
    end

    subgraph S3 [Canonical Storage]
        B1 --> O1[observations: Dual SI + Raw String]
        B1 --> Q1[quarantined_observations: Corrupt Outliers]
    end

    subgraph S4 [Clinical Processing]
        O1 --> T1[Timeline Assembly: Polars Engine]
        O1 --> C1[Conformal CDS Engine: LightGBM]
    end

    subgraph S5 [Clinician Workspace]
        T1 --> UI1[Interactive SVG Trajectory Canvas]
        C1 --> W1[Assistive Warning Card: 90% CI]
        UI1 --> M1[Click-to-Provenance Popover Modal]
        M1 -.->|References SHA-256| A1
    end
```

---

## 2. Deletion Semantics Taxonomy

To ensure data integrity, legal compliance, and operational recovery, MIND-DM enforces four mutually exclusive deletion semantics:

| Deletion Semantic | Definition & Mechanism | Target Tables | Reversibility | Regulatory Justification |
|:---|:---|:---|:---:|:---|
| **WORM (Write Once, Read Many)** | Zero `UPDATE` or `DELETE` permitted. Physically enforced by database triggers and revoked SQL privileges. | `audit_blocks` | **Irreversible** | ISO 27001, DPDP Act compliance auditability. |
| **Atomic Cascade Deletion (Rollback)** | Complete physical `DELETE` within an atomic transaction. Purges staged rows upon batch failure or user rollback within 24 hours. | `ingestion_batches`, `observations`, `quarantined_observations` | **Irreversible** | Prevents orphaned data when user uploads incorrect file. |
| **Statutory Pseudonymization** | Personal identifiers (Name, Phone, Email) are overwritten with salt hashes; clinical records are detached and retained. | `patients`, `patient_identifiers` | **Irreversible** | Reconciles DPDP Right to Erasure with NMC 3-Year Record Retention rule. |
| **Logical Soft Delete (State Transition)** | Record is retained in database; `status` column updates to `MERGED` or `SUPERSEDED`. Excluded from standard application queries. | `patients`, `medication_events`, `encounters` | **Fully Reversible** | Preserves historical therapy changes and duplicate merge reversal. |

---

## 3. Batch Rollback Cascade Protocol (Zero Orphaned Records)

When a Care Coordinator or Clinic Admin triggers a batch rollback within the 24-hour statutory window:

```sql
BEGIN TRANSACTION;

-- 1. Verify batch belongs to tenant and was committed < 24 hours ago
SELECT batch_id FROM ingestion_batches 
WHERE batch_id = :target_batch_id 
  AND tenant_id = :current_tenant_id 
  AND batch_status IN ('COMMITTED', 'PARTIALLY_QUARANTINED')
  AND committed_at >= NOW() - INTERVAL '24 hours'
FOR UPDATE;

-- 2. Cascade delete all child observations produced by this batch
DELETE FROM observations 
WHERE batch_id = :target_batch_id 
  AND tenant_id = :current_tenant_id;

-- 3. Cascade delete any remaining quarantined rows from this batch
DELETE FROM quarantined_observations 
WHERE batch_id = :target_batch_id 
  AND tenant_id = :current_tenant_id;

-- 4. Mark batch status as REVERTED with timestamp
UPDATE ingestion_batches 
SET batch_status = 'REVERTED', reverted_at = NOW() 
WHERE batch_id = :target_batch_id;

-- 5. Purge Redis timeline cache for all patients affected by this batch
-- (Triggered via Redis DEL cache:tenant_id:patient_id:*)

-- 6. Log immutable audit trail
INSERT INTO audit_blocks (tenant_id, chained_events_payload) 
VALUES (:current_tenant_id, jsonb_build_object('event', 'BATCH_REVERTED', 'batch_id', :target_batch_id, 'actor', :actor_id));

COMMIT TRANSACTION;
```
