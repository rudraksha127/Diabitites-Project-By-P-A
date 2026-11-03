# MIND-DM: Dataset Profiling & Statistical Summary (Prompt 07)

**Document ID:** `MIND-DM-DOC-P07-001`  
**Stage:** Prompt 07 of 54 — Exploratory Data Analysis, Statistical Profiling & Dataset Quality Assessment  
**Project:** Medication-Aware Longitudinal Diabetes Management System (MIND-DM)  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Traceability:** Derives from [P06_CANONICAL_VARIABLE_MAPPING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P06_CANONICAL_VARIABLE_MAPPING.md) and [P05_INTEGRITY_VERIFICATION_REPORT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P05_INTEGRITY_VERIFICATION_REPORT.md).

---

## 1. Executive Summary

This document establishes the comprehensive exploratory data analysis, biostatistical profiling, and multidimensional quality assessment for the acquired datasets supporting the **MIND-DM** research programme.

In accordance with the strict operational boundaries of Prompt 07, all analyses executed herein are **strictly read-only**. No preprocessing, missingness imputation, outlier deletion, time-grid normalization, or feature engineering has been applied to the underlying immutable raw data repositories in `data/raw/`.

### Core Profiling Metrics at a Glance

| Track | Dataset Name | Cohort / Target | Patients | Total Records | Timespan / Duration | Primary Target Variable | Profiling Status |
|---|---|---|---|---|---|---|---|
| **Track A** | **ShanghaiT1DM** | Type 1 Diabetes Mellitus | 12 (16 series) | 15,695 CGM points | 163.49 patient-days | Interstitial Glucose (mg/dL) | **PROFILED** |
| **Track A** | **ShanghaiT2DM** | Type 2 Diabetes Mellitus | 105 (109 series) | 112,287 CGM points | 1,169.66 patient-days | Interstitial Glucose (mg/dL) | **PROFILED** |
| **Track B** | **UCI Diabetes 130** | Inpatient Encounters | 71,518 unique | 101,766 hospitalizations | 10 years (1999–2008) | 30-Day Readmission (<30, >30, NO) | **PROFILED** |
| **Track A** | HUPA-UCM | Multi-sensor T1D Outpatient | — | — | — | Telemetry & Insulin Bolus | *NOT PROFILED (Selective Pull)* |
| **Track A** | Glucose-ML | Benchmark Repository | — | — | — | Multi-cohort Telemetry | *NOT PROFILED (Aggregate Reference)* |
| **Track A** | DiaTrend | Longitudinal CGM Telemetry | — | — | — | High-frequency CGM | *NOT PROFILED (PhysioNet DUA Pending)* |
| **Track B** | MIMIC-IV-ED / Clinical | Inpatient ICU/ED Cohort | — | — | — | EHR Telemetry & Orders | *NOT PROFILED (PhysioNet DUA Pending)* |
| **Track B** | SIDIAP | Primary Care EHR (Catalonia) | — | — | — | Longitudinal Primary Care | *NOT PROFILED (CEIC Protocol Pending)* |
| **Track B** | DIAMOND | Clinical Trial Cohort | — | — | — | CGM vs SMBG RCT | *NOT PROFILED (Vivli SAP Pending)* |

---

## 2. Dataset Master Catalog & Profiling Audit

To prevent silent hallucination or ungrounded claims, each dataset evaluated during the initial project discovery (P04) and acquisition (P05) is categorized into either a **Profiled Cohort** or an **Unprofiled Cohort** with explicit administrative justification:

### 2.1 Profiled Cohorts (Acquired and Verified)

1. **ShanghaiT1DM (`SHANGHAI_T1DM`)**:
   - Primary DOI: [10.1038/s41597-023-01940-7](https://doi.org/10.1038/s41597-023-01940-7)
   - Acquired location: `data/raw/track_a/shanghai/extracted/*/Shanghai_T1DM/`
   - Content: 16 individual participant spreadsheets covering 12 unique T1D patients, containing 15,695 15-minute continuous glucose readings alongside time-stamped meal events, subcutaneous insulin, and CSII insulin pump logs.
2. **ShanghaiT2DM (`SHANGHAI_T2DM`)**:
   - Primary DOI: [10.1038/s41597-023-01940-7](https://doi.org/10.1038/s41597-023-01940-7)
   - Acquired location: `data/raw/track_a/shanghai/extracted/*/Shanghai_T2DM/`
   - Content: 109 individual participant spreadsheets covering 105 unique T2D patients, containing 112,287 15-minute continuous glucose readings alongside clinical baseline summaries.
3. **UCI 130-US Hospitals Diabetes Inpatient (`UCI_130_US_HOSPITALS`)**:
   - Primary DOI: [10.1155/2014/781670](https://doi.org/10.1155/2014/781670)
   - Acquired location: `data/raw/track_b/uci_diabetes_130/extracted/diabetic_data.csv`
   - Content: 101,766 hospital admissions across 71,518 distinct diabetic patients, containing 50 demographic, diagnostic (ICD-9), procedural, laboratory, medication dynamics, and 30-day readmission attributes.

### 2.2 Unprofiled Cohorts (Explicit Non-Profiled Justification)

- **HUPA-UCM**: Publicly accessible via Zenodo; designated as a secondary validation cohort in P05. Will be pulled on-demand during cross-cohort external validation phases.
- **Glucose-ML**: Open-source meta-repository consisting of aggregated public subsets; constituent datasets are evaluated individually to eliminate data duplication.
- **DiaTrend**: Restricted access on PhysioNet; requires completion of CITI Human Subjects Training and institutional Data Use Agreement (DUA).
- **MIMIC-IV**: Restricted access on PhysioNet; requires formal credentialing and faculty sponsorship.
- **SIDIAP**: Restricted primary care EHR registry requiring institutional CEIC approval in Catalonia.
- **DIAMOND**: Restricted clinical trial repository governed by Vivli; requires Statistical Analysis Plan (SAP) approval by the Independent Review Panel.

---

## 3. High-Level Population Characteristics & Key Findings

### 3.1 Track A: Glycemic Control & Telemetry Dynamics
- **Glycemic Extremes**: Patients with T1D exhibit substantially higher glycemic variability and acute decompensation risk compared to T2D patients. T1D Time-in-Range (TIR 70–180 mg/dL) is **53.62%** vs **78.73%** in T2D.
- **Severe Hypoglycemia**: T1D individuals spent **2.37%** of their monitored time in Level 2 hypoglycemia (<54 mg/dL), compared to only **0.51%** for T2D individuals.
- **Temporal Fidelity**: The acquired CGM series demonstrate **99.99%** adherence to a nominal 15-minute sampling interval, confirming superior temporal regularity with near-zero observational dropout.

### 3.2 Track B: Inpatient Complexity & Longitudinal Readmissions
- **Longitudinal Clustering**: 76.5% of patients had a single recorded admission, 14.6% had 2 admissions, and 8.9% had between 3 and 40 distinct admissions over the 10-year surveillance window.
- **Acute Acuity & Length of Stay**: Mean inpatient stay was 4.40 ± 2.99 days (median 4.0, IQR 2–6, range 1–14).
- **Laboratory Ordering Sparsity**: Point-of-care serum glucose was ordered in only 5.25% of encounters, and HbA1c testing was ordered in only 16.72% of encounters. This missingness is **informative (MNAR)** and reflects clinical severity triage.
- **Readmission Outcome**: 11,357 encounters (11.16%) resulted in acute readmission within 30 days; 35,545 (34.93%) readmitted after 30 days; and 54,864 (53.91%) had no readmission.

---

## 4. Master Profiling Artifact Inventory

All profiling runs generated standardized machine-readable JSON files and publication-grade visual artifacts:

| Artifact Path | Format | Description |
|---|---|---|
| [`artifacts/profiling/profile_summary.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/profile_summary.json) | JSON | Master aggregated summary across all sub-analyses |
| [`artifacts/profiling/track_a/cgm_statistical_profile.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/track_a/cgm_statistical_profile.json) | JSON | Granular patient-level and cohort-level CGM metrics |
| [`artifacts/profiling/track_b/clinical_statistical_profile.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/track_b/clinical_statistical_profile.json) | JSON | UCI 130 inpatient and Shanghai baseline distributions |
| [`artifacts/profiling/missingness_summary.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/missingness_summary.json) | JSON | Missingness rates, topologies, and MCAR/MAR/MNAR audit |
| [`artifacts/profiling/temporal_summary.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/temporal_summary.json) | JSON | Sampling interval stability, circadian curve, day/night ratios |
| [`artifacts/profiling/data_quality_summary.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/data_quality_summary.json) | JSON | 8-dimensional clinical data quality evaluation scores |
| [`artifacts/profiling/distributions/glucose_distribution_histogram.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/distributions/glucose_distribution_histogram.png) | PNG | Comparative empirical density of T1D vs T2D glucose |
| [`artifacts/profiling/track_a/patient_glucose_boxplots.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/track_a/patient_glucose_boxplots.png) | PNG | Patient-level inter-individual glycemic dispersion boxplots |
| [`artifacts/profiling/comparisons/time_in_range_comparison.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/comparisons/time_in_range_comparison.png) | PNG | Stacked consensus bar chart of TIR, TBR, and TAR |
| [`artifacts/profiling/temporal/sampling_interval_distribution.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/temporal/sampling_interval_distribution.png) | PNG | Inter-measurement gap frequency relative to 15-min nominal grid |
| [`artifacts/profiling/temporal/diurnal_glucose_profile.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/temporal/diurnal_glucose_profile.png) | PNG | 24-hour circadian median and IQR envelope |
| [`artifacts/profiling/temporal/day_night_coverage.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/temporal/day_night_coverage.png) | PNG | Daytime vs nocturnal observation coverage balance |
| [`artifacts/profiling/track_b/readmission_outcome_distribution.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/track_b/readmission_outcome_distribution.png) | PNG | Encounter readmission class frequency |
| [`artifacts/profiling/track_b/medication_change_dynamics.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/track_b/medication_change_dynamics.png) | PNG | Antidiabetic drug regimen alterations during hospital admission |
| [`artifacts/profiling/track_b/length_of_stay_summary.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/track_b/length_of_stay_summary.png) | PNG | Inpatient length of stay distribution (days) |
| [`artifacts/profiling/missingness/clinical_missingness_rates.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/missingness/clinical_missingness_rates.png) | PNG | Bar plot of unrecorded and unmeasured rates across variables |

---

## 5. Downstream Documentation Index

For deep-dive investigations of specific facets, consult the corresponding specialized reports:

1. [P07_TRACK_A_CGM_PROFILE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_TRACK_A_CGM_PROFILE.md): In-depth CGM biostatistics, TIR/TBR/TAR, CV%, and GMI.
2. [P07_TRACK_B_T2D_PROFILE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_TRACK_B_T2D_PROFILE.md): Clinical encounter modeling, length of stay, medication dynamics, and 30-day readmissions.
3. [P07_MISSINGNESS_ANALYSIS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_MISSINGNESS_ANALYSIS.md): Typology of missing data, test-ordering sparsity, and MCAR/MAR/MNAR proof.
4. [P07_TEMPORAL_COVERAGE_REPORT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_TEMPORAL_COVERAGE_REPORT.md): Time-grid regularity, diurnal rhythms, and day/night coverage.
5. [P07_NOISE_AND_OUTLIER_REPORT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_NOISE_AND_OUTLIER_REPORT.md): Rate-of-change boundaries, sensor compression artefacts, and extreme clinical surges.
6. [P07_POPULATION_HETEROGENEITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_POPULATION_HETEROGENEITY.md): Demographics, clinical baselines, and transportability limitations.
7. [P07_DATA_QUALITY_ASSESSMENT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_DATA_QUALITY_ASSESSMENT.md): 8-dimensional quality scorecard and fitness-for-use ratings.
8. [P07_RESEARCH_READINESS_REPORT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_RESEARCH_READINESS_REPORT.md): Downstream readiness audit and mandatory preprocessing guidelines for Prompt 08.
