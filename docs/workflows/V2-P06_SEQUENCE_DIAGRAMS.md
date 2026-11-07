# MIND-DM — System Sequence Diagrams

**Document Identifier:** `V2-P06-SEQ-01`  
**Version:** 1.0 (Authoritative Interaction Architecture)  
**Standard Compliance:** UML 2.5 Sequence Diagrams, RFC 7519, DPDP Act 2023  
**Status:** Approved for System Implementation  

---

## 1. Overview & Service Architecture

These sequence diagrams capture temporal message passing, database transactions, authorization checks, and audit logging across the MIND-DM system components:
- **Client (Frontend Single Page Application):** React / TypeScript UI running in browser.
- **API Gateway & Auth Middleware:** Validates JWTs, resolves tenant isolation, enforces rate limits.
- **Application Services:** Ingestion Engine, Patient Registry, Medication Intelligence, Timeline Engine, CDS Risk Engine.
- **Persistence Layer:** PostgreSQL (RLS-enforced primary DB), Redis (Timeline cache & token blocklist), Object Storage (encrypted raw lab files).
- **Audit Ledger:** Append-only cryptographic HMAC-chained event sink.

---

## 2. Interaction Sequence Diagrams

### 2.1 Sequence 1: Batch Laboratory Import with Quarantine & Rollback

Illustrates atomic transaction handling, physiological range checks, quarantine routing, and user-initiated rollback.

```mermaid
sequenceDiagram
    autonumber
    actor Nurse as Care Coordinator
    participant UI as MIND-DM Frontend
    participant API as Ingestion API Gateway
    participant Worker as Ingestion Worker
    participant Storage as Encrypted S3/MinIO
    participant DB as PostgreSQL (RLS)
    participant Audit as Audit Ledger

    Nurse->>UI: Drags & drops Lab Export CSV (50 rows)
    UI->>UI: Computes SHA-256 Checksum
    UI->>API: POST /api/v1/ingestion/batches (File + Checksum)
    API->>API: Authenticate JWT & Extract tenant_id
    API->>Storage: Store Raw CSV in tenant_id/quarantine/
    API->>DB: INSERT INTO ingestion_batches (status='STAGED')
    API-->>UI: 202 Accepted (batch_id: b-101)
    
    API->>Worker: Enqueue Batch Task (b-101)
    Worker->>DB: UPDATE ingestion_batches SET status='VALIDATING'
    Worker->>Worker: Parse rows against canonical schema
    
    loop For Every Row (1 to 50)
        Worker->>Worker: Differentiate collection_time vs reported_time
        Worker->>Worker: Check physiological ranges (e.g. Glucose 10-1500 mg/dL)
        alt Row Valid (48 rows)
            Worker->>Worker: Normalize units to canonical SI (mmol/L -> mg/dL)
            Worker->>DB: INSERT INTO staged_observations (batch_id, canonical_data)
        else Row Invalid (2 rows: HbA1c 28.5%, Unit 'mg%')
            Worker->>DB: INSERT INTO quarantined_observations (batch_id, raw_row, error_code)
        end
    end
    
    Worker->>DB: UPDATE ingestion_batches SET status='PARTIALLY_QUARANTINED'
    Worker->>Audit: LOG_EVENT('BATCH_PROCESSED', {batch_id, clean: 48, quarantined: 2})
    
    Nurse->>UI: Refreshes Ingestion Dashboard
    UI->>API: GET /api/v1/ingestion/batches/b-101
    API->>DB: SELECT * FROM ingestion_batches WHERE id='b-101'
    API-->>UI: Returns status PARTIALLY_QUARANTINED with 2 errors
    
    alt Coordinator Decides to Rollback Upload
        Nurse->>UI: Clicks "Revert Entire Batch" (<24h window)
        UI->>API: POST /api/v1/ingestion/batches/b-101/rollback
        API->>DB: BEGIN TRANSACTION
        API->>DB: DELETE FROM staged_observations WHERE batch_id='b-101'
        API->>DB: DELETE FROM quarantined_observations WHERE batch_id='b-101'
        API->>DB: UPDATE ingestion_batches SET status='REVERTED'
        API->>DB: COMMIT TRANSACTION
        API->>Audit: LOG_EVENT('BATCH_REVERTED', {batch_id, rows_deleted: 50})
        API-->>UI: 200 OK (Batch Reverted Successfully)
        UI-->>Nurse: Displays green confirmation: "Batch cleanly reverted; zero records retained."
    end
```

---

### 2.2 Sequence 2: Pre-Consultation Clinician Review & Provenance Inspection

Demonstrates the sub-1.5 second longitudinal timeline assembly, one-click provenance audit popover, and encounter note signing.

```mermaid
sequenceDiagram
    autonumber
    actor Doctor as Clinician RMP
    participant UI as MIND-DM Clinician Canvas
    participant API as Clinical API Gateway
    participant Cache as Redis Timeline Cache
    participant DB as PostgreSQL (RLS)
    participant Audit as Audit Ledger

    Doctor->>UI: Clicks Patient "Ananya Sen, 52F" in Outpatient Queue
    UI->>API: GET /api/v1/patients/p-402/timeline?window_months=24
    API->>API: Verify JWT (Role: ROLE_CLINICIAN_RMP, tenant_id)
    API->>Cache: GET cache:p-402:timeline:24m
    
    alt Cache Miss
        Cache-->>API: nil
        API->>DB: SELECT * FROM observations WHERE patient_id='p-402' ORDER BY specimen_time ASC
        API->>DB: SELECT * FROM medication_events WHERE patient_id='p-402'
        API->>API: Calculate eGFR slope (CKD-EPI 2021) & 180-day PDC
        API->>Cache: SETEX cache:p-402:timeline:24m 900 (timeline_json)
    else Cache Hit
        Cache-->>API: Cached Timeline JSON (<15ms)
    end
    
    API->>Audit: LOG_EVENT('TIMELINE_ACCESSED', {patient_id: 'p-402', doctor_id})
    API-->>UI: 200 OK (Timeline Data + Signatures)
    UI->>UI: Renders Interactive Canvas in 1.1s (HbA1c, eGFR, BP, Medication Ledger)
    
    Doctor->>UI: Clicks on anomalous HbA1c node (10.2% on 2026-03-12)
    UI->>API: GET /api/v1/observations/obs-892/provenance
    API->>DB: SELECT raw_value, raw_unit, source_lab_name, lab_reported_time, document_id FROM observations WHERE id='obs-892'
    API-->>UI: Returns Raw Provenance Metadata
    UI-->>Doctor: Renders Modal: "Dr. Lal PathLabs, Collected: 12-Mar-2026, Raw: 10.2 %, Certified by Dr. R. Verma"
    
    Doctor->>UI: Enters Encounter Note: "Sub-optimal control. Non-adherent to Glimepiride. Reinforced counseling."
    Doctor->>UI: Clicks "Sign & Finalize Encounter"
    UI->>API: POST /api/v1/encounters/enc-102/sign (Note + Review Summary)
    API->>DB: INSERT INTO encounters (status='SIGNED', sealed_at=NOW())
    API->>Audit: LOG_EVENT('ENCOUNTER_SIGNED', {encounter_id: 'enc-102', patient_id: 'p-402'})
    API-->>UI: 200 OK (Encounter Cryptographically Sealed)
    UI-->>Doctor: Checkmark: "Encounter signed and archived."
```

---

### 2.3 Sequence 3: Conformal CDS Risk Warning Evaluation & Acknowledgment

Demonstrates non-device decision support boundaries, conformal prediction interval generation, statutory disclaimers, and physician acknowledgment.

```mermaid
sequenceDiagram
    autonumber
    actor Doctor as Clinician RMP
    participant UI as MIND-DM Clinician Canvas
    participant Gateway as API Gateway
    participant CDSEngine as Conformal CDS Service
    participant ModelRegistry as Model Registry
    participant DB as PostgreSQL (RLS)
    participant Audit as Audit Ledger

    Doctor->>UI: Opens Patient Review Workspace
    UI->>Gateway: POST /api/v1/cds/evaluate (patient_id: 'p-402')
    Gateway->>CDSEngine: Evaluate Trajectory Risk (p-402)
    
    CDSEngine->>DB: SELECT operational_tier FROM tenant_settings WHERE tenant_id = 't-01'
    
    alt Tier 1: Shadow Research Mode Active
        CDSEngine->>ModelRegistry: Fetch Champion XGBoost/LightGBM Weights
        CDSEngine->>CDSEngine: Compute 90-day trajectory point prediction
        CDSEngine->>DB: INSERT INTO shadow_model_inferences (patient_id, prediction, timestamp)
        CDSEngine-->>Gateway: 200 OK (cds_active: false, warnings: [])
        Gateway-->>UI: Neutral response (Zero CDS cards rendered)
    else Tier 2: Assistive CDS Mode Active
        CDSEngine->>DB: Query longitudinal history (count HbA1c records in last 12m)
        alt Data Insufficient (< 2 HbA1c observations)
            CDSEngine-->>Gateway: 200 OK (status: 'ABSTAINED', reason: 'INSUFFICIENT_DATA')
            Gateway-->>UI: Renders neutral notification: "CDS Abstained: Data sparse"
        else Data Sufficient (>= 2 observations)
            CDSEngine->>ModelRegistry: Load Calibrated Conformal Predictor
            CDSEngine->>CDSEngine: Calculate Conformal Interval [8.6%, 9.3%] with 90% Coverage Guarantee
            CDSEngine->>DB: INSERT INTO cds_warnings (warning_id, interval_lower, interval_upper)
            CDSEngine-->>Gateway: Returns Conformal Warning Payload
            Gateway-->>UI: 200 OK (Warning Data + Mandatory Watermark Requirement)
            UI->>UI: Verifies Watermark Component Present: "Informational CDS Only. Treat Patient, Not Prediction."
            UI-->>Doctor: Displays Amber Warning Card: "Projected 90-Day HbA1c: 8.9% (90% CI: 8.6% - 9.3%)"
            
            Doctor->>UI: Clicks "Acknowledge Warning" (Action: Regimen Adjusted)
            UI->>Gateway: POST /api/v1/cds/warnings/w-501/acknowledge
            Gateway->>DB: UPDATE cds_warnings SET status='ACKNOWLEDGED', action='REGIMEN_ADJUSTED'
            Gateway->>Audit: LOG_EVENT('CDS_WARNING_ACKNOWLEDGED', {warning_id: 'w-501', doctor_id})
            Gateway-->>UI: 200 OK
        end
    end
```

---

### 2.4 Sequence 4: Patient Duplicate Resolution & Reversible Atomic Merge

Illustrates candidate review, password re-authentication, atomic foreign key re-linking, and audit trail generation.

```mermaid
sequenceDiagram
    autonumber
    actor Doctor as Clinician RMP
    participant UI as Frontend Admin/Clinician UI
    participant Gateway as API Gateway
    participant MergeService as Patient Merge Engine
    participant DB as PostgreSQL Primary
    participant Audit as Audit Ledger

    Doctor->>UI: Opens Duplicate Resolution Queue
    UI->>Gateway: GET /api/v1/patients/duplicates/pending
    Gateway->>DB: SELECT * FROM duplicate_candidates WHERE status='PENDING'
    Gateway-->>UI: Candidate Pair: Primary A (P-101), Duplicate B (P-805)
    UI-->>Doctor: Side-by-Side View (Demographics, Labs count, Meds count)
    
    Doctor->>UI: Selects Primary Record = P-101; Clicks "Authorize Merge"
    UI-->>Doctor: Prompts for Re-Authentication (Password / TOTP)
    Doctor->>UI: Enters Master Password
    
    UI->>Gateway: POST /api/v1/patients/merge (target_id: 'P-101', source_id: 'P-805', auth_token)
    Gateway->>Gateway: Validate RMP Credentials & Authority (POL-MRG-01)
    Gateway->>MergeService: Execute Merge (Target: P-101, Source: P-805)
    
    MergeService->>DB: BEGIN TRANSACTION (ISOLATION LEVEL SERIALIZABLE)
    MergeService->>DB: UPDATE observations SET patient_id='P-101' WHERE patient_id='P-805'
    MergeService->>DB: UPDATE medication_events SET patient_id='P-101' WHERE patient_id='P-805'
    MergeService->>DB: UPDATE encounters SET patient_id='P-101' WHERE patient_id='P-805'
    MergeService->>DB: INSERT INTO patient_aliases (alias_id='P-805', primary_id='P-101')
    MergeService->>DB: UPDATE patients SET status='MERGED', merged_into='P-101' WHERE id='P-805'
    MergeService->>DB: COMMIT TRANSACTION
    
    MergeService->>Audit: LOG_EVENT('PATIENT_MERGED', {primary: 'P-101', source: 'P-805', remapped: 32})
    MergeService-->>Gateway: Merge Successful
    Gateway-->>UI: 200 OK (Merge Complete)
    UI-->>Doctor: Success Notification: "Record P-805 consolidated into P-101."
```

---

### 2.5 Sequence 5: DPDP Subject Rights Erasure vs NMC Statutory Retention

Demonstrates handling of the statutory tension between DPDP Act 2023 (Right to Erasure) and National Medical Commission regulations (3-year record retention).

```mermaid
sequenceDiagram
    autonumber
    actor Patient as Data Principal (Patient)
    actor Admin as Clinic DPO / Admin
    participant UI as Privacy Portal
    participant Gateway as API Gateway
    participant PrivacyEngine as DPDP Privacy Engine
    participant DB as PostgreSQL Primary
    participant Audit as Audit Ledger

    Patient->>Admin: Submits DPDP Right to Erasure Request
    Admin->>UI: Logs Erasure Request in Privacy Console
    UI->>Gateway: POST /api/v1/privacy/requests (type='ERASURE', patient_id='p-402')
    Gateway->>DB: INSERT INTO subject_rights_requests (status='RECEIVED', sla_deadline=NOW()+72h)
    
    Admin->>UI: Validates Identity & Approves Statutory Erasure
    UI->>Gateway: POST /api/v1/privacy/requests/req-77/execute
    Gateway->>PrivacyEngine: Process Erasure (p-402)
    
    PrivacyEngine->>DB: Check clinical encounters in past 3 years (NMC 2002 Retention Rule)
    DB-->>PrivacyEngine: Active encounters found (latest: 6 months ago)
    
    PrivacyEngine->>PrivacyEngine: Apply Statutory Medical Exemption Protocol
    Note over PrivacyEngine: Clinical data retained; Personal Identifiers permanently destroyed
    
    PrivacyEngine->>DB: BEGIN TRANSACTION
    PrivacyEngine->>DB: UPDATE patients SET full_name='ANONYMIZED_PATIENT', phone_hash=NULL, email=NULL, address=NULL WHERE id='p-402'
    PrivacyEngine->>DB: UPDATE patient_identifiers SET id_value='PURGED' WHERE patient_id='p-402'
    PrivacyEngine->>DB: UPDATE patients SET status='ANONYMIZED' WHERE id='p-402'
    PrivacyEngine->>DB: UPDATE subject_rights_requests SET status='FULFILLED', resolution='ANONYMIZED_WITH_NMC_RETENTION'
    PrivacyEngine->>DB: COMMIT TRANSACTION
    
    PrivacyEngine->>Audit: LOG_EVENT('DPDP_ERASURE_FULFILLED', {patient_id: 'p-402', pii_purged: true, clinical_retained: true})
    PrivacyEngine-->>Gateway: 200 OK (Statutory Fulfillment Complete)
    Gateway-->>UI: Displays Notice: "PII permanently erased. Clinical observations retained per NMC Medical Regulations."
```

---

### 2.6 Sequence 6: Dual-Custody Break-Glass Emergency Support Session

Demonstrates the emergency support workflow requiring dual-custody authorization, temporary privilege escalation, keystroke recording, and mandatory session expiry.

```mermaid
sequenceDiagram
    autonumber
    actor SRE as Platform Operator (SRE)
    actor Admin as Clinic Admin / DPO
    participant UI as Break-Glass Portal
    participant AuthEngine as Authorization Service
    participant Vault as Secret Vault / KMS
    participant DB as Production PostgreSQL
    participant AuditSink as WORM Immutable Audit Vault

    SRE->>UI: Requests Emergency Production Access (Incident #INC-409)
    UI->>AuthEngine: POST /api/v1/auth/break-glass/request (tenant_id='t-01', reason, ttl=60m)
    AuthEngine->>AuthEngine: Verify SRE identity & MFA
    AuthEngine->>Admin: Sends Urgent Push / SMS Notification: "Approve Break-Glass Access for SRE"
    
    Admin->>UI: Reviews incident context & grants approval via TOTP
    UI->>AuthEngine: POST /api/v1/auth/break-glass/approve (request_id: 'bg-99', admin_mfa)
    
    AuthEngine->>Vault: Issue Ephemeral Scoped Database Credential (TTL: 60 minutes)
    Vault-->>AuthEngine: Ephemeral Connection String
    AuthEngine->>AuditSink: LOG_SECURITY_ALERT('BREAK_GLASS_ACTIVATED', {sre_id, admin_id, tenant_id, ttl: 60m})
    AuthEngine-->>SRE: Provide Scoped Bastion Access + Session Timer Starts
    
    loop During 60-Minute Window
        SRE->>DB: Executes diagnostic SQL query
        DB-->>SRE: Returns query result
        DB->>AuditSink: RECORD_KEYSTROKE_AND_QUERY({sre_id, sql_text, execution_time})
    end
    
    Note over AuthEngine, Vault: 60 Minutes Elapse (Session TTL Expiration)
    Vault->>DB: REVOKE ROLE / Terminate Ephemeral User Connection
    DB-->>SRE: SQL Connection Terminated: Session Expired
    AuthEngine->>AuditSink: LOG_SECURITY_EVENT('BREAK_GLASS_EXPIRED', {session_id: 'bg-99'})
    AuthEngine->>Admin: Dispatches Post-Incident Audit Summary for mandatory sign-off
```
