# MIND-DM: Experiment Tracking & Run Governance
## Document ID: `P03_EXPERIMENT_TRACKING.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 03 of 54 — Reproducibility, Experiment Tracking & Development Standards  
**Document Version:** 1.0.0  
**Status:** Approved Scientific Specification  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_ACCEPTANCE_CRITERIA.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_ACCEPTANCE_CRITERIA.md) | [P02_TECH_STACK_DECISIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_TECH_STACK_DECISIONS.md)  
**Companion Documents:** [P03_EXPERIMENT_CONFIGURATION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_EXPERIMENT_CONFIGURATION.md) | [P03_REPRODUCIBILITY_PROTOCOL.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_REPRODUCIBILITY_PROTOCOL.md) | [P03_DATASET_PROVENANCE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_DATASET_PROVENANCE.md) | [P03_MODEL_VERSIONING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_MODEL_VERSIONING.md) | [P03_DATA_SPLITTING_POLICY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_DATA_SPLITTING_POLICY.md)

---

## 1. Experiment Tracking Architecture

To guarantee scientific auditability while maintaining an absolute air-gap for clinical data privacy, experiment tracking in MIND-DM operates via a **local-first MLflow backend with a zero-dependency local JSON fallback**, implemented in [`src/mind_dm/mlops/tracking.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/mlops/tracking.py).

### Core Principles
1. **Local-Only Storage:** All experiment runs, metrics, parameters, and artifact pointers are saved locally to `artifacts/mlruns/`. No unauthenticated external network requests or third-party cloud trackers (e.g., Weights & Biases cloud) are permitted.
2. **Deterministic Naming:** All run identifiers follow a strict format:  
   `{RUN_TYPE}_{EXPERIMENT_ID}_{SHORT_UUID}` (e.g., `BASELINE_EXP-A01-ARIMA_a1b2c3d4e5`).
3. **Partitioned Tracking by Research Track:** Runs for Track A (CGM) and Track B (EHR) reside in distinct MLflow experiment namespaces (`MIND_DM_TRACK_A` and `MIND_DM_TRACK_B`) to prevent metric contamination.

---

## 2. Experimental Run Categorization & Isolation

To prevent test-set data contamination and enforce sound scientific methodology, every run is categorized into one of five mutually exclusive `RunType` tiers:

```
+----------------------------------------------------------------------------------------------------+
|                                    RUN TYPE TAXONOMY & ACCESS RULES                                |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|  1. DEV (Development Sanity Check):                                                                |
|     * Purpose: Code verification, pipeline smoke tests, synthetic data execution.                  |
|     * Partition Access: Small synthetic mock dataset or training subset only.                      |
|     * Test Set Access: STRICTLY FORBIDDEN.                                                         |
|                                                                                                    |
|  2. BASELINE (Standard Benchmark Run):                                                             |
|     * Purpose: Training statistical (ARIMA) and traditional ML (ElasticNet, LightGBM) baselines.    |
|     * Partition Access: Training and Validation partitions.                                        |
|     * Test Set Access: STRICTLY FORBIDDEN during hyperparameter selection.                         |
|                                                                                                    |
|  3. HYPERPARAM (Search Space Exploration):                                                         |
|     * Purpose: Learning rate, layer depth, patch length, and regularizer optimization.             |
|     * Partition Access: Training partition for fitting; Validation partition for early stopping.  |
|     * Test Set Access: STRICTLY FORBIDDEN.                                                         |
|                                                                                                    |
|  4. ROBUSTNESS (Stress-Testing Evaluation):                                                        |
|     * Purpose: Assessing performance degradation under synthetic MCAR/MAR noise and dropouts.      |
|     * Partition Access: Corrupted validation partitions.                                           |
|     * Test Set Access: Gated to final certified models only.                                       |
|                                                                                                    |
|  5. FINAL_EVAL (Gated Test-Set Evaluation):                                                        |
|     * Purpose: One-shot, locked evaluation of certified candidate models.                          |
|     * Partition Access: Held-out Test partition (Patient-level isolated).                          |
|     * Feedback Invariant: Results CANNOT be used to retune hyperparameters or select architectures.|
|                                                                                                    |
+----------------------------------------------------------------------------------------------------+
```

---

## 3. Mandatory Logged Metadata Ledger

Every experiment run must automatically record the following data dictionary:

| Metadata Category | Logged Fields & Parameters | Verification Invariant |
| :--- | :--- | :--- |
| **System & Provenance** | `git_commit_hash`, `git_dirty`, `python_version`, `platform`, `timestamp_utc` | Guarantees code state can be re-checked out. |
| **Configuration** | `config` (full serialized JSON dictionary from YAML) | Ensures complete hyperparameters are retained. |
| **Data Provenance** | `dataset_name`, `dataset_version`, `manifest_sha256`, `split_strategy` | Connects run directly to immutable data manifest. |
| **Regression Metrics** | `mae`, `rmse`, `mard`, `cega_zone_a`, `cega_zone_b`, `cega_zone_d_e` | Required for Track A continuous forecasting. |
| **Classification Metrics**| `auroc`, `auprc`, `sensitivity_at_95_spec`, `f1_score`, `brier_score` | Required for acute hypo/hyper and deterioration tasks. |
| **Calibration Metrics** | `expected_calibration_error`, `conformal_coverage_nominal_90` | Verifies uncertainty calibration ($\text{ECE} \le 0.05$). |
| **Alert Metrics** | `median_warning_lead_time_min`, `alerts_per_patient_day` | Verifies early-warning lead time and alert burden. |

---

## 4. Anti-Leakage Protocol: The Final Evaluation Gate

```mermaid
sequenceDiagram
    autonumber
    participant Dev as ML Researcher
    participant Train as Training Partition
    participant Val as Validation Partition
    participant Gate as Model Certification Gate
    participant Test as Locked Test Partition
    participant Tracker as Local MLflow Tracker

    Dev->>Train: Train model on training fold
    Dev->>Val: Tune hyperparameters & early stopping on validation fold
    Val->>Tracker: Log HYPERPARAM run metrics (Validation ECE, MAE)
    Dev->>Gate: Submit candidate model for final benchmark
    Gate->>Gate: Verify: Meets CEGA Zone A >= 80% & ECE <= 0.05 on Validation
    alt Candidate Fails Validation Gate
        Gate->>Dev: Reject: Do not evaluate on Test Partition
    else Candidate Certified
        Gate->>Test: One-shot evaluation on Locked Test Partition
        Test->>Tracker: Log FINAL_EVAL run metrics
        Tracker->>Tracker: Lock weights; mark run immutable
    end
```
