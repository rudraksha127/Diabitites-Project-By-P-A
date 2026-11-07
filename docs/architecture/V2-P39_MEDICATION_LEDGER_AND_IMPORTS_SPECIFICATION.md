# V2-P39 Specification: Medication Ledger, Evidence Taxonomy, and Controlled Batch Imports

**Module:** `src/mind_dm/medications/`  
**API Prefix:** `/api/v1/medications` & `/api/v1/patients/{patient_id}/medications`  
**Phase:** 6 — Application Foundation, QA & Pilot Launch (`V2-P39`)  
**Status:** APPROVED & VERIFIED  
**Decision Reference:** ADR-023 (Decision D-034)  
**Acceptance Gate:** *"No prescription-as-ingestion inference; idempotent import; uncertain records quarantined."*

---

## 1. System Architecture Overview

The MIND-DM Medication Ledger provides an evidentiary longitudinal record of pharmacological therapies for Type 2 Diabetes patients. It bridges disparate external sources—ranging from hospital EHR outpatient prescriptions, pharmacy fulfillment slips, and batch CSV imports to patient diary recalls and standardized adherence questionnaires.

```mermaid
flowchart TD
    A["Raw Clinical CSV / EHR Feed"] --> B["Intelligent Header Auto-Detector"]
    B --> C["Field Mapping & Validation Engine"]
    C -->|Valid Row| D["Deterministic Idempotency Check"]
    C -->|Malformed / Uncertain Row| E["Zero-Silent-Drop Quarantine Queue"]
    D -->|New Record| F["Canonical Medication Ledger (4-Tier Timestamps)"]
    D -->|Duplicate Record| G["Duplicate Suppressed (Count Incremented)"]
    E --> H["Clinician / Admin Review & Reconciliation UI"]
    H -->|Correct & Ingest| F
    H -->|Dismiss with Justification| I["Dismissed State + SHA-256 Audit Entry"]
    F --> J["Longitudinal Consultation UI & Multimodal Temporal Fusion"]
```

---

## 2. Evidence Taxonomy & Hierarchy

All events adhere strictly to the 8-class evidence taxonomy mapped to the 5-tier hierarchy:

| Event Type | Evidence Tier | Description | Active by Default | Ingestion Inferred? |
| :--- | :--- | :--- | :--- | :--- |
| `PRESCRIPTION_ORDER` | `1_PRESCRIPTION` | Physician clinical prescription or e-order issued | Yes | **False (Invariant)** |
| `REGIMEN_START` | `1_PRESCRIPTION` | Scheduled or initiated drug regimen start | Yes | **False (Invariant)** |
| `DOSE_CHANGE` | `1_PRESCRIPTION` | Titration or frequency adjustment | Yes | **False (Invariant)** |
| `DISCONTINUATION` | `1_PRESCRIPTION` | Deprescribing or clinical stop order | No (Deactivates prior active regimens) | **False (Invariant)** |
| `DISPENSING` | `2_DISPENSING` | Pharmacy fulfillment or claims dispensing | Yes | **False (Invariant)** |
| `ADMINISTRATION` | `3_ADMINISTRATION` | Bedside nurse or verified direct observation | Yes | True (Observed) |
| `SELF_REPORT` | `4_SELF_REPORT` | Patient recall, diary, or reported missed dose | Yes | No (Reported only) |
| `ADHERENCE_INSTRUMENT`| `4_SELF_REPORT` | Validated adherence score (MARS-5, MMAS-8) | Yes | No (Instrument score) |

---

## 3. Invariants & Business Rules

### Rule `BR-MED-001`: Anti-Prescription-as-Ingestion Invariant
Under no circumstances may the system automatically derive, infer, or label biological drug ingestion from a prescription (`PRESCRIPTION_ORDER`) or pharmacy claim (`DISPENSING`). The field `is_inferred_ingestion` is hardcoded to `False` for these event types.

### Rule `BR-MED-002`: Idempotent Batch Ingestion
Batch imports compute an SHA-256 idempotency key:
$$\text{Key} = \text{SHA256}(\text{tenant\_id} \parallel \text{patient\_id} \parallel \text{med\_name} \parallel \text{event\_type} \parallel \text{effective\_time} \parallel \text{dose})$$
Re-submitting the identical CSV or encountering repeated rows within a batch does not generate redundant records.

### Rule `BR-MED-003`: Zero Silent Drops & Quarantine
Any row failing validation (missing patient ID, missing drug name, unparseable timestamp, negative dose, unrecognized event type) is stored in the quarantine table (`QuarantinedRecordResponse`) with an explicit machine-readable `reason_code` (`MISSING_PATIENT_ID`, `MISSING_MEDICATION_NAME`, `INVALID_TIMESTAMP`, `INVALID_DOSE_VALUE`, `UNRECOGNIZED_EVENT_TYPE`).

### Rule `BR-MED-004`: Auditable Quarantine Reconciliation
Only authenticated users with `ROLE_CLINICIAN_RMP` or `ROLE_CLINIC_ADMIN` can reconcile or dismiss quarantined records. Both operations require documented clinical rationale ($\ge 5$ characters) and write immutable SHA-256 chained audit entries to the audit ledger.

---

## 4. REST API Contract

| Method | Endpoint | Allowed Roles | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/patients/{id}/medications` | Any Authenticated | Retrieve patient longitudinal medication ledger |
| `POST` | `/api/v1/patients/{id}/medications` | RMP, Admin, Staff | Record an individual medication event |
| `POST` | `/api/v1/medications/import/preview` | RMP, Admin, Staff | Preview CSV import, auto-detect mapping, and return counts |
| `POST` | `/api/v1/medications/import/execute` | RMP, Admin, Staff | Execute batch import with idempotency and quarantine |
| `GET` | `/api/v1/medications/import/jobs` | Any Authenticated | List batch import jobs for tenant |
| `GET` | `/api/v1/medications/import/jobs/{id}` | Any Authenticated | Get batch import job metrics and quarantined rows |
| `GET` | `/api/v1/medications/template` | Public / Any | Download standard CSV schema template |
| `POST` | `/api/v1/medications/quarantine/{id}/reconcile` | RMP, Admin | Reconcile or dismiss a quarantined record |

---

## 5. Non-Device CDS Watermark
Every API response and frontend view permanently incorporates:
- `is_diagnostic: false`
- Statutory warning banner citing US FDA 520(o) and CDSCO Medical Device Rules 2017.
