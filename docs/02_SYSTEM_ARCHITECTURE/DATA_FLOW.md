# Data Flow Architecture

## Overview

This document describes how data flows through the MIND-DM system, from raw data ingestion to clinical decision support.

---

## Research Data Pipeline (Batch/Offline)

### Stage 1: Dataset Discovery & Acquisition
```
External Sources (Shanghai T1DM/T2DM, UCI 130, Synthetic)
    ↓
scripts/datasets/ → data/raw/ (immutable, checksummed)
    ↓
Dataset Manifests → data/manifests/
```

### Stage 2: Ingestion & Validation
```
data/raw/ → mind_dm.data.ingestion.adapters
    → Canonical Schemas (mind_dm.data.schemas)
    → data/canonical/ (validated, standardized)
    → Validation Reports → artifacts/profiling/
```

### Stage 3: Preprocessing & Data Quality (Objective 02)
```
data/canonical/ → mind_dm.data_engineering
    ├── missingness analysis
    ├── timestamp handling & alignment
    ├── noise detection & artifact removal
    ├── normalization (units, reference ranges)
    └── imputation with uncertainty
    ↓
data/processed/ (cleaned sequences with quality flags)
    ↓
Data Quality Reports → artifacts/profiling/
```

### Stage 4: Medication Intelligence (Objective 01)
```
data/canonical/medications → mind_dm.objectives.objective_01
    ├── ingestion & normalization
    ├── medication ledger construction
    ├── adherence calculation (MPR, PDC)
    └── longitudinal tracking
    ↓
data/processed/medication_ledgers/
```

### Stage 5: Feature Engineering (Shared + Objective 03)
```
data/processed/ + medication_ledgers
    → mind_dm.feature_engineering + objective_03.feature_engineering
    ├── Glucose trajectory features
    ├── Variability metrics (MAGE, MODD, CV, LBGI/HBGI)
    ├── Medication context features
    ├── Adherence features
    └── Temporal pattern features
    ↓
data/model_ready/ (train/val/test splits with features)
```

### Stage 6: Medication Response Analysis (Objective 03)
```
data/model_ready/ + medication change events
    → mind_dm.objectives.objective_03
    ├── Pre/post comparison
    ├── Adherence-response correlation
    ├── Temporal pattern detection
    └── Before-after analysis
    ↓
Response Assessments → artifacts/evaluation/
Response Features → data/model_ready/ (for O4)
```

### Stage 7: Model Development (Objective 04)
```
data/model_ready/ → mind_dm.objectives.objective_04
    ├── Baselines (logistic, Cox, landmarking)
    ├── ML (XGBoost, LightGBM, CatBoost)
    ├── DL (LSTM, GRU, TFT)
    ├── Training (temporal CV, HPO)
    ├── Calibration (temperature, isotonic, conformal)
    └── Explainability (SHAP, attention)
    ↓
Model Artifacts → artifacts/models/
Metrics → artifacts/metrics/
Model Cards → docs/04_AI_MODELS/
```

### Stage 8: Decision Support Preparation (Objective 05)
```
Model Artifacts → mind_dm.inference (registry, gateway)
    → mind_dm.objectives.objective_05
    ├── Risk engine (rules + ML)
    ├── Early warnings (thresholds + patterns)
    ├── Uncertainty (conformal + abstention)
    ├── Clinical review (queue + evidence)
    └── Feedback loop (capture + drift)
    ↓
Serving Artifacts → backend/model_artifacts/ (approved for deployment)
```

---

## Clinical Serving Pipeline (Real-time/Online)

### Request Flow
```
Frontend (React)
    ↓ HTTPS
Vercel Edge (optional auth check)
    ↓
Render Backend (FastAPI)
    ↓
API Gateway (auth, rate limit, RBAC)
    ↓
Route Handler (e.g., /api/v1/patients/{id}/risk)
    ↓
Patient Registry → Verify access, load context
    ↓
Data Platform → Fetch latest observations (with quality flags)
    ↓
Feature Engineering → Compute real-time features
    ↓
Inference Gateway → Load model from registry
    ├── Check cache (patient-level, TTL)
    ├── Batch if multiple requests
    ├── Execute model
    └── Shadow mode: log for concordance
    ↓
Risk Engine → Apply clinical guardrails
    ├── Rules override ML if triggered
    ├── Aggregate multi-target risk
    └── Stratify (LOW/MODERATE/HIGH/CRITICAL)
    ↓
Early Warnings → Evaluate alert rules
    ├── Threshold checks
    ├── Pattern detection
    └── Deduplication
    ↓
Response Assembly
    ├── RiskEstimate (scores, CI, explanations)
    ├── EarlyWarningAlerts (if any)
    ├── DataQualitySummary
    └── MedicationContext
    ↓
Audit Log → Immutable record
    ↓
JSON Response → Frontend
```

### Background Processes

#### Shadow Mode Concordance Audit
```
Every prediction (shadow + production)
    → mind_dm.inference.shadow_mode
    → Store: prediction, model_version, patient_hash, features
    → Periodic: Compare shadow vs production vs clinician action
    → Metrics → Monitoring dashboard
    → Drift alert → Trigger retraining review
```

#### Model Monitoring
```
Scheduled (daily):
    → mind_dm.mlops.drift_detection
    ├── Input feature distribution (PSI, KS-test)
    ├── Prediction distribution
    └── Performance on recent labels (if available)
    → Alert if thresholds exceeded
    → Dashboard: Grafana/Prometheus
```

#### Retraining Pipeline (Triggered)
```
Drift alert OR Scheduled (monthly)
    → mind_dm.mlops.retraining_pipeline
    ├── Fetch latest data (incremental)
    ├── Re-run training pipeline (stages 3-7)
    ├── Compare new vs current (champion/challenger)
    ├── If improvement: promote to staging
    ├── Staging validation → Production promotion
    └── Update model registry
```

---

## Data Contracts

### Canonical Schemas (Shared)
Located in `schemas/` at repository root and `backend/src/mind_dm/data/schemas/`:

| Schema | Description |
|--------|-------------|
| `patient.schema.json` | Patient demographics, consent, identifiers |
| `medication_event.schema.json` | Canonical medication event with evidence grade |
| `cgm_observation.schema.json` | CGM glucose reading with quality flags |
| `clinical_observation.schema.json` | Generic clinical observation (labs, vitals) |
| `encounter.schema.json` | Healthcare encounter |
| `diagnosis.schema.json` | Diagnosis with coding system |
| `outcome.schema.json` | Labelled outcome events |
| `provenance.schema.json` | Data lineage, source, transformations |

### API Contracts (OpenAPI)
- Defined in `backend/src/mind_dm/api/routes/`
- Exported as `openapi.json` at `/api/v1/openapi.json`
- Frontend client auto-generated via `openapi-typescript`

### Model Artifact Contract
```
model_artifact/
├── model.pkl / model.pt          # Serialized model
├── preprocessor.pkl              # Fitted preprocessing pipeline
├── metadata.json                 # Version, training date, metrics
├── model_card.md                 # Performance, limitations, intended use
├── feature_names.json            # Ordered feature names
├── calibration.json              # Temperature, isotonic map, conformal params
└── explainability_config.json    # SHAP settings, background data
```

---

## Data Governance

### Privacy
- **Pseudonymization**: Salted HMAC-SHA256 on patient IDs for shadow mode
- **De-identification**: Remove direct identifiers before research use
- **Consent Tracking**: Patient consent status in registry, enforced at API layer

### Retention
| Data Type | Retention | Disposition |
|-----------|-----------|-------------|
| Raw research data | Indefinite (immutable) | Archive to cold storage |
| Processed research data | 7 years | Delete |
| Clinical predictions | 7 years | Anonymize for research |
| Audit logs | 10 years | Immutable archive |
| Model artifacts | Indefinite | Versioned archive |

### Access Control
| Role | Raw Data | Processed Data | Clinical Data | Models |
|------|----------|----------------|---------------|--------|
| Researcher | ✓ | ✓ | ✗ | ✓ |
| Clinician | ✗ | ✗ | ✓ (own patients) | ✓ (read) |
| Data Engineer | ✓ | ✓ | ✗ | ✓ |
| Admin | ✓ | ✓ | ✓ (audit) | ✓ |

---

## Error Handling & Resilience

### Ingestion Errors
- Invalid records → Quarantine (`data/quarantine/`) with error details
- Validation failures → Reported in ingestion manifest
- Partial success → Continue processing, flag affected patients

### Serving Errors
- Model inference failure → Fallback to simpler model / rule-based
- Feature engineering failure → Return cached features or degraded response
- Database failure → Read from read replica / cached data
- Timeout → Return partial response with `degraded: true` flag

### Data Quality Degradation
- Missingness spike → Alert, increase imputation uncertainty
- Signal quality drop → Flag affected predictions, reduce confidence
- Schema drift → Reject new data, alert data engineering team