# MIND-DM: Architecture Decision Records (ADR)
## Document ID: `P02_ARCHITECTURE_DECISION_RECORDS.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 02 of 54 — System Architecture & Repository Design  
**Document Version:** 1.0.0  
**Status:** Approved Architectural Specification  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_DECISION_LOG.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DECISION_LOG.md)  
**Companion Documents:** [P02_SYSTEM_ARCHITECTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SYSTEM_ARCHITECTURE.md) | [P02_REPOSITORY_STRUCTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_REPOSITORY_STRUCTURE.md) | [P02_TECH_STACK_DECISIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_TECH_STACK_DECISIONS.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md) | [P02_SECURITY_PRIVACY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md) | [P02_DEPENDENCY_MAP.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DEPENDENCY_MAP.md)

---

## 1. Architectural Decision Index

```
+----------------------------------------------------------------------------------------------------+
|                                    ADR REGISTRY INDEX                                              |
+----------------------------------------------------------------------------------------------------+
| ADR-001: Modular Python Monorepo with Clean Layer Decoupling                       --> APPROVED    |
| ADR-002: Ingestion-Time HMAC-SHA256 Salted Pseudonymization                        --> APPROVED    |
| ADR-003: Apache Parquet Columnar Storage on Arrow Memory as Primary Data Format    --> APPROVED    |
| ADR-004: Polars-First Time-Series Transformation Engine with Pandas Boundary Bridge --> APPROVED    |
| ADR-005: Pydantic v2 Immutable Schema Enforcement across System Boundaries          --> APPROVED    |
| ADR-006: Self-Hosted Local MLflow Artifact & Model Tracking (Zero Cloud Leakage)   --> APPROVED    |
| ADR-007: Strict Code-Level Isolation between Track A and Track B Packages          --> APPROVED    |
| ADR-008: Metacognitive Task E Selective Prediction & Abstention Engine              --> APPROVED    |
| ADR-009: Decoupled FastAPI Asynchronous Service for CDSS Integration               --> APPROVED    |
+----------------------------------------------------------------------------------------------------+
```

---

### ADR-001: Modular Python Monorepo with Clean Layer Decoupling
- **Status:** APPROVED
- **Context:** MIND-DM encompasses multi-scale clinical data pipelines, specialized machine learning architectures, statistical evaluation, explainability, and warning dispatch. Managing these as fragmented micro-repositories creates versioning drift and slows research velocity.
- **Decision:** Organize MIND-DM as a cohesive, modular Python monorepo under `src/mind_dm`, governed by a single `pyproject.toml` and enforced unidirectional import boundaries.
- **Rationale:** Maximizes code reuse for cross-cutting components (data platform, metrics, calibration) while preserving strict modular isolation between domain tasks.
- **Alternatives Considered:** Multiple independent git repositories (overhead of local package linking and synchronization); Flat single-directory scripts (leads to spaghetti code, circular imports, and zero maintainability).
- **Consequences:** All internal modules import via absolute paths (`mind_dm.data_platform...`); layer dependency rules must be verified in automated tests.

---

### ADR-002: Ingestion-Time HMAC-SHA256 Salted Pseudonymization
- **Status:** APPROVED
- **Context:** Medical datasets contain patient identifiers (e.g., medical record numbers, hospital encounter numbers) that fall under HIPAA Protected Health Information (PHI) and GDPR Article 9 special category data.
- **Decision:** Mandate irreversible HMAC-SHA256 salted hashing at the earliest ingestion point in `data_platform.pseudonymizer`. The master cryptographic salt is loaded exclusively from the local `.env` file and is never committed to source control.
- **Rationale:** Guarantees that no raw institutional identifiers ever reach processed data partitions, logs, or model inputs, preventing accidental re-identification.
- **Alternatives Considered:** Plain unsalted SHA-256 (vulnerable to dictionary rainbow table attacks on sequential medical record numbers); Reversible symmetric encryption (creates key escrow vulnerabilities and HIPAA compliance overhead).
- **Consequences:** Cross-dataset patient tracking is prevented unless an identical salt and identifier space is explicitly authorized.

---

### ADR-003: Apache Parquet Columnar Storage on Arrow Memory as Primary Format
- **Status:** APPROVED
- **Context:** High-frequency CGM data ($>10^7$ rows) and longitudinal EHR encounter tables require high-speed disk I/O, rigorous schema persistence, and compact compression.
- **Decision:** Establish Apache Parquet (`.parquet` using PyArrow) as the universal intermediate and processed storage format across all pipeline stages.
- **Rationale:** Columnar layout allows reading only required feature columns; Snappy/ZSTD compression reduces disk usage by $>80\%$ compared to raw CSV; native schema preservation prevents silent type conversions (e.g., float precision loss, timestamp truncation).
- **Alternatives Considered:** CSV (lacks schema, slow parsing, large footprint); HDF5 (complex C-library dependencies, concurrency file locking bugs).
- **Consequences:** All raw CSV/JSON dumps must be converted to Parquet in the Data Engineering layer before downstream consumption.

---

### ADR-004: Polars-First Time-Series Transformation Engine with Pandas Boundary Bridge
- **Status:** APPROVED
- **Context:** Computing rolling metrics (MAGE, TIR, rolling standard deviations) across millions of CGM timestamps is a computational bottleneck in pure Pandas.
- **Decision:** Utilize Polars for high-throughput, multithreaded data extraction, windowing, and transformation in `data_engineering` and `feature_engineering`. Convert to Pandas DataFrames or NumPy arrays only at the boundary when handing off to Scikit-learn or PyTorch DataLoader builders.
- **Rationale:** Polars executes queries up to $10\times\text{--}50\times$ faster with lower peak memory usage due to its Apache Arrow native query engine, enabling rapid iteration on large patient cohorts.
- **Alternatives Considered:** Dask (distributed scheduling overhead unnecessary on single developer workstation); Pure Pandas (excessive runtime on fine-grained rolling time-series calculations).

---

### ADR-005: Pydantic v2 Immutable Schema Enforcement across Boundaries
- **Status:** APPROVED
- **Context:** In healthcare machine learning pipelines, unvalidated dictionaries and untyped tuples lead to silent failures, missing feature columns, and corrupted units (e.g., treating $\text{mmol/L}$ as $\text{mg/dL}$).
- **Decision:** Enforce immutable (`frozen=True`) Pydantic v2 data models for all canonical records, prediction outputs, evaluation reports, and warning events at module boundaries.
- **Rationale:** Pydantic v2 provides Rust-accelerated validation with virtually zero runtime penalty, catching out-of-range clinical values ($G < 20\text{ mg/dL}$ or $> 600\text{ mg/dL}$) instantly.
- **Alternatives Considered:** Standard Python `dataclasses` (no automatic runtime constraint validation); Untyped dictionaries (error-prone, lack IntelliSense documentation).

---

### ADR-006: Self-Hosted Local MLflow Artifact & Model Tracking (Zero Cloud Leakage)
- **Status:** APPROVED
- **Context:** Logging experimental model weights, metrics, and calibration artifacts to external cloud platforms risks violating clinical Data Use Agreements (DUAs) and privacy regulations.
- **Decision:** Implement MLflow tracking using a local directory (`artifacts/mlruns`) with zero external network connectivity.
- **Rationale:** Provides an interactive tracking UI, artifact lineage, and metric comparison without transmitting any experimental data or metadata over the public internet.
- **Alternatives Considered:** Weights & Biases (cloud-reliant, requires proprietary API key); WandB Local (heavy Docker deployment requirements).

---

### ADR-007: Strict Code-Level Isolation between Track A and Track B Packages
- **Status:** APPROVED
- **Context:** Scientific Decision SDR-001 established that Track A (CGM) and Track B (EHR) represent fundamentally different physiological timescales. Code coupling between these domains invites architectural drift and inadvertent data leaking.
- **Decision:** Separate domain pipelines into isolated peer packages: `mind_dm.track_a_cgm` and `mind_dm.track_b_t2d`. Direct cross-importing between these packages is strictly forbidden and audited in unit tests.
- **Rationale:** Forces clear domain boundaries. Any shared functionality must be abstracted into generic utilities in `feature_engineering` or `data_engineering`.

---

### ADR-008: Metacognitive Task E Selective Prediction & Abstention Engine
- **Status:** APPROVED
- **Context:** Clinical AI models that output high-confidence predictions on corrupted, noisy, or extreme out-of-distribution inputs risk causing serious patient harm.
- **Decision:** Embed a dedicated metacognitive gating layer (`risk_engine.metacognitive_gate`) implementing Task E. If input quality is Tier 3 (unreliable sensor, excessive gap $>30\text{ min}$) or model epistemic uncertainty exceeds calibrated bounds, the system explicitly abstains from numerical forecasting and triggers a "Data Quality Alert".
- **Rationale:** In clinical medicine, a safe non-prediction accompanied by a request for a fingerstick measurement is vastly preferable to a misleading prediction.

---

### ADR-009: Decoupled FastAPI Asynchronous Service for CDSS Integration
- **Status:** APPROVED
- **Context:** The risk intelligence and forecasting pipelines must eventually interface with clinician review dashboards, mobile telemetry feeds, and electronic health record integration layers.
- **Decision:** Expose model inference, uncertainty evaluation, and alert dispatch through an asynchronous FastAPI service (`src/mind_dm/api`).
- **Rationale:** Provides high-concurrency request handling, native OpenAPI documentation, automatic Pydantic request/response validation, and seamless decoupling from any future frontend framework.
