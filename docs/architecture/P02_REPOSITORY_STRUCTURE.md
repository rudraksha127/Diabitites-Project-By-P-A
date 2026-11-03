# MIND-DM: Repository Structure & Module Design Specification
## Document ID: `P02_REPOSITORY_STRUCTURE.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 02 of 54 — System Architecture & Repository Design  
**Document Version:** 1.0.0  
**Status:** Approved Architectural Specification  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md)  
**Companion Documents:** [P02_SYSTEM_ARCHITECTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SYSTEM_ARCHITECTURE.md) | [P02_TECH_STACK_DECISIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_TECH_STACK_DECISIONS.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md) | [P02_ARCHITECTURE_DECISION_RECORDS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_ARCHITECTURE_DECISION_RECORDS.md) | [P02_SECURITY_PRIVACY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md) | [P02_DEPENDENCY_MAP.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DEPENDENCY_MAP.md)

---

## 1. Repository Layout Overview

The MIND-DM repository is structured into isolated, testable, and modular packages designed for research reproducibility and enterprise MLOps readiness. The directory tree separates research documentation, experimental configurations, source code packages, test suites, and gitignored data and artifact storage:

```
mind-dm/
|-- .env.example                     # Environment template for local configuration & salts
|-- .gitignore                       # Strict data and artifact exclusion rules
|-- pyproject.toml                   # Build system, tool configurations & dependencies
|-- README.md                        # Master orientation and architecture map
|
|-- docs/                            # Structured Documentation Hierarchy
|   |-- research/                    # Prompt 01 Foundation (Scope, RQs, Boundaries, Datasets)
|   |   |-- P01_RESEARCH_SCOPE.md
|   |   |-- P01_RESEARCH_QUESTIONS.md
|   |   |-- P01_EXPERIMENTAL_BOUNDARIES.md
|   |   |-- P01_DATASET_STRATEGY.md
|   |   |-- P01_DECISION_LOG.md
|   |   |-- P01_ACCEPTANCE_CRITERIA.md
|   |-- architecture/                # Prompt 02 Architecture & Engineering Specifications
|   |   |-- P02_SYSTEM_ARCHITECTURE.md
|   |   |-- P02_REPOSITORY_STRUCTURE.md
|   |   |-- P02_TECH_STACK_DECISIONS.md
|   |   |-- P02_DATA_CONTRACTS.md
|   |   |-- P02_ARCHITECTURE_DECISION_RECORDS.md
|   |   |-- P02_SECURITY_PRIVACY.md
|   |   |-- P02_DEPENDENCY_MAP.md
|   |-- datasets/                    # Dataset profiling and data dictionary specs (Future)
|   |-- experiments/                 # Experiment protocols and benchmark run logs (Future)
|   |-- models/                      # Model architecture cards and training configs (Future)
|   |-- evaluation/                  # Clinical validation reports and metric summaries (Future)
|   |-- deployment/                  # API and CDSS integration guides (Future)
|
|-- configs/                         # YAML/Pydantic Configuration Files
|   |-- base_config.yaml             # Universal defaults (random seed, log levels)
|   |-- track_a/                     # Track A experiment and model hyperparameters
|   |-- track_b/                     # Track B experiment and model hyperparameters
|   |-- evaluation/                  # Thresholds for CEGA, calibration, alert density
|
|-- data/                            # Data Directory (Protected & Segregated)
|   |-- manifests/                   # Version-controlled SHA-256 dataset checksums & schemas
|   |-- raw/                         # Raw ingested datasets (GITIGNORED - Local mount only)
|   |-- interim/                     # Temporary harmonized tables (GITIGNORED)
|   |-- processed/                   # Feature-ready Parquet partitions (GITIGNORED)
|   |-- external/                    # Third-party benchmark extracts (GITIGNORED)
|
|-- src/                             # Python Core Source Tree
|   `-- mind_dm/
|       |-- __init__.py
|       |-- data_platform/           # Ingestion, adapters, provenance, pseudonymization
|       |   |-- __init__.py
|       |   |-- adapters/            # Dataset-specific connectors (Shanghai, DiaTrend, UCI)
|       |   |-- pseudonymizer.py     # HMAC-SHA256 salted de-identification
|       |   |-- provenance.py        # Lineage and data manifest generator
|       |   `-- storage.py           # Secure local/remote Parquet reader/writer
|       |
|       |-- data_engineering/        # Parsers, harmonization, canonical models
|       |   |-- __init__.py
|       |   |-- parsers/             # Raw-to-canonical event converters
|       |   |-- harmonizer.py        # Unit conversions (mg/dL, mmol/mol, LOINC, ATC)
|       |   |-- missingness.py       # Missingness masks, gap trackers, irregular deltas
|       |   `-- quality_filters.py   # PISA detection, sensor warmup, rate-of-change filters
|       |
|       |-- feature_engineering/     # Universal feature utilities
|       |   |-- __init__.py
|       |   |-- temporal_encoding.py # Time-of-day, continuous time embeddings (Time2Vec)
|       |   `-- base_features.py     # Base rolling aggregators and window transformers
|       |
|       |-- track_a_cgm/             # Track A Specialized Domain Pipeline
|       |   |-- __init__.py
|       |   |-- cgm_features.py      # TIR, TBR, TAR, CV, MAGE, CONGA, local derivatives
|       |   |-- cgm_dataset.py       # PyTorch Dataset for sliding-window CGM sequences
|       |   `-- pisa_filter.py       # Nocturnal compression artefact discriminator
|       |
|       |-- track_b_t2d/             # Track B Specialized Domain Pipeline
|       |   |-- __init__.py
|       |   |-- longitudinal_features.py # Serial HbA1c velocity, eGFR decline, lab ratios
|       |   |-- medication_features.py   # Regimen lines, switching, PDC adherence proxies
|       |   `-- t2d_dataset.py       # Tabular and sequential longitudinal cohort builders
|       |
|       |-- models/                  # Predictive Model Architectures
|       |   |-- __init__.py
|       |   |-- baselines/           # ARIMA, ElasticNet, naive persistence
|       |   |-- trees/               # LightGBM, XGBoost, CatBoost wrappers
|       |   |-- deep_sequence/       # GRU, LSTM, GRU-D (missingness-aware)
|       |   |-- continuous_time/     # Neural ODEs (torchdiffeq)
|       |   |-- transformers/        # PatchTST, iTransformer implementations
|       |   |-- ensembles/           # Stacking and blending meta-learners
|       |   `-- mind_dm_net/         # Proposed unified uncertainty-aware architecture
|       |
|       |-- evaluation/              # Clinical & Statistical Validation
|       |   |-- __init__.py
|       |   |-- error_grids.py       # Clarke (CEGA) and Parkes (PEGA) implementations
|       |   |-- metrics.py           # MAE, RMSE, AUPRC, AUROC, Brier, ECE
|       |   |-- calibration.py       # Temperature scaling, reliability diagrams
|       |   |-- conformal.py         # Split conformal prediction interval estimators
|       |   |-- stress_testing.py    # Synthetic MCAR/MAR dropouts & noise injection
|       |   `-- splitters.py         # Patient-level grouped chronological splitters
|       |
|       |-- explainability/          # Interpretability & Attribution
|       |   |-- __init__.py
|       |   |-- shap_explainer.py    # Dynamic TreeSHAP & KernelSHAP wrappers
|       |   |-- temporal_ig.py       # Temporal Integrated Gradients for time-series
|       |   `-- stability.py         # Explanation stability score under perturbation
|       |
|       |-- risk_engine/             # Alert Generation & Clinical Escalation
|       |   |-- __init__.py
|       |   |-- warning_generator.py # Prediction-to-alert conversion logic
|       |   |-- lead_time.py         # Warning lead-time benchmarking
|       |   |-- alert_damper.py      # Duplicate alert suppression & rate limiter
|       |   |-- metacognitive_gate.py# Task E data-quality & abstention engine
|       |   `-- escalation.py        # Green/Amber/Red triage routing
|       |
|       |-- mlops/                   # Tracking & Governance
|       |   |-- __init__.py
|       |   |-- registry.py          # MLflow model registration & artifact tagging
|       |   |-- drift_monitor.py     # Data distribution shift & PSI monitoring
|       |   `-- retraining_gate.py   # Automated performance gate before deployment
|       |
|       `-- api/                     # Service Endpoints & Integration
|           |-- __init__.py
|           |-- main.py              # FastAPI app initialization
|           |-- routes/              # Forecast, Warning, and XAI endpoints
|           `-- schemas.py           # Request and response Pydantic contracts
|
|-- tests/                           # Automated Verification Suite
|   |-- __init__.py
|   |-- unit/                        # Fast isolated unit tests
|   |-- integration/                 # Pipeline and multi-module workflow tests
|   `-- contracts/                   # Pydantic schema validation & data contract tests
|
|-- experiments/                     # Experiment Execution Scripts & Notebooks
|-- scripts/                         # CLI utilities for data auditing & environment verification
`-- artifacts/                       # Local model checkpoints & run logs (GITIGNORED)
```

---

## 2. Module Boundaries & Dependency Invariants

To maintain clean separation of concerns and avoid circular dependencies, the codebase enforces the following architectural dependency rules:

1. **Unidirectional Layer Ingestion:**  
   `data_platform` $\to$ `data_engineering` $\to$ `feature_engineering` $\to$ `models` $\to$ `evaluation` / `explainability` / `risk_engine`.  
   Lower layers must **never** import from higher layers.
2. **Track Independence:**  
   `track_a_cgm` and `track_b_t2d` are peer domain modules.  
   `track_a_cgm` must **never** import from `track_b_t2d`, and vice versa.  
   Any shared code (e.g., date arithmetic, generic rolling metrics) must reside in `feature_engineering` or `data_engineering`.
3. **Model Decoupling:**  
   Model classes in `src/mind_dm/models` accept standardized numerical matrices or PyTorch Tensors. They are agnostic to dataset-specific formats and do not perform file I/O or raw data parsing.
4. **Pure Evaluation Functions:**  
   Functions in `src/mind_dm/evaluation` (such as Clarke Error Grid or Expected Calibration Error) are purely functional and accept predicted vs. actual arrays, returning structured evaluation dataclasses.

---

## 3. Code Quality & Formatting Conventions

- **Formatting:** Enforced via `ruff` with a line-length limit of 100 characters.
- **Type Annotations:** Full type annotations required for all public functions and classes, validated under strict `mypy`.
- **Docstrings:** Google Python Style Guide docstrings detailing Args, Returns, and Raises.
- **Testing:** Every new module in `src/mind_dm` must be accompanied by corresponding unit tests in `tests/unit/` targeting $\ge 85\%$ line coverage.
