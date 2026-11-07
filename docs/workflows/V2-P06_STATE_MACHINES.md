# MIND-DM — System State Machines & Transition Models

**Document Identifier:** `V2-P06-STATE-01`  
**Version:** 1.0 (Authoritative Lifecycle Specifications)  
**Standard Compliance:** UML 2.5 State Machines, ISO/IEC 12207  
**Status:** Approved for System Implementation  

---

## 1. Overview of Core Entities & Lifecycle Principles

MIND-DM enforces deterministic state transitions across all data objects. State machines are implemented via database check constraints, immutable event streams, and server-side state transition guards to prevent illegal states (e.g., executing a merge on a soft-deleted record, or editing an encounter after cryptographic signing).

This specification details state machines for seven primary entity lifecycles:
1. **Patient Master Entity** (`PatientLifecycle`)
2. **Data Ingestion Batch** (`IngestionBatchLifecycle`)
3. **Laboratory Observation Record** (`ObservationLifecycle`)
4. **5-Tier Medication Event** (`MedicationEventLifecycle`)
5. **Clinical Consultation Encounter** (`EncounterLifecycle`)
6. **Clinical Decision Support (CDS) Warning** (`CdsWarningLifecycle`)
7. **DPDP Data Subject Rights Request** (`SubjectRightsLifecycle`)

---

## 2. State Machine Specifications

### 2.1 Patient Master Entity Lifecycle

The patient record governs identity continuity, tenant isolation, and duplicate resolution.

```mermaid
stateDiagram-v2
    [*] --> DRAFT : Initiation of Intake
    DRAFT --> ACTIVE : Demographics Validated & Consent Purpose A Granted
    DRAFT --> ABANDONED : Intake Discontinued (>24h)
    
    ACTIVE --> FLAGGED_FOR_MERGE : Probable Duplicate Detected (Score >= 0.70)
    FLAGGED_FOR_MERGE --> ACTIVE : Clinician Marks as Distinct
    FLAGGED_FOR_MERGE --> MERGED : Clinician Approves Atomic Merge
    
    ACTIVE --> SUSPENDED : Temporary Administrative Hold / Patient Request
    SUSPENDED --> ACTIVE : Reactivated by Admin
    
    ACTIVE --> ANONYMIZED : DPDP Right to Erasure Fulfilled (Clinical Retained)
    MERGED --> [*] : Archived & Resolves to Primary
    ANONYMIZED --> [*] : Permanent Cryptographic Anonymization
    ABANDONED --> [*] : Purged by Cleanup Worker
```

#### State Definitions & Transition Table

| Source State | Target State | Event / Trigger | Guard Condition | Transition Action |
|:---|:---|:---|:---|:---|
| `[*]` | `DRAFT` | Intake Form Opened | Valid tenant session | Generate draft UUIDv4 |
| `DRAFT` | `ACTIVE` | `SUBMIT_REGISTRATION` | Valid phone hash + Purpose A consent granted | Insert master patient record; fire `PATIENT_REGISTERED` audit |
| `DRAFT` | `ABANDONED` | `TIMEOUT_CLEANUP` | Age $>24\text{ hours}$ in DRAFT | Delete incomplete draft row |
| `ACTIVE` | `FLAGGED_FOR_MERGE` | `DUPLICATE_FLAGGED` | Similarity score $\ge 0.70$ | Add to merge queue; send notice to clinician |
| `FLAGGED_FOR_MERGE` | `ACTIVE` | `MARK_DISTINCT` | Re-authenticated RMP or Admin | Insert non-duplicate constraint |
| `FLAGGED_FOR_MERGE` | `MERGED` | `CONFIRM_MERGE` | Re-authenticated RMP; Target record is `ACTIVE` | Re-link child foreign keys; set `merged_into_id`; log audit |
| `ACTIVE` | `SUSPENDED` | `SUSPEND_PATIENT` | Clinic Admin authority | Halt outgoing alerts and appointments |
| `SUSPENDED` | `ACTIVE` | `REINSTATE_PATIENT` | Clinic Admin authority | Restore active status |
| `ACTIVE` | `ANONYMIZED` | `DPDP_ERASURE` | Validated DPDP erasure request | Salt & hash PII; strip identifiers; retain clinical telemetry |

---

### 2.2 Data Ingestion Batch Lifecycle

Controls batch lab uploads (CSV, JSON, PDF) with atomic rollback and quarantine capabilities.

```mermaid
stateDiagram-v2
    [*] --> STAGED : File Uploaded & SHA-256 Calculated
    STAGED --> PARSING : Ingestion Worker Starts Processing
    
    PARSING --> VALIDATING : Row Parsing Complete
    PARSING --> FAILED : Unrecoverable File / Schema Parse Error
    
    VALIDATING --> COMMITTED : 100% Rows Pass Bounds & Normalization
    VALIDATING --> PARTIALLY_QUARANTINED : >=1 Rows Out-of-Bounds or Malformed
    
    PARTIALLY_QUARANTINED --> COMMITTED : All Quarantined Rows Resolved / Cleaned
    PARTIALLY_QUARANTINED --> REVERTED : User Triggers Batch Revert (<24h)
    COMMITTED --> REVERTED : User Triggers Rollback (<24h Window)
    
    FAILED --> [*] : Logged with Error Details
    REVERTED --> [*] : All Ingested Records Cascade-Deleted
    COMMITTED --> ARCHIVED : Retention Period Reached
```

#### State Definitions & Transition Table

| Source State | Target State | Event / Trigger | Guard Condition | Transition Action |
|:---|:---|:---|:---|:---|
| `[*]` | `STAGED` | `FILE_UPLOAD_COMPLETE` | SHA-256 computed; Storage write OK | Insert `ingestion_batches` record |
| `STAGED` | `PARSING` | `START_BATCH_JOB` | Background worker acquires lease | Set `started_at` timestamp |
| `PARSING` | `VALIDATING` | `ROWS_EXTRACTED` | Non-empty rows extracted | Begin row-by-row boundary validation |
| `PARSING` | `FAILED` | `PARSE_EXCEPTION` | Corrupt format or encryption error | Log error; retain raw file in quarantine vault |
| `VALIDATING` | `COMMITTED` | `VALIDATION_PASSED` | Quarantine row count $= 0$ | Atomic commit to `observations`; update timeline cache |
| `VALIDATING` | `PARTIALLY_QUARANTINED`| `ROW_ERROR_DETECTED` | Quarantine row count $> 0$ | Route corrupt rows to `quarantined_observations` |
| `PARTIALLY_QUARANTINED`| `COMMITTED` | `QUARANTINE_RESOLVED`| Remaining quarantined rows $= 0$ | Promote corrected rows; update batch status |
| `COMMITTED` | `REVERTED` | `TRIGGER_ROLLBACK` | Elapsed time since commit $<24\text{ hours}$ | Cascade delete observations where `batch_id = current`; log audit |

---

### 2.3 Laboratory Observation Record Lifecycle

Ensures dual representation (raw vs canonical) and non-destructive error handling.

```mermaid
stateDiagram-v2
    [*] --> INGESTED : Ingestion Engine Parses Lab Row
    INGESTED --> NORMALIZED : Converted to Canonical SI Unit (mg/dL, etc.)
    INGESTED --> QUARANTINED : Physiological Outlier or Unrecognized Unit
    
    QUARANTINED --> NORMALIZED : Staff Manually Reconciles / Corrects Unit
    QUARANTINED --> REJECTED : Staff Discards Corrupt Row
    
    NORMALIZED --> ACTIVE : Committed to Clinical Timeline
    ACTIVE --> FLAGGED_DISPUTED : Clinician Flags for Lab Verification
    FLAGGED_DISPUTED --> ACTIVE : Re-verified by Diagnostic Center
    FLAGGED_DISPUTED --> SUPERSEDED : Corrected Replacement Lab Issued
    
    ACTIVE --> SUPERSEDED : Amended Lab Result Received from Source
    ACTIVE --> DELETED_ROLLBACK : Parent Ingestion Batch Reverted
    
    REJECTED --> [*] : Preserved in Quarantine History
    SUPERSEDED --> [*] : Preserved in Version History (Immutable)
    DELETED_ROLLBACK --> [*] : Purged via Batch Rollback
```

---

### 2.4 5-Tier Medication Event Lifecycle

Preserves semantic integrity across the five medication tiers without conflation.

```mermaid
stateDiagram-v2
    [*] --> LOGGED : Event Created with Mandatory Tier Tag
    
    LOGGED --> ACTIVE : Prescription / Refill / Intake Confirmed
    ACTIVE --> FLAGGED_DISCORDANT : Patient Self-Report Differs from Order
    FLAGGED_DISCORDANT --> ACTIVE : Clinician Reconciles Discordance
    
    ACTIVE --> DISCONTINUED : Clinician Stops Therapy
    ACTIVE --> COMPLETED : Prescribed Days of Supply Expired
    ACTIVE --> SUPERSEDED : Dose or Brand Adjusted by Clinician
    
    DISCONTINUED --> [*] : Retained in Longitudinal Timeline
    COMPLETED --> [*] : Retained for Adherence PDC Calculation
    SUPERSEDED --> [*] : Retained for Historical Dosage Trajectory
```

#### Key Invariants for Medication Lifecycle
1. **Tier Immutability:** An event recorded as `DISPENSING_REFILL` (Tier 2) can NEVER be retroactively converted to `PRESCRIPTION_ORDER` (Tier 1).
2. **PDC Calculation Exclusion:** Only Tier 2 (`DISPENSING_REFILL`) records contribute to formal Proportion of Days Covered metrics. Self-reports (Tier 4) are displayed as qualitative overlays.
3. **Non-Destructive Dose Changes:** When a doctor changes Metformin from 500mg BD to 1000mg BD, the 500mg record transitions to `SUPERSEDED` with `end_date = change_date`; it is never overwritten or deleted.

---

### 2.5 Clinical Consultation Encounter Lifecycle

Governs clinician workflow during the 6–10 minute outpatient consultation.

```mermaid
stateDiagram-v2
    [*] --> SCHEDULED : Patient Checked In at Front Desk
    SCHEDULED --> IN_PROGRESS : Clinician Opens Patient Chart
    
    IN_PROGRESS --> REVIEWED : 30s Longitudinal Summary & Labs Inspected
    REVIEWED --> DOCUMENTED : Notes, Impression & Advice Entered
    
    DOCUMENTED --> SIGNED : Clinician Signs Encounter (Cryptographic Seal)
    SIGNED --> AMENDED : Addendum Added by RMP (Original Locked)
    
    SCHEDULED --> NO_SHOW : Patient Leaves Before Consultation
    IN_PROGRESS --> CANCELLED : Consultation Aborted Before Review
    
    SIGNED --> [*] : Immutable Clinical Legal Record
    AMENDED --> [*] : Addendum Chained to Original
```

---

### 2.6 Clinical Safety Warning & CDS Lifecycle

Governs assistive, non-device clinical decision support alerts in Tier 2 mode.

```mermaid
stateDiagram-v2
    [*] --> EVALUATING : Timeline Loaded by Clinician
    
    EVALUATING --> SILENT_SHADOW : Tier 1 Active (Shadow Research Mode)
    EVALUATING --> ABSTAINED : Data Insufficient for Conformal Guarantee
    EVALUATING --> GENERATED : Risk Exceeds Calibrated Deterioration Bound
    
    GENERATED --> DISPLAYED : Rendered with Non-Device Disclaimer & 90% CI
    DISPLAYED --> ACKNOWLEDGED : Clinician Reviews & Acknowledges Alert
    DISPLAYED --> DISMISSED : Clinician Dismisses with Explicit Rationale
    DISPLAYED --> TIMED_OUT : Consultation Closed Without Action
    
    SILENT_SHADOW --> [*] : Saved to Research Evaluation Log
    ABSTAINED --> [*] : Neutral Notification Rendered
    ACKNOWLEDGED --> [*] : Saved with Action Timestamp
    DISMISSED --> [*] : Saved with Clinical Override Rationale
```

---

### 2.7 DPDP Data Subject Rights Request Lifecycle

Governs compliance with the 72-hour statutory turnaround under the Digital Personal Data Protection Act 2023.

```mermaid
stateDiagram-v2
    [*] --> RECEIVED : Request Logged (Access / Correction / Erasure)
    RECEIVED --> IDENTITY_VERIFYING : Checking ID / Authorization Mandate
    
    IDENTITY_VERIFYING --> REJECTED : Identity Verification Failed
    IDENTITY_VERIFYING --> PROCESSING : Identity Verified within 12h
    
    PROCESSING --> ASSEMBLED : Clinical Export / Pseudonymization Complete
    ASSEMBLED --> DISPATCHED : Encrypted Package Delivered to Principal
    
    DISPATCHED --> FULFILLED : Acknowledgment Received (Within 72h SLA)
    PROCESSING --> SLA_BREACHED : Clock Exceeds 72 Hours (Escalated to DPO)
    SLA_BREACHED --> FULFILLED : Emergency Fulfillment & Incident Report
    
    REJECTED --> [*] : Preserved with Rejection Grounds
    FULFILLED --> [*] : Archived in DPDP Compliance Ledger
```
