# MIND-DM — Data Flow Diagrams & Trust Boundaries

**Document Identifier:** `V2-P12-DFD-01`  
**Classification:** Security Architecture Specification  
**Standard:** NIST SP 800-207 Zero Trust / Threat Modeling DFD Levels 0–2  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Trust Boundaries Taxonomy

Every data interaction in MIND-DM traverses explicitly defined Trust Boundaries (TB). Security controls must be verified at every boundary crossing:

```
[TB-0: Public Internet] 
         │ (TLS 1.3 / mTLS)
         ▼
[TB-1: Clinic Perimeter & Browser Client]
         │ (HTTPS / Bearer JWT)
         ▼
[TB-2: Ingress DMZ (WAF / Nginx Gateway / Rate Limiter)]
         │ (Internal VPC Network / Zero Cleartext PHI in URI)
         ▼
[TB-3: Application Core (FastAPI / RBAC Engine / In-Process ML Models)]
         │ (Postgres Wire Protocol / IAM-authenticated S3 Client)
         ▼
[TB-4: Secure Data Persistence (RDS PostgreSQL with RLS / Redis Cache / S3 WORM)]
         │ (KMS Envelope Encryption)
         ▼
[TB-5: Sovereign Key Vault & Immutable Audit (AWS KMS FIPS 140-3 HSM / CloudWatch WORM)]
```

---

## 2. Level 0: Context Diagram

```mermaid
flowchart LR
    Clinician["Clinician (RMP) / Coordinator\n[Browser SPA]"]
    Admin["Clinic DPO / Administrator\n[Browser SPA]"]
    MIND_DM["MIND-DM Clinical Platform\n[Modular Monolith VPC]"]
    Storage["Encrypted Sovereign Storage\n[AWS RDS & S3 ap-south-1]"]
    Research["De-Identified Research Vault\n[Offline / Restricted]"]

    Clinician -->|"Encrypted Consult & Lab Ingestion (TLS 1.3)"| MIND_DM
    Admin -->|"Audit & DPDP Privacy Requests (TLS 1.3)"| MIND_DM
    MIND_DM -->|"Encrypted SQL (RLS) & S3 WORM Objects"| Storage
    MIND_DM -.->|"Pseudonymized / Jittered Extracts (D-004)"| Research
    Storage -->|"Decrypted via KMS on Authorized Query"| MIND_DM
    MIND_DM -->|"Longitudinal Visualizations & CDS Cards"| Clinician
```

---

## 3. Level 1: System-Level Data Flow Diagram

```mermaid
flowchart TD
    subgraph TB1["Trust Boundary 1: Client Browser (Clinic Network)"]
        UI_Clinician["Clinician UI (Timeline / CDS Card)"]
        UI_Upload["Upload UI (CSV/XLSX Form)"]
    end

    subgraph TB2["Trust Boundary 2: Ingress Gateway & DMZ"]
        WAF["AWS WAF (Rate Limits / Bot Defense)"]
        Gateway["Nginx / ALB (TLS 1.3 Termination)"]
    end

    subgraph TB3["Trust Boundary 3: Application Core VPC"]
        AuthService["Auth & Session Controller\n[JWT Verification / Redis Revocation]"]
        IngestService["Batch Ingestion Pipeline\n[Pydantic Validation / Quarantine Queue]"]
        TimelineService["Timeline & Ledger Engine\n[Dual Representation Transformer]"]
        CDSService["CDS Inference Engine\n[Deterministic Rules + In-Process XGBoost/CatBoost]"]
    end

    subgraph TB4["Trust Boundary 4: Sovereign Persistence"]
        PG_DB[("PostgreSQL 16 (RDS)\n[Enforced RLS / AES-256 Storage]")]
        S3_Vault[("S3 Object Lock Vault\n[WORM Artifacts / SHA-256 Hash]")]
        Redis_Store[("Redis Cache\n[Transient Sessions / Rate Limits]")]
    end

    subgraph TB5["Trust Boundary 5: Key Management & Immutable Logging"]
        KMS["AWS KMS\n[Customer Managed Key - AES-256-GCM]"]
        AuditLog["CloudWatch WORM Logs\n[Zero Cleartext PHI]"]
    end

    %% Ingestion Flow
    UI_Upload -->|"1. Multipart POST /ingestion/batches"| WAF
    WAF --> Gateway
    Gateway -->|"2. Forward with X-Request-ID"| IngestService
    IngestService -->|"3. Upload Raw Artifact & Calculate SHA-256"| S3_Vault
    IngestService -->|"4. Parse, Harmonize & Quarantine Outliers"| PG_DB
    IngestService -->|"5. Write Batch Audit Event"| AuditLog

    %% Timeline & CDS Flow
    UI_Clinician -->|"6. GET /patients/{id}/timeline"| WAF
    WAF --> Gateway
    Gateway -->|"7. Forward Bearer JWT"| AuthService
    AuthService -->|"8. Verify Token & Extract Tenant/Role"| TimelineService
    TimelineService -->|"9. Query with SET LOCAL app.current_tenant_id"| PG_DB
    PG_DB -->|"10. Return Filtered Clinical Events"| TimelineService
    TimelineService --> CDSService
    CDSService -->|"11. Evaluate Calibrated Risk & Stamp Watermark"| CDSService
    CDSService -->|"12. Return Payload with is_diagnostic: false"| UI_Clinician
    CDSService -->|"13. Write Evaluation Audit Record"| AuditLog

    %% Encryption Hook
    PG_DB -.->|"DEK Request / Data Key Decryption"| KMS
    S3_Vault -.->|"KMS S3 Encryption"| KMS
```

---

## 4. Level 2: Detailed Clinical Data Ingestion & Model Serving Flow

```mermaid
sequenceDiagram
    autonumber
    actor Clinician as Clinician (RMP)
    participant Client as Web Client SPA
    participant GW as Ingress Gateway
    participant API as FastAPI Ingestion Service
    participant S3 as S3 Artifact Vault (WORM)
    participant DB as PostgreSQL 16 (RLS)
    participant ML as In-Process CDS Engine
    participant Audit as Immutable Audit Log

    Clinician->>Client: Selects lab results (CSV) and clicks 'Upload'
    Client->>GW: POST /api/v1/ingestion/batches (Header: Idempotency-Key, Bearer JWT)
    GW->>API: Route request (Enforce Rate Limit & Body Max 25MB)
    API->>API: Verify JWT signature & Check RBAC ('ROLE_CARE_COORDINATOR' or 'CLINICIAN')
    API->>API: Compute SHA-256 checksum of raw payload
    API->>S3: PutObject(bucket="mind-dm-artifacts", key=sha256, ObjectLock=ON)
    
    API->>API: Parse rows & Validate biological bounds (Pydantic)
    alt Value within biological plausibility (e.g. HbA1c 6.8%)
        API->>DB: INSERT INTO observations (tenant_id, patient_id, raw_val, canonical_val, effective_time)
    else Value outside biological bounds (e.g. HbA1c 34.0%)
        API->>DB: INSERT INTO quarantined_observations (reason="EXTREME_OUTLIER", review_status="PENDING")
    end

    API->>Audit: Append event 'BATCH_INGESTED' (batch_id, record_count, tenant_id)
    API-->>Client: 201 Created (batch_id, processed_count, quarantine_count)

    %% CDS Evaluation
    Clinician->>Client: Open Patient Longitudinal Chart
    Client->>GW: POST /api/v1/cds/evaluate (patient_id)
    GW->>API: Route to CDS Controller
    API->>DB: Query historical trajectory (SET LOCAL app.current_tenant_id = user.tenant_id)
    DB-->>API: Return clean observation & medication timeline
    API->>ML: Run deterministic rules (e.g. hypoglycemia alert if glucose < 70)
    API->>ML: Run in-process model inference (XGBoost/CatBoost calibrated risk)
    ML-->>API: Return trajectory forecast, risk score, confidence intervals
    API->>API: Inject statutory non-device disclaimer & is_diagnostic: false
    API->>Audit: Append event 'CDS_EVALUATED' (patient_id_hash, risk_score, disclaimer_stamped=true)
    API-->>Client: 200 OK (Longitudinal Chart Data + Calibrated CDS Warnings)
    Client-->>Clinician: Renders visual timeline & non-alarmist warning card
```

---

## 5. Security & Boundary Crossing Rules
1. **Never send cleartext PII across TB2:** Patient names and raw phone numbers are replaced with encrypted tokens or masked representations in API parameters.
2. **Mandatory Tenant Session Injection across TB3 -> TB4:** Every database connection must execute `SET LOCAL app.current_tenant_id = :tenant_id` within the active transaction before any clinical query.
3. **Statutory Watermark Invariant across TB3 -> TB1:** The application layer verifies that no CDS payload leaves TB3 without the non-device disclaimer envelope.
