# ADR-001: Application Stack, Data Platform & Legacy Migration Architecture

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal Systems Architect & CTO
- **Related prompt/requirement:** V2-P00, V2-P07, D-010, D-017
- **Reviewers:** Lead ML Researcher, Full-Stack Lead, Backend Security Engineer

---

## 1. Context
The MIND-DM repository contains legacy artifacts developed through P01–P20, comprising 1,281 files, 89MB of data, configurations, models, and 338 passing unit/integration tests on Python 3.12. The system must support two segregated research tracks (Track A CGM short-term and Track B Longitudinal EHR outpatient follow-up) while building a production-grade clinician application.

We need a clear architectural decision on technology stack, component retention, and data processing engines.

---

## 2. Decision Drivers
- **Security/Privacy:** Strict tenant isolation, DPDP Act 2023 compliance, in-country data hosting (India).
- **Clinical/Research Safety:** Deterministic reproducibility, strict patient-level clustered cross-validation, zero future data leakage.
- **Reliability/Performance:** Sub-second timeline rendering, high-throughput tabular processing, typed schema contracts.
- **Maintainability:** Modular package structure (`src/mind_dm/`), clear separation of data engineering, modeling, and application APIs.

---

## 3. Options Considered

| Option | Benefits | Costs / Risks | Evidence |
|:---|:---|:---|:---|
| **Option A: Total Rewrite from Scratch** | Clean slate without legacy debt. | Discards 338 passing tests, proven canonical schemas, signal quality engines, and benchmark pipelines. High risk, delayed time-to-market. | Rejected based on V2-P00 audit findings. |
| **Option B: Retain Legacy As-Is without V2 Restructuring** | Zero upfront migration effort. | Retains unverified research sequence models (LSTM/GRU), unaddressed data partner blockers, lack of multi-tenancy. | Rejected per Master PRD. |
| **Option C: Hybrid Selective Modernization (FastAPI + Polars/PyTorch + React/TS)** | Retains verified data engineering (P09-P14), baselines (P16), and boosted trees (P17); holds deep models as research references; adds modern typed API and clinician UI. | Requires refactoring pipelines for strict immutability and provenance tracking. | **ACCEPTED** (Matches V2-P00 classification). |

---

## 4. Decision
We select **Option C**:
1. **Core Backend & Data Stack:** Python 3.12, FastAPI, Polars (high-performance columnar processing), PyArrow, Scikit-Learn, LightGBM/XGBoost/CatBoost, and PyTorch (for research sequence adapters).
2. **Database & Storage:** PostgreSQL 16 with Row-Level Security (RLS) for tenant isolation; S3-compatible encrypted object storage for de-identified datasets and model artifacts.
3. **Frontend Application:** React 18+ with TypeScript, Vite, TailwindCSS, and TanStack Query for the clinician portal.
4. **Legacy Code Disposition:**
   - **RETAIN:** `canonical_schemas.py`, `provenance.py`, statistical baselines (`models/baselines/`), boosted tree benchmarks (`models/boosting/`), and test suite.
   - **ADAPT:** Pipelines, normalization, missingness encoders, and Optuna optimization frameworks.
   - **REFERENCE_ONLY:** LSTM and GRU deep models held as conditional research assets.

---

## 5. Consequences
- **Positive:** Preserves 338 validated tests; accelerates development of clinician timeline UI; maintains strict mathematical rigor in baselines.
- **Negative:** Deep recurrent models cannot be promoted to active clinical paths until large-scale longitudinal cohorts are secured (D-016).
- **Operational:** Python 3.12 established as mandatory runtime environment across all CI/CD pipelines.

---

## 6. Validation
Validated via automated test runner: all 338 legacy unit and integration tests execute and pass cleanly on Python 3.12 (`py -3.12 -m pytest tests/`).
