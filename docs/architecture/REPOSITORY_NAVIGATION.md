# MIND-DM Repository Navigation & Structure Guide

This document explains the repository as it exists today and defines a safe direction for future cleanup. It is deliberately not a bulk-move instruction: existing Python imports, API contracts, tests, deployment workflows and historical research records must remain valid.

## 1. Current top-level map

```text
Diabitites-Project-By-P-A/
├── .agents/                       # Repository-specific agent roles and skills
├── .github/                       # CI and deployment workflows
├── MIND-DM-Antigravity-Autonomous-Handoff-v2.0/
│                                  # Historical master blueprint and handoff material
├── artifacts/                     # Generated model and evaluation artifacts
├── configs/                       # Dataset, model and application configuration
├── data/                          # Dataset manifests and protected/local data folders
├── docs/                          # Research and engineering documentation
├── frontend/                      # React + TypeScript application (Vercel root)
├── backend/                       # FastAPI runtime package (Render root)
├── reports/                       # Project and experiment reports
├── schemas/                       # Canonical and interchange schemas
├── scripts/                       # Repeatable utilities and workflows
├── src/                           # Legacy research / compatibility source trees (not deployed)
├── tests/                         # Automated verification
├── .env.example                   # Research/local environment template
└── Dockerfile.frontend
```

## 2. Python source map

The canonical backend Python package is located at `backend/src/mind_dm/` and is organized by reusable domain responsibility, not by a single research objective:

| Current package | Responsibility | Objectives it can support |
|---|---|---|
| `api/` | HTTP routes and application boundary | O1–O5 |
| `client/` | Internal API/client utilities | O5 |
| `clinical/` | Clinical review and decision-support workflows | O3–O5 |
| `core/` | Shared configuration and application foundations | O1–O5 |
| `data/` | Data-facing application interfaces | O1–O2 |
| `data_engineering/` | Parsing, cleaning, harmonization and transformations | O1–O2 |
| `data_platform/` | Ingestion, provenance, canonical data and storage | O1–O2 |
| `evaluation/` | Model and pipeline validation | O2–O4 |
| `experiments/` | Reproducible experiment execution | O3–O4 |
| `explainability/` | Feature and prediction explanations | O4–O5 |
| `feature_engineering/` | Clinical, medication and temporal features | O1–O4 |
| `inference/` | Model loading and prediction services | O4–O5 |
| `interop/` | Healthcare interoperability adapters | O1, O5 |
| `labeling/` | Outcome and target construction | O3–O4 |
| `medications/` | Medication event ledger and medication semantics | O1, O3 |
| `mlops/` | Model lifecycle, splits and promotion controls | O3–O5 |
| `models/` | Baseline, ML, recurrent and fusion model implementations | O3–O4 |
| `optimization/` | Hyperparameter and experiment optimization | O3–O4 |
| `patient_portal/` | Patient-contributed observations and consent flows | O1, O2, O5 |
| `registry/` | Patient identity and longitudinal record registry | O1, O5 |
| `risk_engine/` | Risk policy and risk-output orchestration | O4–O5 |
| `security/` | Authentication, authorization and tenant isolation | O5 |
| `track_a_cgm/`, `track_b_t2d/` | Research/data-track-specific logic | O1–O4 |
| `training/` | Training entry points and orchestration | O3–O4 |
| `utils/` | Shared utilities | O1–O5 |

**Architecture rule:** keep cross-cutting packages in their domain locations. Do not create five copies of ingestion, evaluation, security or feature code simply to make the tree look objective-wise.

## 3. Frontend source map today

```text
frontend/src/
├── api/             # API client and shared request/response types
├── components/      # Current UI components
│   ├── dashboard/
│   ├── diarisk/
│   ├── inference/
│   ├── interop/
│   ├── medication/
│   ├── patient/
│   ├── portal/
│   └── ui/
├── routes/          # Route inventory and role metadata
├── styles/          # Theme and design tokens
└── tests/           # Frontend tests
```

The current app composition is in `frontend/src/App.tsx`. The DiaRisk research dashboard components live under `frontend/src/components/diarisk/`. These are the first candidates for incremental decomposition, not immediate deletion.

## 4. Recommended frontend destination

As pages are implemented, move toward feature ownership. A feature should own its page, components, hooks, API adapter and types; shared primitives remain in `components/ui`.

```text
frontend/src/
├── app/
│   ├── App.tsx
│   ├── routes/
│   ├── navigation/
│   └── providers/
├── components/
│   ├── ui/
│   ├── layout/
│   ├── charts/
│   └── shared/
├── features/
│   ├── workflow/
│   ├── patients/
│   ├── patient-overview/
│   ├── health-timeline/
│   ├── medication-response/
│   ├── risk-prediction/
│   ├── early-warnings/
│   ├── data-quality/
│   ├── complication-risk/
│   └── care-plan/
├── services/
│   ├── api/
│   └── inference/
├── hooks/
├── types/
├── utils/
├── styles/
└── tests/
```

This is a **target structure**, not a statement that all these directories currently exist.

## 5. Objective-wise traceability without duplicated code

Use the objective map in [RESEARCH_OBJECTIVE_TRACEABILITY.md](../RESEARCH_OBJECTIVE_TRACEABILITY.md) to answer:

- Which current source modules support an objective?
- Which datasets and experiment protocols are relevant?
- Which metrics and reports validate the work?
- Which patient pages display the result?

Keep code in the domain package that owns it. Use objective-level README files, experiment manifests and traceability documents to make the research story easy to follow.

## 6. Safe migration sequence

1. Capture the current branch, tree and test baseline.
2. Add this navigation guide and module ownership notes.
3. Identify imports and tests before moving any file.
4. Extract one frontend feature at a time behind the existing API types.
5. Add compatibility exports only where needed.
6. Run Python, Vitest, Playwright and CI checks after each migration.
7. Remove legacy code only after references and test coverage are proven absent.

## 7. Naming conventions

- Python packages and modules: `snake_case`.
- React components: `PascalCase.tsx`.
- React hooks: `useSomething.ts`.
- Objective identifiers: `O1` through `O5`.
- Workflow identifiers: preserve the existing `WF-01` through `WF-11` catalogue.
- Model experiments: store a config, dataset/split reference, code revision and metrics together.
