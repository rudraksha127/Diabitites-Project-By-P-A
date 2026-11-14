# Project Overview

## MIND-DM: Medication-Aware Longitudinal Diabetes Management

**MIND-DM** is a research and software engineering project exploring how medication events, longitudinal health observations, and imperfect real-world clinical data can be brought together to support diabetes risk monitoring and clinical decision support.

### Core Mission

> Do not look at a glucose value in isolation. Understand the patient's history, the medication context, the quality of the available data, and the uncertainty behind every model output.

### What Makes This Project Distinctive

1. **Medication-aware longitudinal analysis**: Medication events are considered alongside clinical observations
2. **Evidence-aware medication semantics**: A prescription, a dispensing record, a patient report, and verified ingestion are not treated as interchangeable evidence
3. **Irregular-time representation**: Observation gaps and variable sampling intervals remain visible to downstream processing and modelling
4. **Patient-specific pattern context**: Recent changes can be compared with an individual's historical baseline when enough data exists
5. **Prediction reliability**: Data sufficiency and uncertainty are considered alongside a risk estimate; the model may abstain when evidence is inadequate
6. **Explainable outputs**: Model contributions and the time window behind an output should be inspectable by a clinician

### Technology Stack

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy, Alembic, PyTorch, scikit-learn, XGBoost/LightGBM/CatBoost
- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS
- **Deployment**: Vercel (frontend), Render (backend)
- **Data**: Parquet/Arrow, PostgreSQL, FHIR R4 interoperability

### Repository Structure

```
Diabities-Project-By-P-A/
├── frontend/           # React application (Vercel deployment root)
├── backend/            # Python FastAPI service (Render deployment root)
├── docs/               # Numbered documentation (00-09)
├── data/               # Research datasets (raw, processed, model-ready)
├── research/           # Literature reviews, experiments, notebooks
├── configs/            # Research configurations
├── artifacts/          # Model checkpoints, metrics, figures
├── scripts/            # Automation scripts
├── tests/              # Cross-project tests
├── deployment/         # Deployment support
├── assets/             # Shared diagrams, images
└── .github/            # CI/CD workflows
```

### Five Research Objectives

| ID | Objective | Key Question |
|----|-----------|--------------|
| O1 | Medication Monitoring | How can medication usage and long-term patient health data be analysed together? |
| O2 | Data Quality | How can models handle missing, noisy, irregular and patient-generated observations? |
| O3 | Medication Response | Which early patterns may indicate a poor or uncertain response to ongoing medication? |
| O4 | Risk Prediction | Can sustained glucose instability and adverse clinical trends help estimate near-term risk? |
| O5 | Digital Decision Support | How can evidence-backed AI indicators be presented for timely clinician review? |

### Governance & Safety

- **Non-Device CDS**: Certified under US FDA Section 520(o) and India CDSCO Medical Device Rules 2017
- **No Autonomous Decisions**: Model outputs provide observational statistical guidance only
- **Clinician-Led**: All predictions require independent clinical judgment
- **Privacy**: Zero-PHI shadow mode, salted HMAC-SHA256 pseudonymization
- **Audit**: Complete provenance tracking for all predictions and clinician actions