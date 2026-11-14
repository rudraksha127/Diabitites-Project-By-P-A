# Complete System Architecture

## Overview

MIND-DM is organized as a **Python backend** (FastAPI) and **React frontend** (Vite/TypeScript), supported by research data, configurations, model artifacts, documentation, and automated tests.

The architecture follows these principles:
1. **Independent Deployment**: Frontend (Vercel) and Backend (Render) deploy separately
2. **Research Isolation**: Data, notebooks, experiments stay out of deployment builds
3. **Objective Modularity**: Five research objectives with clean interfaces
4. **Shared Infrastructure**: Common code in `backend/src/mind_dm/` (not duplicated)
5. **Security by Design**: Zero-PHI shadow mode, RBAC, audit logging

---

## High-Level Architecture

```mermaid
flowchart TB
    subgraph Users["Human Users"]
        C["Clinician / RMP"]
        CC["Care Coordinator"]
        P["Patient / Caregiver"]
    end

    subgraph Frontend["Frontend · React + TypeScript (Vercel)"]
        UI["Patient Workspace"]
        WF["Research Workflow View"]
    end

    subgraph Backend["Backend · Python FastAPI (Render)"]
        API["FastAPI Application\nAPI Routes & Middleware"]
        REG["Patient Registry\nClinical Services"]
        DATA["Data Platform\nQuality Engineering"]
        MED["Medication Ledger\nResponse Services"]
        ML["Model Evaluation\nInference Gateway"]
        CDS["Risk Engine\nWarnings\nClinical Review"]
    end

    subgraph Persistence["Persistence & Evidence"]
        DB[("PostgreSQL\nDatabase")]
        OBJ[("Object Storage\nProtected Files")]
        AUD["Audit & Provenance\nRecords"]
    end

    subgraph Research["Research Layer (Not Deployed)"]
        EXP["Experiments\nNotebooks"]
        ART["Model Artifacts\nCheckpoints"]
        CFG["Configurations"]
        DS["Datasets\nRaw/Processed"]
    end

    C --> UI
    CC --> UI
    P --> UI
    UI --> API
    WF --> API
    API --> REG
    API --> DATA
    API --> MED
    DATA --> DB
    REG --> DB
    MED --> DB
    DATA --> OBJ
    API --> ML
    ML --> CDS
    CDS --> UI
    API --> AUD
    ML -.-> ART
    EXP -.-> ART
```

---

## Backend Module Architecture

```
backend/src/mind_dm/
├── api/                    # FastAPI app factory, routes, middleware, errors
├── core/                   # Settings, logging, security models
├── clinical/               # Clinical consultation service, review queue
├── security/               # JWT auth, RBAC, rate limiter, PHI sanitizer
├── client/                 # External service clients (ABDM, FHIR)
├── data/                   # Schemas, ingestion adapters, normalization
├── data_engineering/       # Preprocessing, quality, temporal, imputation
├── data_platform/          # Database engine, Alembic migrations
├── interop/                # ABDM M1/M2/M3, FHIR R4 converters
├── medications/            # ATC classifications, drug interactions
├── feature_engineering/    # Reusable clinical time series features
├── models/                 # Shared architectures (LSTM, GRU, TFT, boosting)
├── training/               # Trainers, early stopping, checkpoints
├── optimization/           # Optuna integration, search spaces
├── evaluation/             # Metrics, calibration, conformal prediction
├── explainability/         # SHAP, attribution, non-causal linting
├── inference/              # Inference gateway, shadow mode, model registry
├── risk_engine/            # Risk calculation, clinical rules, guardrails
├── patient_portal/         # Patient-facing backend services
├── registry/               # Model and service registry
├── mlops/                  # Model lifecycle, drift detection, monitoring
├── labeling/               # Data labeling infrastructure
├── experiments/            # Experiment tracking infrastructure
├── track_a_cgm/            # Track A (CGM) specific logic
├── track_b_t2d/            # Track B (T2D) specific logic
├── utils/                  # Reproducibility, crypto helpers
└── objectives/             # FIVE RESEARCH OBJECTIVES
    ├── objective_01_medication_monitoring/
    ├── objective_02_data_quality/
    ├── objective_03_medication_response/
    ├── objective_04_risk_prediction/
    └── objective_05_digital_decision_support/
```

### Shared Module Responsibilities

| Module | Responsibility | Used By |
|--------|----------------|---------|
| `medications` | ATC hierarchy, standard doses, interactions | O1, O3, O4, O5 |
| `data_engineering` | Missingness, signal quality, temporal, imputation | O2, O3, O4 |
| `feature_engineering` | Rolling windows, variability, medication features | O3, O4 |
| `models` | LSTM, GRU, TFT, XGBoost, LightGBM, CatBoost, baselines | O4 |
| `training` | Trainer base classes, callbacks, checkpointing | O4 |
| `evaluation` | AUROC, AUPRC, ECE, conformal prediction, data sufficiency | O4, O5 |
| `explainability` | TreeSHAP, DeepSHAP, attention viz, linting | O4, O5 |
| `inference` | Model registry, batching, caching, shadow mode | O5 |
| `risk_engine` | Clinical rules, risk aggregation, guardrails | O5 |
| `mlops` | Drift detection, retraining triggers, model promotion | O5 |

---

## Frontend Architecture

```
frontend/src/
├── app/                    # App shell, routing, providers
├── components/
│   ├── ui/                 # Primitive components (Button, Card, Input)
│   ├── layout/             # Layout components (Header, Sidebar, PageContainer)
│   ├── charts/             # Glucose charts, risk gauges, trend lines
│   ├── cards/              # Patient cards, metric cards, alert cards
│   ├── tables/             # Data tables, medication ledger table
│   └── feedback/           # Toasts, modals, loading states
├── features/               # Feature-based modules (colocated)
│   ├── workflow/           # Research workflow visualization
│   ├── patients/           # Patient registry, directory, workspace
│   ├── overview/           # Patient overview page
│   ├── health-timeline/    # Longitudinal glucose/HbA1c/meds timeline
│   ├── medication-response/ # Medication ledger, adherence, response
│   ├── risk-prediction/    # Risk scores, explanations, uncertainty
│   ├── early-warnings/     # Alert list, evidence review
│   ├── data-quality/       # Quality reports, missingness viz
│   ├── complication-risk/  # CVD, kidney, eye risk (future)
│   └── care-plan/          # Monitoring tasks, follow-up tracking
├── services/
│   ├── api/                # Auto-generated API client (OpenAPI)
│   ├── inference/          # Risk score polling, WebSocket for alerts
│   └── patient-data/       # Patient data fetching, caching
├── hooks/                  # Custom React hooks
├── context/                # React context (auth, patient, theme)
├── types/                  # TypeScript interfaces (synced from backend)
├── utils/                  # Formatters, validators, helpers
├── constants/              # Enums, config constants
├── styles/                 # Tailwind config, design tokens, globals
└── assets/                 # Images, icons
```

### Patient Workspace Pages

| Page | Route | Objectives | Key Components |
|------|-------|------------|----------------|
| Overview | `/patients/:id` | O1-O5 | Snapshot, key metrics, risk context |
| Health Timeline | `/patients/:id/timeline` | O1 | Glucose, HbA1c, meds, events |
| Medication & Response | `/patients/:id/medications` | O1, O3 | Ledger, adherence, response |
| Risk Prediction | `/patients/:id/risk` | O4 | Scores, horizons, drivers, uncertainty |
| Early Warnings | `/patients/:id/alerts` | O3-O5 | Alert list, evidence, actions |
| Data Quality | `/patients/:id/quality` | O2 | Completeness, noise, missingness |
| Complication Risk | `/patients/:id/complications` | Ext | CVD, kidney, eye (when validated) |
| Care Plan | `/patients/:id/care-plan` | O5 | Tasks, follow-ups, clinician notes |

---

## Data Flow

### Research Pipeline (Batch)
```
Raw Data → Ingestion → Validation → Preprocessing → Quality Engineering
    → Longitudinal Sequences → Feature Engineering → Medication Response
    → Model Training → Evaluation → Calibration → Explainability
    → Model Artifacts → Registry → Inference Gateway
```

### Clinical Serving (Real-time)
```
Frontend Request → API Gateway → Auth/RBAC → Route Handler
    → Patient Registry → Data Platform → Feature Engineering
    → Inference Gateway → Model Registry → Risk Engine
    → Early Warnings → Clinical Review Queue → Response
    → Audit Log
```

---

## Security Architecture

### Authentication & Authorization
- **JWT Access Tokens**: Short-lived (15 min), signed RS256
- **Refresh Tokens**: Rotating, stored hashed in DB
- **RBAC Roles**: `clinician`, `care_coordinator`, `patient`, `admin`
- **Scopes**: `patient:read`, `patient:write`, `risk:read`, `alerts:manage`, `admin:*`

### Data Protection
- **Zero-PHI Shadow Mode**: Salted HMAC-SHA256 pseudonymization
- **PHI Sanitization**: Automatic scrubbing from logs, metrics, exports
- **Encryption**: TLS 1.3 in transit, AES-256 at rest (managed by Render/Vercel)
- **Audit Logging**: Immutable append-only log for all predictions and actions

### Network
- **CORS**: Strict origin allowlist (Vercel preview + production)
- **Rate Limiting**: Sliding window per IP + per user
- **Security Headers**: CSP, HSTS, X-Frame-Options, Referrer-Policy

---

## Deployment Topology

### Frontend (Vercel)
- **Framework**: Vite + React 18 + TypeScript
- **Build**: Static SPA with `vercel.json` rewrites for deep links
- **Env**: `VITE_API_BASE_URL` → Render backend URL
- **Edge**: Vercel Edge Functions for auth validation (optional)

### Backend (Render)
- **Runtime**: Python 3.11+, Gunicorn + Uvicorn workers
- **Processes**: `web` (API), `release` (migrations)
- **Database**: Render PostgreSQL 16 (managed)
- **Storage**: Render Disk for model artifacts, or S3-compatible
- **Env**: All secrets via Render environment variables

### Database
- **PostgreSQL 16**: Primary persistence
- **Alembic**: Versioned migrations in `backend/src/mind_dm/data_platform/migrations/`
- **Connection Pooling**: SQLAlchemy async pool (PgBouncer optional)

---

## Observability

### Metrics (Prometheus)
- **Application**: Request latency, error rates, throughput
- **Business**: Predictions served, alerts generated, review queue depth
- **Model**: Drift scores, calibration metrics, concordance rates
- **Infrastructure**: CPU, memory, disk, DB connections

### Logging (Structured JSON)
- **Request Logs**: Method, path, status, latency, user_id (pseudonymized)
- **Audit Logs**: Prediction ID, patient_hash, model_version, risk_score, clinician_action
- **Error Logs**: Stack traces, context, correlation IDs

### Tracing (OpenTelemetry)
- **Distributed Traces**: Frontend → API → DB → Inference → Model
- **Span Attributes**: Model version, patient cohort, prediction horizon

---

## API Contract

### Versioning
- **URL Versioning**: `/api/v1/`
- **Backward Compatibility**: Non-breaking changes only in v1
- **Deprecation**: 90-day notice, `Sunset` header

### Key Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Liveness/readiness probe |
| `/api/v1/patients` | GET/POST | Patient registry |
| `/api/v1/patients/{id}/timeline` | GET | Longitudinal health timeline |
| `/api/v1/patients/{id}/medications` | GET | Medication ledger |
| `/api/v1/patients/{id}/risk` | GET | Risk estimates with explanations |
| `/api/v1/patients/{id}/alerts` | GET | Early warning alerts |
| `/api/v1/patients/{id}/quality` | GET | Data quality report |
| `/api/v1/review-queue` | GET/POST | Clinical review queue |
| `/api/v1/models/{name}/predict` | POST | Direct inference (shadow mode) |

---

## Development Workflow

### Local Development
```bash
# Terminal 1: Backend
cd backend && uvicorn mind_dm.api.app:app --reload

# Terminal 2: Frontend
cd frontend && npm run dev

# Terminal 3: Database (Docker)
docker run -d -p 5432:5432 -e POSTGRES_DB=mind_dm postgres:16
```

### Testing
```bash
# Backend
cd backend && pytest -m "not slow"

# Frontend
cd frontend && npm run test

# E2E
cd frontend && npm run test:e2e
```

### CI/CD
- **Frontend CI**: TypeScript, lint, unit tests, build
- **Backend CI**: Ruff, mypy, pytest (unit + integration), security scan
- **Integration Checks**: Contract tests, API compatibility
- **Deployment**: Separate workflows for staging/production

---

## Future Extensibility

1. **FHIR Subscription**: Real-time EHR notifications via FHIR R4
2. **ABDM M3**: Health Information Exchange integration
3. **Multi-modal**: Incorporate retinal images, ECG, voice
4. **Federated Learning**: Cross-institution training without data sharing
5. **Patient App**: React Native / PWA for patient-generated data
6. **Clinical Trial Mode**: Protocol-specific endpoints, randomization