# MIND-DM: System Architecture, C4 Models & Data Flow (DOC-09)

**Architecture Standards:** C4 Model (Context, Container, Component, Code), Twelve-Factor App, and HIPAA Security Rule  
**Backend Framework:** Python 3.11/3.12, FastAPI, Pydantic V2, SQLAlchemy 2.0  
**Frontend Framework:** Next.js 14 / React 18, TypeScript 5, Tailwind CSS, Vite  
**Database Topology:** PostgreSQL 16 + TimescaleDB Extension (Hypertables for Glucose Telemetry)  

---

## 1. C4 System Context Model (Level 1)

The high-level boundary of MIND-DM within the healthcare ecosystem:

```mermaid
flowchart TD
    subgraph ACTORS["Clinical & Administrative Users"]
        U1["Registered Medical Practitioner (RMP)\nEndocrinologist / Diabetologist"]
        U2["Clinical Quality Auditor\nGovernance & Bias Reviewer"]
        U3["Patient / Caregiver\n(Mobile Portal / PWA)"]
    end

    subgraph SYSTEM["MIND-DM Core Platform"]
        SYS["MIND-DM Decision Support System\n(Non-Device CDS Core)"]
    end

    subgraph EXTERNAL["External Clinical Ecosystem"]
        EXT1["Hospital EHR / LIS\n(Epic, Cerner, HL7 FHIR R4)"]
        EXT2["National Health Grid\n(Ayushman Bharat ABDM / M1-M3)"]
        EXT3["Ambulatory CGM Devices\n(Dexcom / Abbott Libre Telemetry)"]
    end

    U1 -->|"Reviews patient risk, trajectories & warnings"| SYS
    U2 -->|"Audits calibration, bias & access logs"| SYS
    U3 -->|"Uploads self-reports & adherence logs"| SYS
    EXT1 -->|"Ingests clinical encounters & prescriptions"| SYS
    EXT2 -->|"FHIR consent artifact exchange"| SYS
    EXT3 -->|"Streams 15-minute continuous glucose readings"| SYS
```

---

## 2. C4 Container Model (Level 2)

Detailed deployment topology and container boundaries:

```mermaid
flowchart LR
    subgraph CLIENT["Client Tier (Vercel Edge)"]
        FE["React / Next.js SPA\n(TypeScript 5 + Tailwind)\nClinician Workspace"]
    end

    subgraph GATEWAY["API & Security Boundary"]
        NGX["TLS 1.3 Reverse Proxy\nCORS / Rate Limiting / WAF"]
    end

    subgraph BACKEND["Application Tier (Render Cloud)"]
        API["FastAPI Application Server\n(Uvicorn Multi-Worker)"]
        ENGINE["Risk & Quality Engines\n(Model Artifacts + Conformal)"]
        INTEROP["FHIR R4 / ABDM Gateway\n(OAuth2 + mTLS)"]
    end

    subgraph STORAGE["Persistence Tier"]
        DB[("PostgreSQL 16 + TimescaleDB\nHypertables for CGM Telemetry")]
        REDIS[("Redis In-Memory Cache\nToken & Rate-Limit Store")]
    end

    FE -->|"HTTPS / REST (JWT Auth)"| NGX
    NGX --> API
    API --> ENGINE
    API --> INTEROP
    API --> DB
    API --> REDIS
```

---

## 3. End-to-End Clinical Data Flow (11 Stages)

The end-to-end data processing lifecycle spans 11 discrete stages:

```mermaid
flowchart LR
    S1["01 Discovery"] --> S2["02 Ingestion"]
    S2 --> S3["03 Data Quality"]
    S3 --> S4["04 Patient Timeline"]
    S4 --> S5["05 Feature Eng"]
    S5 --> S6["06 Med Response"]
    S6 --> S7["07 Model Ingestion"]
    S7 --> S8["08 Calibration"]
    S8 --> S9["09 Explainability"]
    S9 --> S10["10 Risk Alerts"]
    S10 --> S11["11 Workspace"]
    S11 -. "Clinician Feedback" .-> S7
```

1. **Discovery:** Identifies new CGM streams, laboratory batches, or hospital discharge records.
2. **Ingestion & Validation:** Cleanses PII/PHI and validates schema contracts via Pydantic V2.
3. **Preprocessing & Quality:** Evaluates missingness ($m_t$), time deltas ($\Delta t$), and PISA sensor attenuation.
4. **Longitudinal Timeline:** Synthesizes continuous telemetry and discrete encounters into a chronological ledger.
5. **Feature Engineering:** Computes lag rolling windows, glucose rates of change, and glycemic variability.
6. **Medication Response:** Analyzes pre/post intervention windows for active pharmacotherapies.
7. **Model Execution:** Invokes boosted tree ensembles (XGBoost, CatBoost) via inference pipelines.
8. **Evaluation & Calibration:** Applies Platt scaling and split-conformal calibration quantiles ($\hat{q}$).
9. **Explainability & Uncertainty:** Generates SHAP feature attribution vectors and data sufficiency flags.
10. **Risk Estimates & Warnings:** Compiles non-diagnostic risk trajectories and early warning states.
11. **Clinician Workspace:** Renders the 8-section interactive dashboard for RMP review.

---

## 4. Database Schema & Storage Architecture

```mermaid
erDiagram
    PATIENTS ||--o{ ENCOUNTERS : has
    PATIENTS ||--o{ GLUCOSE_READINGS : streams
    PATIENTS ||--o{ MEDICATION_EVENTS : takes
    PATIENTS ||--o{ RISK_PREDICTIONS : receives
    ENCOUNTERS ||--o{ CLINICAL_OBSERVATIONS : records
    RISK_PREDICTIONS ||--o{ AUDIT_LOGS : tracked_by

    PATIENTS {
        uuid id PK
        string hashed_mrn UK
        integer birth_year
        string sex
        datetime created_at
    }
    GLUCOSE_READINGS {
        uuid id PK
        uuid patient_id FK
        datetime timestamp
        float glucose_value
        float rate_of_change
        boolean pisa_flag
    }
    MEDICATION_EVENTS {
        uuid id PK
        uuid patient_id FK
        string atc_code
        string generic_name
        float daily_dose
        string evidence_grade
        datetime start_date
        datetime end_date
    }
    RISK_PREDICTIONS {
        uuid id PK
        uuid patient_id FK
        datetime prediction_time
        string task_name
        float point_estimate
        float interval_lower
        float interval_upper
        float dqi_score
        string status
    }
```

- **TimescaleDB Hypertable:** `GLUCOSE_READINGS` is partitioned into 7-day chunks by `timestamp`, supporting sub-10ms analytical queries across millions of continuous telemetry data points.
- **Audit Logs:** Immutable, append-only security table recording every clinician view, export, and acknowledgement.

---

## 5. Shadow Mode Architecture

To evaluate machine learning models in prospective healthcare environments without endangering patients, MIND-DM implements **Shadow Mode Execution**:

```mermaid
sequenceDiagram
    participant Clinician as RMP
    participant EHR as Hospital EHR
    participant Shadow as MIND-DM Shadow Service
    participant Audit as Silent Audit Ledger

    Clinician->>EHR: Enters Diagnosis & Medication Decision
    EHR->>Shadow: Sends Encounter Stream (Async mTLS)
    Shadow->>Shadow: Runs Model Pipeline (Silent Evaluation)
    Shadow->>Audit: Records Prediction vs. Actual Clinician Decision
    Note over Shadow,Audit: No model output is displayed to clinician.<br>System runs zero-risk clinical concordance audit.
```

Shadow Mode records agreement between model predictions and clinician treatment choices over a 6-month prospective evaluation window to prove safety prior to active display.
