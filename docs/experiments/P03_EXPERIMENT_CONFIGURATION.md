# MIND-DM: Experiment Configuration Framework
## Document ID: `P03_EXPERIMENT_CONFIGURATION.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 03 of 54 — Reproducibility, Experiment Tracking & Development Standards  
**Document Version:** 1.0.0  
**Status:** Approved Engineering Specification  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md) | [P02_SYSTEM_ARCHITECTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SYSTEM_ARCHITECTURE.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md)  
**Companion Documents:** [P03_REPRODUCIBILITY_PROTOCOL.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_REPRODUCIBILITY_PROTOCOL.md) | [P03_DATASET_PROVENANCE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_DATASET_PROVENANCE.md) | [P03_EXPERIMENT_TRACKING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_EXPERIMENT_TRACKING.md) | [P03_MODEL_VERSIONING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_MODEL_VERSIONING.md) | [P03_DATA_SPLITTING_POLICY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_DATA_SPLITTING_POLICY.md)

---

## 1. Configuration-Driven Research Principles

In scientific machine learning, **code is the engine, configuration is the experiment**. To guarantee that all experiments are reproducible, auditable, and traceable without code divergence:

1. **Zero Core Code Modifications:** Every experimental permutation—including dataset selection, missingness strategies, prediction horizons, model architectures, hyperparameters, random seeds, and evaluation metrics—must be configured strictly via external declarative YAML files.
2. **Immutable Schema Validation:** All experiment configurations are validated at startup through strongly typed Pydantic v2 schemas defined in [`src/mind_dm/mlops/experiment_config.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/mlops/experiment_config.py). Invalid parameter types or out-of-range clinical bounds cause immediate failure before training begins.
3. **Traceable Run Lineage:** The exact validated configuration dictionary is serialized and stored alongside model weights, metrics, and logs in the local experiment tracker.

---

## 2. Configuration Schema Architecture

Every experiment configuration is structured into seven mandatory functional sections:

```
+--------------------------------------------------------------------------------------------------+
|                                  EXPERIMENT CONFIGURATION SECTIONS                               |
+--------------------------------------------------------------------------------------------------+
| A. PROJECT METADATA    | Name, Research Track (A vs B), Experiment ID, Target RQ, Version       |
| B. DATASET METADATA    | Dataset Name, Release, Manifest Path, Cohort Definition, Access Tier   |
| C. PREDICTION TASK     | Task ID (A-E), Task Type, Target Variable, Lookback, Horizon Steps      |
| D. PREPROCESSING       | Missingness Strategy, Sampling Frequency, Irregular Rep, Scalers, Split|
| E. MODEL CONFIGURATION | Algorithm, Architecture Family, Hyperparameters, Optimizer, Epochs     |
| F. EVALUATION          | Primary Metric, CEGA/PEGA Grids, Calibration ECE, Conformal Alpha      |
| G. REPRODUCIBILITY     | Universal Random Seed, Enforce Determinism Flag, Hardware Capture      |
+--------------------------------------------------------------------------------------------------+
```

### 2.1 Section A: Project Metadata
Captures governance context and assigns the run to its scientific objective:
- `project_name`: Fixed to `"MIND-DM"`.
- `research_track`: Strict enum: `"TRACK_A_CGM"` or `"TRACK_B_T2D"`.
- `experiment_id`: Canonical experiment identifier (e.g., `"EXP-A01-PATCHTST-30M"`).
- `description`: Plain-language scientific hypothesis and purpose.
- `research_question`: Associated research question (e.g., `"RQ1"`, `"RQ4"`, `"RQ5"`).
- `config_version`: Configuration specification version (e.g., `"1.0.0"`).

### 2.2 Section B: Dataset Metadata
Ensures full provenance and data contract compliance:
- `dataset_name`: Name of candidate dataset (e.g., `"ShanghaiT1DM"`, `"DiaTrend"`).
- `dataset_version`: Version or snapshot date.
- `manifest_path`: Relative path to the immutable `DatasetManifest` JSON file.
- `cohort_definition`: Textual summary of inclusion/exclusion criteria.
- `population_type`: `"Type 1 Diabetes"`, `"Type 2 Diabetes"`, or `"Mixed"`.
- `access_tier`: Regulatory access classification (`"Open Research"`, `"Controlled"`, `"Credentialed DUA"`).

### 2.3 Section C: Prediction Task Specification
Defines the mathematical boundary and target of the experiment:
- `task_id`: Assigned task (`"TASK_A"`, `"TASK_B"`, `"TASK_C"`, `"TASK_D"`, `"TASK_E"`).
- `task_type`: `"REGRESSION"`, `"CLASSIFICATION"`, or `"SURVIVAL"`.
- `target_variable`: Clinical target (e.g., `"glucose_mg_dl"` for Task A; `"delta_hba1c"` for Task C).
- `lookback_window_steps`: Number of antecedent time-steps (e.g., 24 steps = 2 hours at 5-min intervals).
- `forecast_horizon_steps`: Forward forecast horizon (e.g., 6 steps = 30 minutes; 12 steps = 60 minutes).
- `target_thresholds`: Standardized clinical cutoff dictionary (e.g., Hypo Level 1: 70.0 mg/dL, Hypo Level 2: 54.0 mg/dL).

### 2.4 Section D: Preprocessing & Data Splitting
Governs missingness, noise, and data partitioning:
- `missing_data_strategy`: `"CONTINUOUS_TIME_DECAY"`, `"ZERO_FILL"`, `"LINEAR_INTERP"`, `"FORWARD_FILL"`, or `"INDICATOR_ONLY"`.
- `missingness_mechanism`: `"EMPIRICAL"`, `"SYNTHETIC_MCAR"`, or `"SYNTHETIC_BLOCK_DROPOUT"`.
- `sampling_frequency_minutes`: Fixed interval (e.g., 5 min).
- `irregular_time_representation`: `"TIME_DELTA"`, `"TIME2VEC"`, `"CONTINUOUS_ODE"`.
- `noise_filter_enabled`: Boolean flag activating PISA and spike filters.
- `scaling_method`: `"ROBUST_SCALER"`, `"STANDARD_SCALER"`, or `"MINMAX"`.
- `split_strategy`: `"PATIENT_LEVEL_CHRONOLOGICAL"`, `"PATIENT_GROUPED_K_FOLD"`, or `"EXTERNAL_DATASET_HOLDOUT"`.
- `train_ratio`, `val_ratio`, `test_ratio`: Proportion distribution (e.g., 0.70 / 0.15 / 0.15).

### 2.5 Section E: Model Configuration & Hyperparameters
Specifies the learning algorithm and training loop parameters:
- `algorithm_name`: E.g., `"PatchTST"`, `"LightGBM"`, `"GRU-D"`, `"NeuralODE"`.
- `architecture_family`: `"BASELINE"`, `"TREE_GBDT"`, `"RECURRENT"`, `"CONTINUOUS_TIME"`, `"TRANSFORMER"`, `"ENSEMBLE"`.
- `hyperparameters`: Arbitrary strongly typed key-value pairs (layers, hidden dimension, patch length, dropout, learning rate, weight decay).

### 2.6 Section F: Evaluation, Calibration & Uncertainty
Defines validation gates and post-processing calibration:
- `primary_metric`: Selection metric (e.g., `"mae"`, `"auprc"`).
- `regression_metrics` / `classification_metrics`: Metric portfolios.
- `clarke_error_grid` / `parkes_error_grid`: Booleans activating zone analysis.
- `evaluate_calibration`: Activates Expected Calibration Error (ECE) and reliability diagrams.
- `conformal_prediction`: Enables split conformal predictive intervals.
- `conformal_alpha`: Significance level (e.g., $\alpha = 0.10$ for $90\%$ coverage).
- `bootstrap_iterations`: Number of bootstrap resamples (minimum 1,000) for confidence intervals.

### 2.7 Section G: Reproducibility & Environment
Enforces deterministic initialization:
- `random_seed`: Master integer seed (default: 42).
- `enforce_deterministic`: Enforces deterministic cuDNN and library routines.

---

## 3. Canonical Template Reference

The reference implementation is maintained in [`configs/templates/experiment_template.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/templates/experiment_template.yaml). All new experiments must be initialized by copying this template and customizing parameters.
