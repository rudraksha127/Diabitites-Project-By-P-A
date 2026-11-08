# MIND-DM — Master System Architecture & Technical Reference

**Document Identifier:** `ARCH-FINAL-01`  
**Version:** 2.0 (Authoritative Program Baseline)  
**System Classification:** Non-Device Clinical Decision Support (US FDA 520(o) | CDSCO Medical Device Rules 2017)  
**Hosting Topology:** Cloudflare Pages & Global Edge + Zoho Sovereign Cloud (Chennai Primary, Mumbai Hot-Standby). 100% Decoupled from AWS.  
**Compliance Framework:** DPDP Act 2023 | NMC Regulations 2023 | CERT-In Cyber Security Directions

---

## 1. C4 Context & Container Architecture

```mermaid
graph TD
    UserClinician["Registered Medical Practitioner (RMP)"] -->|"HTTPS / TLS 1.3"| EdgeCloudflare["Cloudflare Global Edge Network\n(Indian Metro PoPs)"]
    UserPatient["Patient / Caregiver (PWA)"] -->|"HTTPS / TLS 1.3"| EdgeCloudflare
    UserStaff["Care Coordinator / Clinic Admin"] -->|"HTTPS / TLS 1.3"| EdgeCloudflare

    subgraph Cloudflare Edge Layer
        EdgeCloudflare -->|"WAF & DDoS Filtering"| EdgeCDN["Cloudflare Pages & Edge CDN\n(React 19 SPA / PWA Assets)"]
        EdgeCloudflare -->|"Signed Edge JWT Ingress"| SovereignBackend["Zoho Sovereign Cloud\n(Chennai Primary / Mumbai Standby)"]
    end

    subgraph Zoho Sovereign Infrastructure
        SovereignBackend --> Catalyst["Zoho Catalyst AppSail\n(FastAPI Modular Monolith - Python 3.12)"]
        Catalyst --> InProcessML["In-Process ML Champion\n(CatBoost v2.0 Parsimonious)"]
        Catalyst --> DB[(Zoho PostgreSQL 16\nMulti-Tenant Forced RLS)]
        Catalyst --> Vault[(Zoho Sovereign Object Storage\nAES-256-GCM Encrypted Snapshots)]
        Catalyst --> KMS["Zoho Key Management Service\n(FIPS 140-3 Hardware Security)"]
    end
```

---

## 2. Canonical Relational Data Model (18-Table ERD Overview)

```mermaid
erDiagram
    TENANTS ||--o{ PATIENTS : "partitions"
    TENANTS ||--o{ USERS : "contains"
    PATIENTS ||--o{ ENCOUNTERS : "attends"
    PATIENTS ||--o{ OBSERVATIONS : "measures"
    PATIENTS ||--o{ MEDICATION_EVENTS : "records"
    PATIENTS ||--o{ DPDP_CONSENTS : "governs"
    ENCOUNTERS ||--o{ CLINICAL_REVIEWS : "contains"
    CLINICAL_REVIEWS ||--|| MODEL_SNAPSHOTS : "preserves"
    MEDICATION_EVENTS ||--o{ QUARANTINE_RECORDS : "routes-unverified"
    TENANTS ||--o{ CHAINED_AUDIT_LEDGER : "logs-tamper-evident"

    PATIENTS {
        string id PK
        string tenant_id FK
        string uhid
        string full_name
        string phone_hash
        string phone_masked
        string status
        timestamp created_at
    }

    OBSERVATIONS {
        string id PK
        string patient_id FK
        string code_system
        string code_value
        float value_canonical
        string unit_canonical
        string value_raw
        string unit_raw
        timestamp effective_time
        timestamp recorded_time
        timestamp received_time
        timestamp available_time
        string provenance_hash
    }

    MEDICATION_EVENTS {
        string id PK
        string patient_id FK
        string drug_name
        string drug_class
        float dose_amount
        string dose_unit
        string frequency
        string evidence_tier
        boolean is_inferred_ingestion
        string status
        timestamp effective_time
    }

    CHAINED_AUDIT_LEDGER {
        int sequence_num PK
        string tenant_id FK
        string user_id
        string action
        string prev_entry_hash
        string entry_hash
        timestamp timestamp_utc
    }
```

---

## 3. Four-Tier Decoupled Timestamps Architecture

To eliminate temporal data leakage in longitudinal time-series models, MIND-DM strictly decouples four physical time dimensions across every clinical observation:

$$\begin{aligned}
t_{\text{effective}} &\le t_{\text{recorded}} \le t_{\text{received}} \le t_{\text{available}} \\
\text{effective\_time} &= \text{Actual biological draw time at patient vein} \\
\text{recorded\_time} &= \text{Laboratory pathologist validation and sign-off timestamp} \\
\text{received\_time} &= \text{MIND-DM server ingestion timestamp via HL7/FHIR/CSV} \\
\text{available\_time} &= \text{First query availability timestamp presented to treating clinician}
\end{aligned}$$

---

## 4. Five-Tier Medication Semantic Hierarchy

MIND-DM rejects the hazardous assumption that a prescribed medication equals verified patient consumption:

```
TIER 1: PRESCRIPTION      ──▶ Issued by physician on clinic prescription slip.
TIER 2: DISPENSING        ──▶ Dispensed by hospital or retail pharmacy.
TIER 3: ADMINISTRATION    ──▶ Injected or administered by nursing staff in clinic.
TIER 4: SELF-REPORT       ──▶ Reported by patient via PWA companion (SMBG / adherence log).
TIER 5: VERIFIED_INGESTION──▶ Pharmacokinetic serum assay confirmation.
```

**Software Invariant:** `is_inferred_ingestion = False` is hardcoded across all database entities and cannot be overwritten by client payloads.

---

## 5. Sovereign Cloud Infrastructure & Zero-AWS Decoupling

- **Edge Layer:** Hosted exclusively on **Cloudflare Pages & Global Edge CDN**. Provides sub-20ms latency across Indian metro hubs (Mumbai, Delhi, Bengaluru, Chennai, Hyderabad). Enforces HTTP Strict Transport Security (`max-age=31536000`), Content Security Policy, and clickjacking protection (`X-Frame-Options: DENY`).
- **Application & Data Tier:** Hosted exclusively on **Zoho Sovereign Cloud** in Chennai Primary (`IN-SOUTH`) and Mumbai Hot-Standby (`IN-WEST`). Containers run under non-root user `minddm` (UID 10001).
- **Cost Efficiency:** Operational unit cost is **$< ₹0.20\text{ INR}$ per patient consultation**, delivering unmatched affordability for Indian outpatient care.
