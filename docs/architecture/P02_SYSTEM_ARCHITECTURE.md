# MIND-DM: System Architecture Specification
## Document ID: `P02_SYSTEM_ARCHITECTURE.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 02 of 54 — System Architecture & Repository Design  
**Document Version:** 1.0.0  
**Status:** Approved Architectural Specification  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md) | [P01_DECISION_LOG.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DECISION_LOG.md)  
**Companion Documents:** [P02_REPOSITORY_STRUCTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_REPOSITORY_STRUCTURE.md) | [P02_TECH_STACK_DECISIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_TECH_STACK_DECISIONS.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md) | [P02_ARCHITECTURE_DECISION_RECORDS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_ARCHITECTURE_DECISION_RECORDS.md) | [P02_SECURITY_PRIVACY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md) | [P02_DEPENDENCY_MAP.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DEPENDENCY_MAP.md)

---

## 1. Architectural Vision & Core Principles

MIND-DM is architected as an enterprise-grade, research-reproducible, and clinically safe machine learning system. The design reflects three foundational realities established in Prompt 01:
1. **Multi-Scale Temporal Separation:** Acute physiological glucose kinetics (5-minute CGM) and chronic longitudinal metabolic disease progression (months to years of EHR) cannot share a monolithic feature space. They are segregated into dedicated, loosely coupled research tracks (**Track A** and **Track B**).
2. **Clinical Decision Support Boundary:** The system is explicitly bounded as an assistive Clinical Decision Support System (CDSS) for endocrinologists, primary care clinicians, and patients. It produces calibrated probabilities, predictive intervals, and explainable risk indicators. It is strictly non-autonomous: it does not diagnose, prescribe, or actuate insulin pumps.
3. **Reproducibility and Auditability:** Every stage—from raw dataset ingestion and canonical transformation to feature extraction, model inference, and alert generation—is deterministic, version-controlled, and validated against formal data contracts.

---

## 2. Nine-Layer System Architecture

The complete system architecture is organized into nine cohesive, logically decoupled layers:

```mermaid
flowchart TD
    subgraph L1["Layer 1: Data Platform Layer"]
        D1["Source Adapters (CGM, EHR)"]
        D2["Pseudonymization & Salted ID"]
        D3["Raw File Ingestion & Manifests"]
        D4["Lineage & Provenance Tracker"]
    end

    subgraph L2["Layer 2: Data Engineering Layer"]
        E1["Format Parsers (Abbott, Dexcom, Relational)"]
        E2["Unit Harmonization (mg/dL, mmol/mol)"]
        E3["Canonical Event Models"]
        E4["Missingness & Quality Masks"]
    end

    subgraph L3["Layer 3: Feature Engineering Layer"]
        F1["Track A Features (Variability, TIR, Slopes)"]
        F2["Track B Features (Regimen Shifts, Lab Deltas)"]
        F3["Continuous Time Embeddings (Delta t, Masks)"]
    end

    subgraph L4["Layer 4: Machine Learning Layer"]
        M1["Track A: ARIMA, GBDT, GRU-D, PatchTST"]
        M2["Track B: ElasticNet, GBDT, Cox-Surv, DeepSurv"]
        M3["Proposed MIND-DM Architecture"]
    end

    subgraph L5["Layer 5: Model Evaluation Layer"]
        V1["Patient-Level Stratified Splits"]
        V2["CEGA / PEGA Error Grids"]
        V3["AUPRC / AUROC / Calibration (ECE)"]
        V4["Stress Tests (MCAR/MAR/Noise)"]
    end

    subgraph L6["Layer 6: Explainable AI Layer"]
        X1["Temporal Integrated Gradients"]
        X2["Dynamic TreeSHAP & Feature Saliency"]
        X3["Explanation Stability Assessor"]
    end

    subgraph L7["Layer 7: Risk Intelligence Layer"]
        R1["Prediction-to-Warning Engine"]
        R2["Lead-Time & Alert Density Optimizer"]
        R3["Tiered Escalation (Green/Amber/Red)"]
        R4["Metacognitive Data Sufficiency Gate"]
    end

    subgraph L8["Layer 8: Application & Interface Layer"]
        A1["Clinician Review Dashboard API"]
        A2["Patient Guidance & Telemetry View"]
        A3["Longitudinal Timeline Explorer"]
    end

    subgraph L9["Layer 9: MLOps & Governance Layer"]
        O1["MLflow Model Registry"]
        O2["Artifact & Weight Versioning"]
        O3["Data Drift & Calibration Monitoring"]
        O4["Retraining & Auditability Gates"]
    end

    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L4 --> L6
    L4 --> L7
    L5 --> L9
    L6 --> L8
    L7 --> L8
    L9 -.-> L4
```

---

## 3. Detailed Component Responsibilities

### 3.1 Layer 1: Data Platform Layer (`src/mind_dm/data_platform`)
- **Dataset Source Adapters:** Modular connectors reading heterogeneous input formats (CSV, TSV, Parquet, JSON, clinical dumps).
- **Metadata & Manifest Registry:** Cryptographic tracking (SHA-256 hashes, file sizes, row counts, creation timestamps) for all ingested datasets.
- **Patient-Level Pseudonymization:** Irreversible HMAC-SHA256 salted pseudonymization service converting institutional medical record numbers into research identifiers (`PID-<hash>`).
- **Data Lineage:** Tracks full ancestry from raw file to intermediate parquet files, capturing pipeline configuration versions and software environments.

### 3.2 Layer 2: Data Engineering Layer (`src/mind_dm/data_engineering`)
- **Dataset-Specific Parsers:** Specialized converters for individual candidate cohorts (ShanghaiT1DM/T2DM, DiaTrend, Glucose-ML, UCI 130-US Hospitals, MIMIC-IV).
- **Unit Harmonization Service:** Guaranteed normalization of all glucose measurements to $\text{mg/dL}$ ($1\text{ mmol/L} = 18.0182\text{ mg/dL}$) and $\text{HbA}_{1c}$ to DCCT $\%$ and IFCC $\text{mmol/mol}$.
- **Canonical Event Schema:** Transformation of raw rows into strongly typed Pydantic models: `CanonicalCGMRecord`, `CanonicalLabRecord`, `CanonicalMedicationEvent`.
- **Missingness & Artefact Annotation:** Generation of binary masks $M(t)$ and elapsed intervals $\Delta t$. Implementation of rate-of-change filters ($|dG/dt| > 4\text{ mg/dL/min}$) and Pressure-Induced Sensor Attenuation (PISA) detection.

### 3.3 Layer 3: Feature Engineering Layer (`src/mind_dm/feature_engineering`)
- **Track A Pipeline (`src/mind_dm/track_a_cgm`):**
  - Continuous glucose statistics: Mean, standard deviation, coefficient of variation (CV $\ge 36\%$ indicating unstable glycemic control).
  - Time in Range (TIR: 70–180 mg/dL), Time Below Range (TBR: $<70$ mg/dL, $<54$ mg/dL), Time Above Range (TAR: $>180$ mg/dL, $>250$ mg/dL).
  - Glycemic variability metrics: Mean Amplitude of Glycemic Excursions (MAGE), Continuous Overall Net Glycemic Action (CONGA).
  - Local gradients: First numerical derivative ($\Delta G$), second derivative ($\Delta^2 G$).
  - Quality features: Missing burst frequency, recent sensor noise variance.
- **Track B Pipeline (`src/mind_dm/track_b_t2d`):**
  - Serial $\text{HbA}_{1c}$ velocity ($d\text{HbA}_{1c}/dt$) and acceleration across 6-, 12-, and 24-month lookback windows.
  - Medication regimen transition encoding: Monotherapy $\to$ Dual Oral $\to$ Triple Oral $\to$ Injectable Intensification.
  - Drug possession indicators: Proportion of Days Covered (PDC) and gap duration.
  - Laboratory chemistry trajectories: Serial eGFR slope, UACR progression, lipid profile ratios.
  - Encounter intensity: Encounter frequency per quarter as an informative clinical proxy.

### 3.4 Layer 4: Machine Learning Layer (`src/mind_dm/models`)
- **Track A Architectures:**
  1. *Statistical Baselines:* Autoregressive Integrated Moving Average (ARIMA), Exponential Smoothing.
  2. *Tree-Based Ensembles:* LightGBM and XGBoost trained on windowed lag features and rolling summary statistics.
  3. *Deep Recurrent Networks:* GRU, LSTM, and missingness-aware GRU-D (decaying hidden state towards empirical mean).
  4. *Continuous-Time Models:* Neural Ordinary Differential Equations (Neural ODEs via `torchdiffeq`) for irregular sampling.
  5. *Time-Series Transformers:* PatchTST (subseries patching with channel-independence) and iTransformer (inverted dimension attention).
- **Track B Architectures:**
  1. *Linear Baselines:* Regularized Logistic Regression and ElasticNet.
  2. *Gradient Boosted Trees:* CatBoost and LightGBM handling heterogeneous tabular clinical covariates.
  3. *Survival / Trajectory Models:* Cox Proportional Hazards and DeepSurv for time-to-deterioration and complication endpoints.
- **Proposed MIND-DM Architecture:**
  - Specialized missingness-aware, calibrated models with conformal predictive bounds.

### 3.5 Layer 5: Model Evaluation Layer (`src/mind_dm/evaluation`)
- **Zero-Leakage Grouped Chronological Splitting:** Enforces that no patient appears across multiple folds and all test windows occur chronologically after training windows.
- **Clinical Error Grid Analysis:** Formal implementations of Clarke Error Grid Analysis (CEGA) and Parkes (Consensus) Error Grid Analysis (PEGA) for all continuous glucose predictions.
- **Probabilistic Calibration:** Reliability diagrams, Expected Calibration Error (ECE), Brier Score, and post-hoc temperature scaling.
- **Stress-Testing Engine:** Automated injection of synthetic MCAR dropouts ($10\%\text{--}50\%$), contiguous block dropouts ($15\text{--}120\text{ min}$), and Gaussian sensor noise to assess robustness.

### 3.6 Layer 6: Explainable AI Layer (`src/mind_dm/explainability`)
- **Temporal Attribution:** Temporal Integrated Gradients mapping neural predictions back to specific historical time-steps (e.g., recognizing a missed bolus 90 minutes ago).
- **Tabular Attribution:** Dynamic TreeSHAP and KernelSHAP for Track B deterioration drivers (e.g., eGFR drop, sulfonylurea omission).
- **Explanation Stability:** Measurement of attribution variance under infinitesimal input perturbations to prevent unstable or misleading explanations.

### 3.7 Layer 7: Risk Intelligence Layer (`src/mind_dm/risk_engine`)
- **Prediction-to-Warning Engine:** Translates raw continuous predictions and event probabilities into actionable clinical warnings.
- **Early Warning Optimization:** Maximizes Warning Lead Time ($\ge 20\text{ min}$) while controlling Alert Density ($\le 2.0\text{ alerts/day}$) to eliminate alert fatigue.
- **Metacognitive Data Sufficiency Gate (Task E):** Analyzes epistemic uncertainty and input data quality; issues an "Abstain / Insufficient Data" alert when inputs are corrupted.
- **Tiered Escalation:** Green (Normal / Stable) $\to$ Amber (Routine Follow-up / Caution) $\to$ Red (Urgent Clinical Action Required).

### 3.8 Layer 8: Application Layer (`src/mind_dm/api`)
- **FastAPI Core Service:** High-performance, asynchronous REST and WebSocket API serving model predictions, warnings, and explanation payloads.
- **Clinician Review Workflow:** Human-in-the-loop review queue allowing attending clinicians to inspect feature attributions, confirm alerts, and document clinical notes.
- **Patient Monitoring Interface:** Accessible telemetry endpoint providing calibrated trend indicators and uncertainty intervals.

### 3.9 Layer 9: MLOps & Governance Layer (`src/mind_dm/mlops`)
- **Model & Artifact Registry:** Integration with MLflow for tracking experiment parameters, metrics, model weights, and calibration matrices.
- **Data & Model Drift Monitoring:** Continuous tracking of population distribution shifts (Wasserstein distance on glucose distributions, Population Stability Index [PSI] on clinical covariates).
- **Controlled Retraining Governance:** Strict gating requiring new models to beat baseline performance across all CEGA and calibration metrics before registration.

---

## 4. Track A Data and Model Flow

The following sequence illustrates the real-time processing flow for Track A (CGM Time-Series Intelligence):

```mermaid
sequenceDiagram
    autonumber
    participant Sensor as CGM Sensor / Stream
    participant DP as Data Platform & Parser
    participant DE as Data Engineering (PISA Filter)
    participant FE as Feature Engineering (Variability)
    participant ML as Track A Model (PatchTST / GRU-D)
    participant QA as Metacognitive Gate (Task E)
    participant Risk as Risk Intelligence Engine
    participant UI as Clinician / Patient Interface

    Sensor->>DP: Transmit raw 5-minute reading
    DP->>DE: Ingest & validate against CanonicalCGMRecord
    DE->>DE: Harmonize to mg/dL; check |dG/dt| <= 4.0 mg/dL/min
    alt Compression Artefact Detected (PISA)
        DE->>Risk: Flag nocturnal compression artefact; suppress hypo alarm
    else Valid Physiological Reading
        DE->>FE: Compute rolling CV, TIR, delta G, delta^2 G
        FE->>ML: Pass historical 2h window (24 steps) + time embeddings
        ML->>QA: Output predicted G(t+30m), G(t+60m) + Conformal Interval
        QA->>QA: Evaluate epistemic uncertainty & missingness entropy
        alt Uncertainty Exceeds Safety Threshold
            QA->>Risk: Trigger Abstention: "Uncertain - Check Fingerstick"
            Risk->>UI: Display Cautionary Data-Quality Warning
        else Reliable Prediction
            QA->>Risk: Pass calibrated forecast and P(Hypo)
            Risk->>Risk: Evaluate alert thresholds & duplicate-alert damper
            alt Predicted Hypoglycemia (<70 mg/dL in 30 min)
                Risk->>UI: Dispatch Urgent Warning (Lead Time: 25 min) + XAI Saliency
            else Normal Glycemic Trajectory
                Risk->>UI: Update Trend Dashboard (Euglycemic)
            end
        end
    end
```

---

## 5. Track B Data and Model Flow

The following sequence illustrates the longitudinal processing flow for Track B (Longitudinal T2D Intelligence):

```mermaid
sequenceDiagram
    autonumber
    participant EHR as Ambulatory EHR / Registry
    participant DP as Ingestion & Salted Pseudonymizer
    participant DE as Data Engineering (Harmonizer)
    participant FE as Longitudinal Feature Builder
    participant ML as Track B Model (CatBoost / DeepSurv)
    participant XAI as Explainability Engine (SHAP)
    participant Risk as Risk Escalator
    participant Doc as Clinician Review Queue

    EHR->>DP: Ingest patient encounter labs & medication history
    DP->>DP: Pseudonymize patient ID (PID-<hash>); log provenance
    DP->>DE: Parse serial HbA1c, eGFR, lipid panels, RxNorm codes
    DE->>DE: Harmonize units; construct Medication Regimen Timeline
    DE->>FE: Compute HbA1c velocity, adherence proxy (PDC), comorbidity index
    FE->>ML: Form longitudinal feature vector (12-24 mo lookback)
    ML->>ML: Predict 6-month & 12-month Deterioration Risk: P(Delta HbA1c >= 0.5%)
    ML->>XAI: Compute Dynamic TreeSHAP attribution for top risk drivers
    XAI->>Risk: Pass calibrated risk score + top 3 contributing factors
    Risk->>Risk: Evaluate clinical escalation tiers
    alt Risk Score >= High Escalation Threshold (Red Tier)
        Risk->>Doc: Push to Urgent Review Inbox (Action: Treatment Intensification)
        Doc->>Doc: Clinician inspects SHAP timeline; decides therapy escalation
    else Moderate Risk (Amber Tier)
        Risk->>Doc: Schedule alert for next routine 3-month follow-up encounter
    else Stable Control (Green Tier)
        Risk->>Doc: Mark trajectory stable; maintain current regimen
    end
```

---

## 6. End-to-End Experiment & Warning Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Ingestion: Raw Dataset Loaded
    Ingestion --> Harmonization: Unit Normalization & Pseudonymization
    Harmonization --> FeatureExtraction: Temporal & Clinical Covariates
    FeatureExtraction --> ModelTraining: Stratified Grouped Split
    ModelTraining --> ConformalCalibration: Temperature Scaling & Intervals
    ConformalCalibration --> StressTesting: Injected Noise & MCAR Masking
    StressTesting --> PerformanceReview: Audit against CEGA / AUPRC / ECE
    
    state PerformanceReview {
        [*] --> Audit
        Audit --> GatePassed: Meets All Acceptance Thresholds
        Audit --> GateFailed: CEGA Zone D+E > 0.5% or ECE > 0.05
    }
    
    GateFailed --> ModelTraining: Hyperparameter Tuning / Architectural Revision
    GatePassed --> ModelRegistry: Register in MLflow with Lineage Manifest
    ModelRegistry --> RealTimeInference: Deployed to Risk Intelligence Engine
    RealTimeInference --> AlertOptimization: Warning Lead-Time vs Fatigue Filter
    AlertOptimization --> ClinicianDashboard: Dispatched with Human-in-the-Loop Review
    ClinicianDashboard --> [*]
```
