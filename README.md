<p align="center">
  <img src="assets/readme/mind-dm-banner.svg" alt="MIND-DM — Medication-Aware Longitudinal Diabetes Management" width="100%">
</p>

<p align="center">
  <strong>Medication-aware • Longitudinal • Explainable • Clinician-led</strong>
</p>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python"></a>
  <a href="https://react.dev/"><img src="https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react&logoColor=black" alt="React"></a>
  <a href="https://www.typescriptlang.org/"><img src="https://img.shields.io/badge/TypeScript-5-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript"></a>
  <a href="https://vite.dev/"><img src="https://img.shields.io/badge/Vite-5-646CFF?style=flat-square&logo=vite&logoColor=white" alt="Vite"></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/API-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI"></a>
  <a href="https://scikit-learn.org/"><img src="https://img.shields.io/badge/ML-scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="scikit-learn"></a>
  <a href="https://github.com/rudraksha127/Diabitites-Project-By-P-A"><img src="https://img.shields.io/badge/Repository-Research%20Project-173B65?style=flat-square&logo=github&logoColor=white" alt="Repository"></a>
</p>

<p align="center">
  <a href="#overview"><strong>Overview</strong></a> ·
  <a href="#research-objectives"><strong>Research Objectives</strong></a> ·
  <a href="#how-the-system-works"><strong>Workflow</strong></a> ·
  <a href="#patient-workspace"><strong>Patient Workspace</strong></a> ·
  <a href="#architecture"><strong>Architecture</strong></a> ·
  <a href="#getting-started"><strong>Getting Started</strong></a> ·
  <a href="#documentation--diagrams"><strong>Documentation</strong></a>
</p>

---

## Overview

**MIND-DM** (Medication-Aware Longitudinal Diabetes Management) is a research and software engineering project exploring how medication events, longitudinal health observations, and imperfect real-world clinical data can be brought together to support diabetes risk monitoring.

The project focuses on adult Type 2 Diabetes Mellitus (T2DM) follow-up. It combines a Python-based data and modelling platform with a React clinician-facing application.

The central idea is simple:

> Do not look at a glucose value in isolation. Understand the patient's history, the medication context, the quality of the available data, and the uncertainty behind every model output.

MIND-DM is designed as **clinician-facing decision support**, not an autonomous diagnostic or prescribing system. Model outputs require clinical interpretation. The software must not independently change medication or treatment.

## At a glance

| Area | What it does |
|---|---|
| Longitudinal health data | Brings dated glucose, HbA1c, laboratory, vital and clinical observations into a patient timeline |
| Medication intelligence | Represents medication events with their evidence source and lifecycle |
| Data quality | Handles missingness, irregular timestamps, noise, units and provenance |
| Response analysis | Studies patterns observed around medication events and changes |
| Risk modelling | Evaluates statistical, machine-learning and temporal modelling approaches |
| Clinical workspace | Makes trends, warnings, evidence and follow-up needs easier to review |

## Research objectives

The work is organized around five connected objectives.

| ID | Research objective | Main question |
|---|---|---|
| **O1** | Medication and longitudinal health monitoring | How can medication usage and long-term patient health data be analysed together? |
| **O2** | Irregular and noisy clinical data | How can models handle missing, noisy, irregular and patient-generated observations? |
| **O3** | Medication response patterns | Which early patterns may indicate a poor or uncertain response to ongoing medication? |
| **O4** | Short-term risk escalation | Can sustained glucose instability and adverse clinical trends help estimate near-term risk? |
| **O5** | Digital decision awareness | How can evidence-backed AI indicators be presented for timely clinician review? |

Detailed objective mapping: [Research objectives and traceability](docs/RESEARCH_OBJECTIVE_TRACEABILITY.md).

## How the system works

The research pipeline moves from source data to a clinician-reviewable patient view.

```mermaid
flowchart LR
    A["01 · Dataset discovery"] --> B["02 · Ingestion & validation"]
    B --> C["03 · Preprocessing & data quality"]
    C --> D["04 · Longitudinal patient timeline"]
    D --> E["05 · Feature engineering"]
    E --> F["06 · Medication response analysis"]
    F --> G["07 · Model development"]
    G --> H["08 · Evaluation & calibration"]
    H --> I["09 · Explainability & uncertainty"]
    I --> J["10 · Risk estimates & warnings"]
    J --> K["11 · Patient workspace"]
    K -. "Review feedback" .-> G
```

Each stage has an input, a processing step, an output and supporting evidence. The workflow page is intended to expose this journey through `/workflow`; its page specification is documented in [Workflow page specification](docs/frontend/WORKFLOW_PAGE_SPEC.md).

## Patient workspace

The patient workspace is designed to help a clinician understand a patient's health story without jumping between unrelated tools.

| Page | What the clinician can review | Research link |
|---|---|---|
| **Overview** | Patient snapshot, key indicators, trends, risk context and review priorities | O1–O5 |
| **Health Timeline** | Glucose, HbA1c, medication and clinical events over time | O1 |
| **Medication & Response** | Medication history, evidence, adherence signals and observed response | O1, O3 |
| **Risk Prediction** | Prediction horizon, trajectory, contributing features and uncertainty | O4 |
| **Early Warnings** | Timestamped signals, supporting observations and review history | O3–O5 |
| **Data Quality** | Missingness, freshness, irregularity, noise and prediction readiness | O2 |
| **Complication Risk** | Eligible cardiovascular, kidney and eye assessments when validated inputs/models exist | Extension |
| **Care Plan** | Clinician-reviewed monitoring tasks and follow-up status | O5 |

The page-by-page information architecture is maintained in [Patient workspace specification](docs/frontend/PATIENT_WORKSPACE_INFORMATION_ARCHITECTURE.md).

## What makes the research direction distinctive

These are the capabilities the project is designed to investigate and connect—not claims that every feature is already production-ready or clinically validated.

- **Medication-aware longitudinal analysis:** medication events are considered alongside clinical observations.
- **Evidence-aware medication semantics:** a prescription, a dispensing record, a patient report and verified ingestion are not treated as interchangeable evidence.
- **Irregular-time representation:** observation gaps and variable sampling intervals remain visible to downstream processing and modelling.
- **Patient-specific pattern context:** recent changes can be compared with an individual's historical baseline when enough data exists.
- **Prediction reliability:** data sufficiency and uncertainty are considered alongside a risk estimate; the model may abstain when evidence is inadequate.
- **Explainable outputs:** model contributions and the time window behind an output should be inspectable by a clinician.

## Architecture

MIND-DM is organized as a Python backend and a React frontend, supported by research data, configuration, model artifacts, documentation and automated tests.

```mermaid
flowchart TB
    subgraph Users["Human users"]
        C["Clinician / RMP"]
        CC["Care coordinator"]
        P["Patient / caregiver"]
    end

    subgraph Frontend["Frontend · React + TypeScript"]
        UI["Patient workspace"]
        WF["Research workflow view"]
    end

    subgraph Backend["Backend · Python"]
        API["FastAPI application and API routes"]
        REG["Patient registry and clinical services"]
        DATA["Data platform and quality engineering"]
        MED["Medication ledger and response services"]
        ML["Model evaluation and inference"]
        CDS["Risk, warning and clinical review logic"]
    end

    subgraph Persistence["Persistence and evidence"]
        DB[("Database")]
        OBJ[("Protected files / object storage")]
        AUD["Audit and provenance records"]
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
```

The diagram is a logical view; consult the implementation and architecture decision records for deployed topology and exact service boundaries.

## Repository organization

The repository contains application code, research assets, datasets, documentation and verification suites. The map below is an orientation guide; it does not imply that every proposed UI page or research capability is already implemented.

| Path | Purpose |
|---|---|
| `.agents/` | Repository-specific engineering roles and agent guidance |
| `.github/` | CI and deployment workflows |
| `docs/` | Research, architecture, workflows, UI, security and operating specifications |
| `frontend/` | React application, routes, components, API client and frontend tests |
| `backend/src/mind_dm/` | Canonical FastAPI application package (Render service root: `backend/`) |
| `data/` | Dataset manifests and protected/local data locations |
| `configs/` | Dataset, model and application configuration |
| `research/` | Research investigations and experiment material |
| `artifacts/` | Generated model and evaluation artifacts |
| `src/` | Legacy research and compatibility source trees; excluded from the backend service image |\n| `scripts/` | Repeatable research and operations utilities |
| `schemas/` | Canonical and interchange schemas |
| `tests/` | Backend, data, model, API and integration tests |
| `reports/` | Project and experiment reports |
| `MIND-DM-Antigravity-Autonomous-Handoff-v2.0/` | Historical implementation handoff and master blueprint |

For the current code map and a safe objective-wise migration strategy, see [Repository navigation and structure](docs/architecture/REPOSITORY_NAVIGATION.md).

## Use cases and UML

The repository already contains a detailed workflow and modelling specification. The diagrams below provide a quick entry point; the linked documents remain the detailed source of truth.

- [System context](docs/diagrams/01_SYSTEM_CONTEXT.md)
- [End-to-end research workflow](docs/diagrams/02_END_TO_END_RESEARCH_WORKFLOW.md)
- [Clinical use-case diagram (GitHub-rendered)](docs/diagrams/03_CLINICAL_USE_CASES.md) · [editable PlantUML source](docs/diagrams/03_CLINICAL_USE_CASES.puml)
- [Patient review sequence diagram](docs/diagrams/04_PATIENT_REVIEW_SEQUENCE.md)
- [Longitudinal data model / ERD](docs/diagrams/05_LONGITUDINAL_DATA_MODEL.md)
- [Authoritative 11-use-case catalogue](docs/workflows/V2-P06_USE_CASE_CATALOG.md)
- [BPMN and activity diagrams](docs/workflows/V2-P06_BPMN_ACTIVITY_DIAGRAMS.md)
- [Sequence diagrams](docs/workflows/V2-P06_SEQUENCE_DIAGRAMS.md)
- [State machines](docs/workflows/V2-P06_STATE_MACHINES.md)

## Technology stack

Versions and optional dependencies are declared in the repository manifests. The main technologies include:

| Layer | Technology |
|---|---|
| Backend language | Python 3.11–3.12 |
| API framework | FastAPI (optional project extra) |
| Frontend | React 18, TypeScript, Vite |
| Styling | Tailwind CSS |
| Data and scientific computing | NumPy, pandas, Polars, SciPy, PyArrow |
| Classical ML | scikit-learn, XGBoost, LightGBM, CatBoost, statsmodels (optional extras) |
| Deep learning | PyTorch ecosystem (optional extra) |
| Explainability | SHAP and LIME (optional extra) |
| Experiment tracking | MLflow (optional extra) |
| Testing | pytest, Vitest and Playwright |
| Data storage | See the canonical data model and deployment specifications |

## Getting started

### Prerequisites

- Python 3.11 or 3.12
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/rudraksha127/Diabitites-Project-By-P-A.git
cd Diabitites-Project-By-P-A
```

### 2. Configure Python

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
cd backend
pip install -r requirements.txt
pip install -e ".[dev]"
cd ..
```

Install optional modelling extras only when needed:

```bash
pip install -e "./backend[ml,xai]"
# Deep-learning workloads:
pip install -e "./backend[deep-learning]"
```

### 3. Run the frontend

```bash
cd frontend
npm install
npm run dev
```

The Vite development server prints the local URL in the terminal.

### 4. Run checks

Python tests:

```bash
pytest -c backend/pyproject.toml
```

Frontend unit tests and production build:

```bash
cd frontend
npm test
npm run build
```

End-to-end tests:

```bash
npm run test:e2e
```

Some integration and end-to-end tests may require local services and environment variables. Follow the relevant test and deployment documentation before running them.

## Data, privacy and clinical safety

- Do not commit identifiable patient data, credentials, API keys, access tokens or private dataset files.
- Check dataset licences, access conditions and intended-use restrictions before using any source.
- Preserve original values, units, timestamps and provenance when transforming clinical observations.
- Distinguish observed facts from inferred features and model-generated estimates.
- A model prediction is not a diagnosis. It must not autonomously initiate or change treatment.
- Clinical warnings and care suggestions must remain subject to qualified clinician review.
- Use synthetic or properly de-identified data in screenshots, demonstrations and public examples.

Read the [security and privacy specifications](docs/security/) and [clinical intended-use documentation](docs/regulatory/) before using real-world clinical data.

## Documentation & diagrams

Start with [the documentation index](docs/README.md). It links the research objectives, architecture, datasets, models, workflows, frontend specifications, API contracts, testing, security and reports.

## Contributing

1. Read the relevant objective and architecture specification before changing a module.
2. Keep changes focused and add or update tests.
3. Do not move shared code into an objective-specific folder without checking imports and ownership.
4. Update diagrams and documentation when data contracts, routes or workflows change.
5. Never include identifiable patient data in commits, tests or screenshots.

See [CONTRIBUTING.md](CONTRIBUTING.md) if available in the repository, and follow the pull-request checks.

## Project status

MIND-DM contains active application code, extensive research documentation and historical implementation records. Individual modules, model candidates and UI pages have different implementation and validation states. Use the relevant code, test results, model cards and research reports as evidence; do not infer clinical readiness from the presence of a folder or a diagram.

---

<p align="center">
  <strong>MIND-DM — Making longitudinal diabetes data easier to understand, inspect and review.</strong>
</p>
