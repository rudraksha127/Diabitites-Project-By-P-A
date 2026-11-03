# MIND-DM — Prompt 16: Experiment Configuration & Execution Tracking

## 1. Experiment Metadata & Provenance

- **Stage**: Prompt 16 of 54 (Statistical Baseline Models & Initial Benchmark)
- **Execution Date**: 2026-11-04
- **Random Seed**: 42 (Frozen across all splitters, initializations, and bootstrap samplers)
- **Python Version**: 3.12.10 (x86_64)
- **Primary Libraries**: NumPy, Pandas, Scikit-Learn, SciPy, Matplotlib, Seaborn, Joblib
- **Tracking Configuration**: `configs/experiments/p16_baseline_experiments.yaml`
- **Output Artifacts**: `artifacts/baselines/baseline_benchmark_results.json`

---

## 2. Experimental Partitions & Datasets

| Dataset | Cohort Type | Split | Encounters / Windows | Unique Patients | Disjoint Split Policy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Shanghai T1DM** | Type 1 CGM | Train | 200 windows | 8 | Disjoint Patient Grouped |
| **Shanghai T1DM** | Type 1 CGM | Validation | 50 windows | 2 | Disjoint Patient Grouped |
| **Shanghai T1DM** | Type 1 CGM | Test | 50 windows | 2 | Disjoint Patient Grouped |
| **Shanghai T2DM** | Type 2 CGM | Train | 700 windows | 74 | Disjoint Patient Grouped |
| **Shanghai T2DM** | Type 2 CGM | Validation | 150 windows | 19 | Disjoint Patient Grouped |
| **Shanghai T2DM** | Type 2 CGM | Test | 150 windows | 19 | Disjoint Patient Grouped |
| **UCI 130** | Inpatient T2D | Train | 1,402 encounters | 1,220 | Disjoint Patient Grouped |
| **UCI 130** | Inpatient T2D | Validation | 304 encounters | 288 | Disjoint Patient Grouped |
| **UCI 130** | Inpatient T2D | Test | 294 encounters | 276 | Disjoint Patient Grouped |

---

## 3. Evaluation & Bootstrapping Protocol

- **Clustered Bootstrap Resampling**: To account for patient-level autocorrelation and multiple observations per individual, 200 clustered bootstrap iterations were executed for each experiment. Patients are sampled with replacement, and all corresponding encounters/windows are evaluated.
- **Empirical Confidence Intervals**: 95% Confidence Intervals are derived from the 2.5th and 97.5th percentiles of the bootstrap distribution.
