# MIND-DM: Technology Stack Evaluation & Selection
## Document ID: `P02_TECH_STACK_DECISIONS.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 02 of 54 — System Architecture & Repository Design  
**Document Version:** 1.0.0  
**Status:** Approved Architectural Specification  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_DECISION_LOG.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DECISION_LOG.md)  
**Companion Documents:** [P02_SYSTEM_ARCHITECTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SYSTEM_ARCHITECTURE.md) | [P02_REPOSITORY_STRUCTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_REPOSITORY_STRUCTURE.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md) | [P02_ARCHITECTURE_DECISION_RECORDS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_ARCHITECTURE_DECISION_RECORDS.md) | [P02_SECURITY_PRIVACY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md) | [P02_DEPENDENCY_MAP.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DEPENDENCY_MAP.md)

---

## 1. Technology Evaluation Matrix & Decision Summary

The technology stack for MIND-DM is selected to balance state-of-the-art clinical machine learning capabilities with strict software reliability, reproducible packaging, and zero external dependency bloat:

```
+----------------------------------------------------------------------------------------------------+
|                                    TECHNOLOGY SELECTION SUMMARY                                    |
+----------------------------------------------------------------------------------------------------+
|  LAYER               SELECTED TECHNOLOGY      VERSION        ALTERNATIVES EVALUATED                |
|  -----------------   -----------------------  -------------  ------------------------------------  |
|  Language & Runtime  Python                   3.11 / 3.12    R, C++, Julia                         |
|  Data Frames         Polars + Pandas (Hybrid) 0.20+ / 2.2+   Pure Pandas, Dask, Spark              |
|  Data Storage        Apache Parquet (PyArrow) 15.0+          CSV, HDF5, Feather, SQLite            |
|  Scientific & Stats  NumPy, SciPy, Scikit     1.26+, 1.12+   JAX, Julia Stats                      |
|  Gradient Boosting   LightGBM + CatBoost      4.3+ / 1.2+    XGBoost-only, H2O                     |
|  Deep Learning       PyTorch + PyTorch Light  2.2+ / 2.2+    TensorFlow, JAX, Keras                |
|  Continuous-Time DL  torchdiffeq (Neural ODE) 0.2.3+         DiffEqFlux (Julia), custom RK4        |
|  Explainability      SHAP + Captum (PyTorch)  0.45+ / 0.7+   LIME-only, Saliency maps              |
|  Experiment Tracking MLflow (Local file-store)2.11+          Weights & Biases, Neptune, ClearML    |
|  Configuration       Pydantic Settings + YAML 2.6+ / 6.0+    Hydra, Dynaconf, ConfigParser         |
|  API Service         FastAPI + Uvicorn        0.110+         Flask, Django REST, Tornado           |
|  Quality & Testing   Pytest, Ruff, Mypy       8.0+, 0.3+     Flake8, Black, Pylint                 |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. In-Depth Component Evaluation & Justification

### 2.1 Core Runtime & Scientific Foundations
- **Selected: Python 3.11+ (CPython)**
  - *Why needed:* Uncontested ecosystem dominance for deep learning, clinical time-series research, and healthcare data science. Python 3.11 introduces significant runtime speedups ($10\%\text{--}25\%$ faster CPython bytecode) and enhanced exception groups.
  - *Alternatives considered:* R (strong biostatistics, but severely inferior for production deep sequence architectures and transformer deployments); Julia (excellent differential equations, but lacking medical device production tooling).

### 2.2 Tabular & Time-Series Data Manipulation
- **Selected: Polars (Engine) + Pandas (Ecosystem Compatibility)**
  - *Why needed:* Track A involves high-frequency CGM streaming ($>288$ points/day per patient across thousands of days). Polars provides multithreaded, SIMD-accelerated, zero-copy query execution on Apache Arrow memory, processing gigabyte-scale sensor dumps in seconds. Pandas is retained for seamless scikit-learn and MLflow compatibility.
  - *Alternatives considered:* Pure Pandas (prone to high memory footprint and single-threaded bottlenecks during rolling window calculations); Apache Spark (unnecessary distributed infrastructure overhead for single-node research workloads).

### 2.3 Storage Format & Data Persistence
- **Selected: Apache Parquet (via PyArrow)**
  - *Why needed:* Columnar compression (Snappy / ZSTD), strict type preservation, dictionary encoding for categorical medical codes (ICD-10, ATC), and fast partition pruning by patient ID and year.
  - *Alternatives considered:* CSV (no type safety, massive disk bloat, loss of floating-point precision); HDF5 (brittle file corruption under multi-process concurrency; security vulnerabilities); SQLite (suitable for transactional queries, but sub-optimal for high-throughput vectorized columnar tensor loading).

### 2.4 Classical Machine Learning & Tree Ensembles
- **Selected: LightGBM + CatBoost (with Scikit-learn Baselines)**
  - *Why needed:*
    - *LightGBM:* Unrivaled speed and memory efficiency for windowed time-series regression and lag features.
    - *CatBoost:* Best-in-class native handling of high-cardinality categorical variables in Track B EHR data (e.g., hundreds of ICD-10 diagnostic codes and medication classes) without requiring sparse one-hot explosion.
  - *Alternatives considered:* XGBoost alone (strong baseline, but slower on categorical EHR encoding compared to CatBoost); Auto-sklearn / AutoML (opaque search space, unsuitable for rigorous clinical hypothesis testing).

### 2.5 Deep Learning & Time-Series Architectures
- **Selected: PyTorch 2.2+ & PyTorch Lightning**
  - *Why needed:* Dynamic computational graph, native tensor operations, seamless integration with custom recurrent cells (e.g., GRU-D with exponential hidden state decay), and deep transformer backbones (PatchTST, iTransformer). PyTorch Lightning guarantees reproducible training loops, checkpointing, and multi-GPU scalability without boilerplate errors.
  - *Specialized Component: `torchdiffeq` (Neural Ordinary Differential Equations):*
    - Essential for addressing Research Question RQ1 and RQ4 (continuous-time representation of irregular observation intervals without artificial interpolation).
  - *Alternatives considered:* TensorFlow / Keras (less flexible for custom differential equation layers and research experimentation).

### 2.6 Explainable AI (XAI)
- **Selected: SHAP (TreeSHAP) + Captum (PyTorch Temporal Integrated Gradients)**
  - *Why needed:*
    - *TreeSHAP:* Mathematically grounded, exact Shapley values for gradient-boosted models in Track B, attributing risk escalation to specific clinical covariates.
    - *Captum / Integrated Gradients:* Axiomatically sound feature attribution for deep neural sequences in Track A, highlighting critical antecedent sensor timestamps.
  - *Alternatives considered:* LIME alone (sampling instability and non-deterministic attributions make it hazardous for medical decision support); Attention weights alone (attention is not explanation; attention weights do not reliably reflect feature importance).

### 2.7 Experiment Tracking & Artifact Governance
- **Selected: MLflow (Local Filesystem Mode)**
  - *Why needed:* Open-source, self-hosted, zero external cloud lock-in. Logs parameters, metrics (CEGA zones, ECE, AUPRC), model weights, and calibration matrices locally in `artifacts/mlruns`.
  - *Alternatives considered:* Weights & Biases / Neptune.ai (requires cloud accounts and external API keys, violating strict on-premises clinical data governance and privacy policies).

### 2.8 Configuration Management
- **Selected: Pydantic v2 + YAML**
  - *Why needed:* Type-safe configuration validation at application startup. Detects invalid hyperparameters, out-of-range clinical thresholds, or missing paths before expensive training or inference begins.
  - *Alternatives considered:* Hydra (feature-rich, but adds complex OmegaConf syntax and debugging friction).

### 2.9 Application Service API & Frontend Evaluation
- **Selected: FastAPI + Uvicorn**
  - *Why needed:* Asynchronous Python web framework with native Pydantic v2 schema validation, automatic OpenAPI / Swagger documentation generation, and high throughput for serving predictions and alerts.
  - *Frontend Evaluation (React / Next.js):*
    - *Decision:* Deferred. The primary focus of Prompt 02 is research architecture and core backend foundation. A lightweight React or Next.js clinician dashboard will be introduced in Prompt 13 (Application Layer) once validated risk intelligence models are established.

### 2.10 Testing, Type Checking & Linting Tooling
- **Selected: Pytest, Ruff, Mypy**
  - *Pytest:* Parametrized unit tests, test fixtures, and coverage reporting (`pytest-cov`).
  - *Ruff:* Ultra-fast Rust-based linter and formatter replacing Black, Flake8, and isort in a single unified tool.
  - *Mypy:* Strict static type checker ensuring type safety across data contracts and neural tensors.
