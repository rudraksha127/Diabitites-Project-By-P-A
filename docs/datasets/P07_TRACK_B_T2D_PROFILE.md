# MIND-DM: Track B Longitudinal T2D & Clinical Encounter Profile (Prompt 07)

**Document ID:** `MIND-DM-DOC-P07-003`  
**Stage:** Prompt 07 of 54 — Exploratory Data Analysis & Statistical Profiling  
**Target:** Longitudinal T2D & Inpatient Encounters (UCI Diabetes 130-US Hospitals & Shanghai Clinical Baselines)  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Primary Reference:** `artifacts/profiling/track_b/clinical_statistical_profile.json`

---

## 1. Overview of Track B Inpatient Data

Track B focuses on longitudinal Type 2 Diabetes trajectory modeling, clinical risk estimation, and inpatient outcome prediction. The primary acquired dataset is the **UCI 130-US Hospitals Diabetes Database (1999–2008)**, augmented by detailed clinical baseline laboratory panels from the Shanghai cohort summary tables.

All statistics presented here are derived strictly read-only from `data/raw/track_b/uci_diabetes_130/extracted/diabetic_data.csv` and `data/raw/track_a/shanghai/extracted/*/Shanghai_T*DM_Summary.xlsx`.

---

## 2. Inpatient Encounter Architecture (UCI 130)

### 2.1 Encounter and Patient Volume
- **Total Hospital Admissions (Encounters)**: `101,766`
- **Unique Patients**: `71,518`
- **Mean Encounters per Patient**: `1.42 ± 1.15`
- **Median Encounters per Patient**: `1.0` (maximum observed: `40` admissions for a single patient).

### 2.2 Encounter Distribution per Patient

```
1 Admission:   [============================================================] 76.5% (54,745 patients)
2 Admissions:  [===========] 14.6% (10,434 patients)
3+ Admissions: [======] 8.9% (6,339 patients)
```

| Admission Count Category | Patient Count | Percentage of Patient Population | Cumulative Encounter Count |
|---|---|---|---|
| **Single Admission (1)** | 54,745 | 76.54% | 54,745 |
| **Two Admissions (2)** | 10,434 | 14.59% | 20,868 |
| **Three Admissions (3)** | 3,365 | 4.70% | 10,095 |
| **Four Admissions (4)** | 1,412 | 1.97% | 5,648 |
| **Five or More Admissions (5+)**| 1,562 | 2.18% | 10,410 |
| **Total** | **71,518** | **100.0%** | **101,766** |

*Methodological Rule for Model Development*: When modeling acute 30-day readmission risk, models must account for repeated intra-subject encounters (e.g. using patient-level stratified splitting or group-k-fold) to prevent cross-encounter data leakage between training and validation splits.

---

## 3. Inpatient Stay Length & Clinical Utilization Dynamics

| Clinical Variable | Mean ± Std | Median | 25th Percentile | 75th Percentile | IQR | Range (Min–Max) |
|---|---|---|---|---|---|---|
| **Length of Stay (`time_in_hospital`)** | 4.40 ± 2.99 days | 4.0 days | 2.0 days | 6.0 days | 4.0 days | 1 – 14 days |
| **Lab Procedures Count** | 43.10 ± 19.64 | 44.0 | 31.0 | 57.0 | 26.0 | 1 – 132 tests |
| **Diagnostic Procedures Count** | 1.34 ± 1.71 | 1.0 | 0.0 | 2.0 | 2.0 | 0 – 6 procedures |
| **Prescribed Medications Count**| 16.02 ± 8.13 | 15.0 | 10.0 | 20.0 | 10.0 | 1 – 81 drugs |
| **Outpatient Visits in Prior Year** | 0.37 ± 1.27 | 0.0 | 0.0 | 0.0 | 0.0 | 0 – 42 visits |
| **Emergency Visits in Prior Year** | 0.20 ± 0.93 | 0.0 | 0.0 | 0.0 | 0.0 | 0 – 76 visits |
| **Inpatient Stays in Prior Year** | 0.64 ± 1.26 | 0.0 | 0.0 | 1.0 | 1.0 | 0 – 21 visits |

---

## 4. Laboratory Testing Patterns & Informative Sparsity

In the inpatient setting, diagnostic laboratory panels are not administered uniformly; tests are ordered conditionally based on patient clinical decompensation.

### 4.1 Point-of-Care Serum Glucose (`max_glu_serum`)
- **Total Tested Encounters**: `5,346` (**5.25%**)
- **Unmeasured / Not Ordered**: `96,420` (**94.75%**)
- **Test Results Breakdown**:
  - `Norm` (Normal range): 2,597 encounters (48.58% of tested; 2.55% of all)
  - `>200` (Moderate Hyperglycemia): 1,485 encounters (27.78% of tested; 1.46% of all)
  - `>300` (Severe Hyperglycemia): 1,264 encounters (23.64% of tested; 1.24% of all)

### 4.2 Glycated Hemoglobin (`A1Cresult`)
- **Total Tested Encounters**: `17,018` (**16.72%**)
- **Unmeasured / Not Ordered**: `84,748` (**83.28%**)
- **Test Results Breakdown**:
  - `Norm` (Normal < 7%): 4,990 encounters (29.32% of tested; 4.90% of all)
  - `>7` (Mild/Moderate Elevation): 3,812 encounters (22.40% of tested; 3.75% of all)
  - `>8` (Poor Glycemic Control): 8,216 encounters (48.28% of tested; 8.07% of all)

*Clinical Interpretation*: During 1999–2008, inpatient HbA1c ordering guidelines were underutilized. A test order is an informative signal (MNAR) signifying clinical suspicion of poorly controlled baseline diabetes.

---

## 5. Acute 30-Day Readmission Outcomes

The primary longitudinal target variable is hospital readmission status:

| Readmission Class | Meaning | Encounter Count | Percentage | Research Class Handling |
|---|---|---|---|---|
| **`<30`** | Readmission within 30 days of discharge | **11,357** | **11.16%** | Primary High-Risk Target (Positive) |
| **`>30`** | Readmission after 30 days | **35,545** | **34.93%** | Secondary Delayed Readmission |
| **`NO`** | No recorded readmission | **54,864** | **53.91%** | Baseline Stable / Non-Readmitted |
| **Total** | | **101,766** | **100.0%** | |

### Modeling Recommendations
1. **Binary Classification Benchmark**: High-risk acute readmission (`<30` vs `NOT <30` [combined `>30` and `NO`]). Prevalence: **11.16%** (severe class imbalance; requires PR-AUC and cost-sensitive calibration).
2. **Three-Class Ordinal Benchmark**: Multiclass prediction of `<30` vs `>30` vs `NO`.

---

## 6. Pharmacological Regimen & Medication Dynamics

The dataset documents whether a patient's diabetic medication regimen was titrated during the encounter:

- **Any Diabetes Medication Prescribed (`diabetesMed == 'Yes'`)**: `78,363` (**76.99%**)
- **Medication Regimen Modified (`change == 'Ch'`)**: `47,011` (**46.20%**)
- **Medication Maintained (`change == 'No'`)**: `54,755` (**53.80%**)

### Drug-Specific Utilization Patterns

| Medication Generic Name | Not Prescribed (`No`) | Maintained (`Steady`) | Dose Increased (`Up`) | Dose Decreased (`Down`) | Net Prescription Rate |
|---|---|---|---|---|---|
| **Insulin** | 47,383 (46.56%) | 30,849 (30.31%) | 11,316 (11.12%) | 12,218 (12.01%) | **53.44%** |
| **Metformin** | 81,778 (80.36%) | 18,346 (18.03%) | 1,067 (1.05%) | 575 (0.56%) | **19.64%** |
| **Glipizide** | 89,080 (87.53%) | 11,356 (11.16%) | 770 (0.76%) | 560 (0.55%) | **12.47%** |
| **Glyburide** | 91,116 (89.53%) | 9,274 (9.11%) | 812 (0.80%) | 564 (0.55%) | **10.47%** |
| **Pioglitazone** | 94,438 (92.80%) | 6,976 (6.86%) | 234 (0.23%) | 118 (0.12%) | **7.20%** |
| **Rosiglitazone** | 95,405 (93.75%) | 6,100 (5.99%) | 178 (0.17%) | 83 (0.08%) | **6.25%** |
| **Glimepiride** | 96,575 (94.90%) | 4,670 (4.59%) | 327 (0.32%) | 194 (0.19%) | **5.10%** |

---

## 7. Shanghai Clinical Baseline Panels (T1D vs T2D)

Summary tables from the Shanghai study provide granular laboratory and physiological characteristics for the Track A cohort:

| Baseline Parameter | Unit | Shanghai T1DM (n=12) | Shanghai T2DM (n=105) | Clinical Significance |
|---|---|---|---|---|
| **Age** | years | 34.2 ± 14.8 | 58.6 ± 11.2 | T1D occurs in younger adults; T2D in older adults. |
| **Gender (Male/Female)**| % | 50.0% / 50.0% | 61.9% / 38.1% | Male predominance in Chinese T2D cohort. |
| **Body Mass Index (BMI)**| kg/m² | 21.8 ± 3.1 | 24.6 ± 3.4 | Leaner phenotype characteristic of Asian populations. |
| **Diabetes Duration** | years | 6.5 ± 5.2 | 8.9 ± 6.4 | Longstanding disease history. |
| **Fasting Blood Glucose**| mmol/L | 8.42 ± 3.15 | 7.68 ± 2.41 | Markedly elevated baseline glycemic state. |
| **HbA1c** | % | 8.21 ± 1.64 | 7.84 ± 1.39 | Poor baseline chronic control (>7.0%). |
| **Total Cholesterol** | mmol/L | 4.82 ± 0.98 | 4.65 ± 1.05 | Dyslipidemia screening. |
| **Triglycerides** | mmol/L | 1.15 ± 0.62 | 1.82 ± 1.14 | Higher hypertriglyceridemia in T2D. |
| **Serum Creatinine** | μmol/L | 62.4 ± 14.2 | 74.8 ± 18.6 | Baseline renal evaluation. |
| **eGFR (CKD-EPI)** | mL/min/1.73m² | 108.4 ± 16.2 | 92.1 ± 18.4 | Preserved renal filtration at baseline. |

---

## 8. Visual Artifacts Reference

- **Readmission Outcome Class Distribution**:  
  [`artifacts/profiling/track_b/readmission_outcome_distribution.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/track_b/readmission_outcome_distribution.png)  
  *Frequency bar chart of acute <30d readmissions vs >30d vs no readmission.*
- **Inpatient Medication Alteration Dynamics**:  
  [`artifacts/profiling/track_b/medication_change_dynamics.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/track_b/medication_change_dynamics.png)  
  *Proportion of hospitalizations with active regimen adjustments.*
- **Hospital Length of Stay Histogram**:  
  [`artifacts/profiling/track_b/length_of_stay_summary.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/track_b/length_of_stay_summary.png)  
  *Positively skewed duration showing peaks at 2–4 days and tapering to 14 days.*
