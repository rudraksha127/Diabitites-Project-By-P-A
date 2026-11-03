# MIND-DM: Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System

[![Python Version](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)
[![Architecture Status](https://img.shields.io/badge/Architecture-Prompt%2002%20Approved-green.svg)](docs/architecture/P02_SYSTEM_ARCHITECTURE.md)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

---

## 1. Executive Summary

**MIND-DM** (*Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System*) is a research-grade, clinically grounded AI architecture designed to support clinical decision-making across two distinct temporal scales of diabetes:
- **Track A (Physiological CGM Time-Series Intelligence):** High-frequency 5-minute continuous glucose forecasting, acute hypoglycemic/hyperglycemic event classification, sensor artefact/PISA discrimination, and conformal uncertainty prediction.
- **Track B (Longitudinal Type 2 Diabetes Intelligence):** Multi-year ambulatory electronic health record modeling, structured medication transitions (Metformin, SGLT2i, GLP-1 RA, DPP-4i, Insulins), outpatient $\text{HbA}_{1c}$ deterioration prediction, and exploratory complication risk analysis.

### Regulatory & Clinical Decision Support (CDSS) Scope
MIND-DM operates strictly under a **Clinical Decision Support System (CDSS)** paradigm. It is engineered to augment endocrinologists, primary care physicians, and patients with calibrated risk intelligence. It does **not** perform autonomous medical diagnoses, autonomous prescription changes, or automated closed-loop insulin delivery.

---

## 2. Programme Documentation Map

The project is governed by a 54-prompt structured research roadmap. Documentation is strictly versioned and partitioned:

### Research Foundation (Prompt 01)
- [`docs/research/P01_RESEARCH_SCOPE.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) — Research Vision, Multi-Scale Hierarchy, and Clinical Non-Goals.
- [`docs/research/P01_RESEARCH_QUESTIONS.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_QUESTIONS.md) — Research Questions (RQ1–RQ7), Formal Hypotheses, and Task Specs (Tasks A–E).
- [`docs/research/P01_EXPERIMENTAL_BOUNDARIES.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md) — Track A vs Track B Segregation & Anti-Pattern Rules.
- [`docs/research/P01_DATASET_STRATEGY.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DATASET_STRATEGY.md) — Candidate Dataset Evaluation Matrix (9 datasets) & Harmonization Rules.
- [`docs/research/P01_DECISION_LOG.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DECISION_LOG.md) — Scientific Decision Records (SDR-001 to SDR-008) and Open Questions Ledger.
- [`docs/research/P01_ACCEPTANCE_CRITERIA.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_ACCEPTANCE_CRITERIA.md) — 14-Stage Dependency DAG, Multi-Dimensional Metrics Portfolio, and Gating Tests.

### Technical Architecture & Repository Design (Prompt 02)
- [`docs/architecture/P02_SYSTEM_ARCHITECTURE.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SYSTEM_ARCHITECTURE.md) — Complete 9-Layer Architecture & Core System Workflows.
- [`docs/architecture/P02_REPOSITORY_STRUCTURE.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_REPOSITORY_STRUCTURE.md) — Modular Repository Layout, Package Responsibilities & Conventions.
- [`docs/architecture/P02_TECH_STACK_DECISIONS.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_TECH_STACK_DECISIONS.md) — Technology Selection, Versioning, Alternatives, and Justification.
- [`docs/architecture/P02_DATA_CONTRACTS.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md) — Pydantic Validation Schemas, Canonical Events, and Provenance Contracts.
- [`docs/architecture/P02_ARCHITECTURE_DECISION_RECORDS.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_ARCHITECTURE_DECISION_RECORDS.md) — Architecture Decision Records (ADR-001 to ADR-009).
- [`docs/architecture/P02_SECURITY_PRIVACY.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md) — De-identification, HIPAA/GDPR Safeguards, and Data Governance.
- [`docs/architecture/P02_DEPENDENCY_MAP.md`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DEPENDENCY_MAP.md) — Layer Dependency DAG, Inter-Module Isolation, and Rules.

---

## 3. High-Level System Architecture

```
+-------------------------------------------------------------------------------------------------+
|                                 MIND-DM LOGICAL SYSTEM LAYERS                                   |
+-------------------------------------------------------------------------------------------------+
| 1. DATA PLATFORM LAYER       | Adapters, Ingestion, Provenance, Pseudonymization, Lineage       |
| 2. DATA ENGINEERING LAYER    | Parsers, Harmonization (mg/dL), Canonical Events, Missingness    |
| 3. FEATURE ENGINEERING LAYER | Track A (Variability, TIR) | Track B (Regimen Transitions, Labs) |
| 4. MACHINE LEARNING LAYER    | Baselines, GBDTs, LSTMs, Neural ODEs, PatchTST, Ensembles       |
| 5. MODEL EVALUATION LAYER    | CEGA/PEGA Grids, AUPRC, Conformal Uncertainty, Shift Audits     |
| 6. EXPLAINABLE AI LAYER      | Temporal Integrated Gradients, Dynamic TreeSHAP, Stability Tests |
| 7. RISK INTELLIGENCE LAYER   | Warning Conversion, Lead-Time Optimization, Alert Fatigue Control|
| 8. APPLICATION & UI LAYER    | Clinician & Patient Dashboards, Longitudinal Risk Review         |
| 9. MLOPS & GOVERNANCE LAYER  | MLflow Registry, Artifact Versioning, Retraining Gates, Auditing |
+-------------------------------------------------------------------------------------------------+
```

---

## 4. Getting Started (Development Setup)

### Prerequisites
- Python 3.11 or 3.12 (64-bit recommended)
- Git (configured with LongPaths support on Windows)

### Environment Initialization
```bash
# Clone or navigate to the workspace
cd "c:\Users\lucky\OneDrive\Desktop\Diabities by Ankita Ma'am"

# Create virtual environment
python -m venv .venv
source .venv/Scripts/activate  # On Windows PowerShell: .venv\Scripts\Activate.ps1

# Upgrade packaging tools
pip install --upgrade pip setuptools wheel

# Install core development dependencies
pip install -e ".[dev]"

# Optional: Install deep learning and ML packages
pip install -e ".[ml,deep-learning,xai,tracking,api,viz]"
```

---

## 5. Research Integrity & Invariants

All development in MIND-DM strictly enforces the following core invariants:
1. **Zero Real Patient Data in Git:** Enforced via comprehensive `.gitignore` rules and automated pre-commit scanners.
2. **Prescription $\neq$ Ingestion:** Medication records are modeled as intended therapy with adherence uncertainty.
3. **No Unjustified Cross-Track Merging:** Track A (CGM) and Track B (EHR) remain strictly independent until a verified joint cohort is formally ingested.
4. **No Universal 98% Accuracy:** Replaced with clinically grounded Clarke Error Grid Analysis (CEGA) and calibrated probabilistic scoring.
