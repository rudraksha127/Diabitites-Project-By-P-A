# MIND-DM: Dataset Compatibility & Task Suitability Matrix
## Document ID: `P04_DATASET_COMPATIBILITY.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 04 of 54 — Dataset Discovery, Deep Research & Verification  
**Document Version:** 1.0.0  
**Status:** Approved Dataset Audit & Evidence Registry  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md) | [P01_RESEARCH_QUESTIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_QUESTIONS.md) | [P04_DATASET_MASTER_REGISTRY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_MASTER_REGISTRY.md)  
**Companion Documents:** [P04_DATASET_LITERATURE_MATRIX.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_LITERATURE_MATRIX.md) | [P04_VARIABLE_AVAILABILITY_MATRIX.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_VARIABLE_AVAILABILITY_MATRIX.md) | [P04_LICENSE_AND_ACCESS_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_LICENSE_AND_ACCESS_AUDIT.md) | [P04_OVERLAP_AND_LEAKAGE_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_OVERLAP_AND_LEAKAGE_AUDIT.md) | [P04_ACCESS_FEASIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_ACCESS_FEASIBILITY.md) | [P04_DATASET_SELECTION_DECISION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_SELECTION_DECISION.md)

---

## 1. Comprehensive 16-Dimension Cross-Dataset Comparison Matrix

The candidate datasets span radically different clinical topologies, observation structures, and pathophysiological timescales:

| # | Dimension | ShanghaiT1DM | ShanghaiT2DM | DiaTrend | HUPA-UCM | Glucose-ML (All) | DIAMOND RCT | SIDIAP | MIMIC-IV | UCI 130-US Hospitals |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **Dataset Name** | ShanghaiT1DM | ShanghaiT2DM | DiaTrend | HUPA-UCM | Glucose-ML | DIAMOND | SIDIAP | MIMIC-IV | UCI 130-US Hospitals |
| **2** | **Research Track** | Track A (CGM) | Track A (CGM) | Track A (CGM) | Track A (CGM) | Track A (CGM) | Track B / A | Track B (EHR) | Supp. Inpatient | Supp. Inpatient |
| **3** | **Population Type** | Adult T1D | Adult T2D | Adult T1D | Adult T1D | Mixed T1D/T2D/Control | Adult T1D & T2D | Primary Care T2D | High-Acuity ICU | Inpatient Diabetic |
| **4** | **Patient Count** | 12 | 105 | 54 | 25 | 2,500+ | 384 | 400,000+ | 50,000+ | 71,518 (101,766 enc) |
| **5** | **Observation Duration** | 14 days | 14 days | ~500 days/pt avg | 14 days | Variable (days to mo) | 6 months | Up to 15 years | 3–10 days (ICU) | 1–14 days (stay) |
| **6** | **Sampling Frequency** | 5 minutes | 5 minutes | 5 min (CGM) + 64Hz | 5 minutes | 5 minutes | 5 min (CGM) + Qtrly | Encounter (Qtr/Yr) | Irregular (1–4 hrs) | Discrete Encounter |
| **7** | **Available Variables** | Glucose, Insulin, Meals, HbA1c | Glucose, OADs, Insulin, Meals, Labs | Glucose, PPG, EDA, Accel, Temp | Glucose, Insulin, Meals, HR, Steps, Sleep | Harmonized Glucose, Covariates | Glucose, Serial HbA1c, Insulin, MDI | Serial HbA1c, Rx, Dispensing, Labs | ABG Glucose, IV Insulin, Vitals, Labs | 50 features, Cat. HbA1c, 23 Med changes |
| **8** | **Medication Detail** | Basal & Bolus SubQ | OAD Classes + Insulin | Partial Bolus | Basal & Bolus SubQ | Subset Dependent | Detailed MDI Regimen | Full ATC Dispensing & PDC | eMAR IV/SubQ Titrations | Up, Down, Steady, No |
| **9** | **Missingness Nature** | Sensor dropouts | Sensor dropouts | High wearable loss | Low (14-day stable) | Heterogeneous | Trial protocol gaps | Informative visit scheduling | Acuity-driven lab orders | 80% HbA1c untested |
| **10**| **Noise & Artefacts** | Warmup, PISA | Warmup, PISA | Motion, detachment | Minor sensor drift | Mixed sensor noise | Regulated trial checks | Billing/coding errors | Acute stress swings | Historical billing entry |
| **11**| **Target Outcomes** | Glucose, Hypo/Hyper | Glucose, Hypo/Hyper | Hypo, Stress, PISA | Glucose, Hypo/Hyper | Future Glucose | HbA1c Delta at 24w | HbA1c, MACE, DKD, DR | ICU Hypo, Mortality | 30-day Readmission |
| **12**| **Patient Identifier** | `Patient_01`–`12` | `Patient_1001`–`1105` | De-identified string| Sequential IDs | Sub-dataset specific | Subject GUID | Salted Hash CIP | `subject_id` | `patient_nbr` |
| **13**| **Licensing** | CC BY 4.0 | CC BY 4.0 | PhysioNet Credential| CC BY 4.0 | Mixed / MIT Code | Vivli Controlled | IDIAP Research Contract | PhysioNet Credential | CC BY 4.0 |
| **14**| **Access Restriction**| Open Public | Open Public | Credentialed CITI | Open Public | Open Code & Data | Controlled Proposal | Institutional Ethics | Credentialed CITI | Open Public |
| **15**| **Recommended Tasks**| Task A, Task B | Task A, Task B | Task A, Task E | Task A, Task B | Task A Benchmark | Task C, Hierarchical | Task C, Task D | Inpatient Acute Instability| Inpatient Readmission |
| **16**| **Known Limitations**| Small sample size | Single-center (China)| Severe wearable gaps| Small sample size | Inconsistent fields | Gated proposal review | Language/catalog (Catalan) | Extreme ICU confounding | Coarse categorical fields|

---

## 2. Granular Task-Specific Suitability Rankings

Rather than producing a flawed universal ranking, datasets are evaluated independently across ten distinct research tasks:

### Task 1: Short-Term Glucose Forecasting (30–60 min)
1. **ShanghaiT2DM:** `RANK 1` | **Confidence: HIGH** (Sufficient sample size $N=105$, continuous 5-min epochs, verified FreeStyle Libre).
2. **HUPA-UCM:** `RANK 2` | **Confidence: HIGH** (Multimodal synchronized meal, insulin, and smartwatch telemetry).
3. **ShanghaiT1DM:** `RANK 3` | **Confidence: HIGH** (Clean benchmark, but limited to $N=12$).
4. **DiaTrend:** `RANK 4` | **Confidence: MODERATE** (Extensive longitudinal duration, but high wearable missingness).
5. **UCI 130-US Hospitals / SIDIAP:** `UNSUITABLE` (No continuous 5-minute CGM telemetry).

### Task 2: Hypoglycemia & Hyperglycemia Event Classification
1. **DiaTrend:** `RANK 1` | **Confidence: HIGH** (27,000 days of real-world ambulatory monitoring with verified nocturnal events).
2. **ShanghaiT1DM / T2DM:** `RANK 2` | **Confidence: HIGH** (Verified postprandial hyperglycemia and acute nadirs).
3. **HUPA-UCM:** `RANK 3` | **Confidence: HIGH** (Synchronized heart rate and activity context during events).
4. **MIMIC-IV / UCI 130:** `UNSUITABLE` (Lacks ambulatory continuous event labels).

### Task 3: Missingness Robustness & Imputation Benchmarking
1. **Glucose-ML Collection:** `RANK 1` | **Confidence: HIGH** (Vast diversity of real-world dropout profiles across 10 cohorts).
2. **DiaTrend:** `RANK 2` | **Confidence: HIGH** (Real-world packet loss, sensor detachment, and recharging gaps).
3. **ShanghaiT2DM:** `RANK 3` | **Confidence: HIGH** (Standard benchmark for evaluating continuous gap lengths).

### Task 4: Irregular Time-Series Modeling (Neural ODEs / GRU-D)
1. **HUPA-UCM:** `RANK 1` | **Confidence: HIGH** (Asynchronous arrival of meal tags, insulin doses, and smartwatch telemetry).
2. **DiaTrend:** `RANK 2` | **Confidence: HIGH** (Asynchronous wearable sampling rates: 5 min, 4 Hz, 64 Hz).
3. **MIMIC-IV:** `RANK 3` | **Confidence: HIGH** (Highly irregular clinical encounter and blood draw timestamps).

### Task 5: Sensor Noise & Artefact Discrimination (PISA Filtering)
1. **DiaTrend:** `RANK 1` | **Confidence: HIGH** (Synchronized 3-axis accelerometer and skin temperature enable ground-truth mechanical compression detection).
2. **HUPA-UCM:** `RANK 2` | **Confidence: HIGH** (Fitbit sleep stages and step counts provide behavioral posture validation).
3. **ShanghaiT1DM / T2DM:** `RANK 3` | **Confidence: MODERATE** (Contains nocturnal PISA, but lacks concurrent actigraphy).

### Task 6: Medication-Aware Longitudinal T2D Risk Prediction
1. **SIDIAP:** `RANK 1` | **Confidence: GOLD_STANDARD** (Over 400,000 real-world longitudinal outpatient drug regimens).
2. **DIAMOND Trial:** `RANK 2` | **Confidence: HIGH** (Controlled MDI insulin regimens with verified adherence logs).
3. **ShanghaiT2DM:** `RANK 3` | **Confidence: MODERATE** (Covers oral antidiabetic drug classes, but only over 14 days).
4. **UCI 130-US Hospitals:** `RANK 4` | **Confidence: MODERATE** (Tracks 23 medication changes, but lacks long-term follow-up).

### Task 7: Outpatient $\text{HbA}_{1c}$ Deterioration Prediction (6–12 months)
1. **SIDIAP:** `RANK 1` | **Confidence: GOLD_STANDARD** (15 years of serial certified primary care laboratory $\text{HbA}_{1c}$ assays).
2. **DIAMOND Trial:** `RANK 2` | **Confidence: HIGH** (Controlled 6-month trial with 12- and 24-week lab endpoints).
3. **Shanghai / DiaTrend / HUPA:** `UNSUITABLE` (Observation duration $\le 14$ days; cannot evaluate multi-month deterioration).

### Task 8: Cardiovascular Complication Risk (MACE)
1. **SIDIAP:** `RANK 1` | **Confidence: GOLD_STANDARD** (Validated ICD-10 registry linkage to myocardial infarction and stroke).
2. **All Other Datasets:** `UNSUITABLE` (Lack multi-year longitudinal cardiovascular follow-up).

### Task 9: Diabetic Kidney Disease (DKD Progression)
1. **SIDIAP:** `RANK 1` | **Confidence: GOLD_STANDARD** (Serial outpatient eGFR and UACR records over decades).
2. **All Other Datasets:** `UNSUITABLE` (Lack serial multi-year renal laboratory tracking).

### Task 10: Diabetic Retinopathy (DR Progression)
1. **SIDIAP:** `RANK 1` | **Confidence: GOLD_STANDARD** (Linked primary care and ophthalmologic screening records).
2. **All Other Datasets:** `UNSUITABLE` (Lack ophthalmologic staging outcomes).
