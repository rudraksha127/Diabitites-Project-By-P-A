# MIND-DM: Clinical Variable Availability & Data Dictionary Matrix
## Document ID: `P04_VARIABLE_AVAILABILITY_MATRIX.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 04 of 54 — Dataset Discovery, Deep Research & Verification  
**Document Version:** 1.0.0  
**Status:** Approved Dataset Audit & Evidence Registry  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P01_RESEARCH_QUESTIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_QUESTIONS.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md) | [P04_DATASET_MASTER_REGISTRY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_MASTER_REGISTRY.md)  
**Companion Documents:** [P04_DATASET_LITERATURE_MATRIX.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_LITERATURE_MATRIX.md) | [P04_LICENSE_AND_ACCESS_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_LICENSE_AND_ACCESS_AUDIT.md) | [P04_DATASET_COMPATIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_COMPATIBILITY.md) | [P04_OVERLAP_AND_LEAKAGE_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_OVERLAP_AND_LEAKAGE_AUDIT.md) | [P04_ACCESS_FEASIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_ACCESS_FEASIBILITY.md) | [P04_DATASET_SELECTION_DECISION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_SELECTION_DECISION.md)

---

## 1. Variable Availability Audit Invariant

In healthcare machine learning, **never mark a variable as available merely because a dataset touches diabetes**. Every availability status in this audit reflects direct inspection of verified repository schemas, data dictionaries, and foundational publications.

### Standardized Status Taxonomy:
- **`AVAILABLE`:** Field exists natively in tabular/sequence files with confirmed clinical definitions and units.
- **`PARTIALLY_AVAILABLE`:** Field exists only for a subset of participants, is uncalibrated, recorded as coarse categorical ranges, or intermittently documented.
- **`NOT_AVAILABLE`:** Field does not exist in the source dataset.
- **`NOT_VERIFIED`:** Evidence is insufficient to confirm availability without physical data ingestion under DUA.

---

## 2. Systematic Cross-Dataset Variable Matrix

| # | Clinical / Physiological Variable | Shanghai T1DM | Shanghai T2DM | DiaTrend | HUPA-UCM | Glucose-ML (Consolidated) | DIAMOND RCT | SIDIAP Primary Care | MIMIC-IV (ICU) | UCI 130-US Hospitals |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **Continuous Glucose Monitoring (CGM)** | **AVAILABLE** | **AVAILABLE** | **AVAILABLE** | **AVAILABLE** | **AVAILABLE** | **AVAILABLE** | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE |
| **2** | **Serial Glycated Hemoglobin ($\text{HbA}_{1c}$)** | PARTIALLY_AVAILABLE (Baseline only) | PARTIALLY_AVAILABLE (Baseline only) | NOT_AVAILABLE | NOT_AVAILABLE | PARTIALLY_AVAILABLE (Select subsets) | **AVAILABLE** (Baseline, 12w, 24w) | **AVAILABLE** (Multi-year serial) | PARTIALLY_AVAILABLE (Inpatient labs) | PARTIALLY_AVAILABLE (Categorical, 20%) |
| **3** | **Fasting Blood Glucose (Venous)** | **AVAILABLE** | **AVAILABLE** | NOT_AVAILABLE | NOT_AVAILABLE | PARTIALLY_AVAILABLE | **AVAILABLE** | **AVAILABLE** | **AVAILABLE** | NOT_AVAILABLE |
| **4** | **Random / POC Bedside Glucose** | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | PARTIALLY_AVAILABLE | **AVAILABLE** (SMBG logs) | **AVAILABLE** | **AVAILABLE** (Fingerstick & ABG) | NOT_AVAILABLE |
| **5** | **Subcutaneous Insulin Dose (Units/Time)** | **AVAILABLE** | **AVAILABLE** | PARTIALLY_AVAILABLE | **AVAILABLE** | **AVAILABLE** (Ohio, Shanghai, etc.) | **AVAILABLE** | PARTIALLY_AVAILABLE (Prescribed units) | **AVAILABLE** (eMAR subcutaneous) | PARTIALLY_AVAILABLE (Up/Down/Steady) |
| **6** | **Oral Antidiabetic Medications (OAD)** | NOT_AVAILABLE (T1D only) | **AVAILABLE** | NOT_AVAILABLE | NOT_AVAILABLE | PARTIALLY_AVAILABLE (T2D subsets) | **AVAILABLE** | **AVAILABLE** (Full ATC `A10B`) | **AVAILABLE** (Inpatient eMAR) | **AVAILABLE** (23 agents tracked) |
| **7** | **Medication Start / Stop Dates** | NOT_AVAILABLE | PARTIALLY_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | **AVAILABLE** (Trial period) | **AVAILABLE** (Prescription duration) | **AVAILABLE** (Admission eMAR) | NOT_AVAILABLE |
| **8** | **Medication Dosage Changes** | NOT_AVAILABLE | **AVAILABLE** | NOT_AVAILABLE | NOT_AVAILABLE | PARTIALLY_AVAILABLE | **AVAILABLE** | **AVAILABLE** (Serial prescription steps)| **AVAILABLE** (eMAR titrations) | PARTIALLY_AVAILABLE (Up/Down flag only) |
| **9** | **Prescription Orders (EHR)** | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | **AVAILABLE** (Investigator orders) | **AVAILABLE** (Primary care CPOE) | **AVAILABLE** (Hospital pharmacy orders)| NOT_AVAILABLE |
| **10**| **Pharmacy Retail Dispensing Records** | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | **AVAILABLE** (CatSalut billing claims)| NOT_AVAILABLE | NOT_AVAILABLE |
| **11**| **Medication Adherence Indicators** | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | PARTIALLY_AVAILABLE (Pill/Vial counts) | **AVAILABLE** (PDC / MPR calculations)| NOT_AVAILABLE | NOT_AVAILABLE |
| **12**| **Meal Timings & Carbohydrate Intake** | **AVAILABLE** | **AVAILABLE** | PARTIALLY_AVAILABLE | **AVAILABLE** | **AVAILABLE** (Ohio, Shanghai, HUPA) | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE (Enteral/TPN only) | NOT_AVAILABLE |
| **13**| **Physical Activity / Step Counts** | NOT_AVAILABLE | NOT_AVAILABLE | **AVAILABLE** (3-axis Accel) | **AVAILABLE** (Fitbit Steps) | PARTIALLY_AVAILABLE (DiaTrend, D1NAMO)| NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE |
| **14**| **Sleep Duration & Architecture** | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | **AVAILABLE** (Fitbit Sleep) | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE |
| **15**| **Heart Rate / Physiological Vitals** | NOT_AVAILABLE | NOT_AVAILABLE | **AVAILABLE** (PPG 64Hz) | **AVAILABLE** (Fitbit HR) | PARTIALLY_AVAILABLE (D1NAMO, DiaTrend) | NOT_AVAILABLE | PARTIALLY_AVAILABLE (Routine clinics) | **AVAILABLE** (Continuous telemetry) | NOT_AVAILABLE |
| **16**| **Body Mass Index (BMI)** | **AVAILABLE** | **AVAILABLE** | NOT_AVAILABLE | PARTIALLY_AVAILABLE | PARTIALLY_AVAILABLE | **AVAILABLE** | **AVAILABLE** | **AVAILABLE** | NOT_AVAILABLE |
| **17**| **Blood Pressure (Systolic/Diastolic)**| **AVAILABLE** | **AVAILABLE** | NOT_AVAILABLE | NOT_AVAILABLE | PARTIALLY_AVAILABLE | **AVAILABLE** | **AVAILABLE** | **AVAILABLE** (Invasive/Cuff) | NOT_AVAILABLE |
| **18**| **Serum Creatinine** | **AVAILABLE** | **AVAILABLE** | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | **AVAILABLE** | **AVAILABLE** | **AVAILABLE** | NOT_AVAILABLE |
| **19**| **Estimated GFR (eGFR)** | **AVAILABLE** | **AVAILABLE** | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | **AVAILABLE** | **AVAILABLE** (Serial longitudinal) | **AVAILABLE** | NOT_AVAILABLE |
| **20**| **Albuminuria (UACR / Microalbumin)** | PARTIALLY_AVAILABLE | PARTIALLY_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | PARTIALLY_AVAILABLE | **AVAILABLE** | **AVAILABLE** | NOT_AVAILABLE |
| **21**| **Cardiovascular Outcomes (MACE)** | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | **AVAILABLE** (ICD-10 linked hospital) | NOT_AVAILABLE (In-hospital MI only) | NOT_AVAILABLE |
| **22**| **Diabetic Kidney Disease (DKD)** | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | **AVAILABLE** (Sustained eGFR decline) | NOT_AVAILABLE (Acute AKI only) | NOT_AVAILABLE |
| **23**| **Diabetic Retinopathy (DR)** | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | **AVAILABLE** (Ophthalmology screening)| NOT_AVAILABLE | NOT_AVAILABLE |
| **24**| **Hospital Readmission Target** | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | **AVAILABLE** | **AVAILABLE** (ICU readmission) | **AVAILABLE** (30-day readmit target) |
| **25**| **Mortality Records** | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | NOT_AVAILABLE | **AVAILABLE** (Catalan Civil Registry) | **AVAILABLE** (In-hospital & SSDI) | NOT_AVAILABLE |

---

## 3. Data Dictionary Specifications for Key Ingested Fields

The following table provides verified technical data dictionaries for fields entering the MIND-DM Data Engineering Layer:

| Target Variable | Data Type | Canonical Unit | Raw Source Unit | Representation Schema | Valid Physical Range |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CGM Glucose** | `float64` | $\text{mg/dL}$ | $\text{mmol/L}$ or $\text{mg/dL}$ | `CanonicalCGMRecord.glucose_mg_dl` | $[20.0, 600.0]\text{ mg/dL}$ |
| **Glycated Hemoglobin ($\text{HbA}_{1c}$)**| `float64` | $\%$ & $\text{mmol/mol}$| DCCT $\%$ or IFCC | `CanonicalLabRecord.value_numeric` | $[3.5, 20.0]\% \quad (15\text{--}195\text{ mmol/mol})$ |
| **Insulin Bolus** | `float64` | Units | International Units | `CanonicalCGMRecord.insulin_bolus` | $[0.1, 100.0]\text{ Units}$ |
| **Meal Carbohydrates** | `float64` | Grams | Grams | `CanonicalCGMRecord.carbs_grams` | $[1.0, 300.0]\text{ Grams}$ |
| **Heart Rate** | `float64` | Beats/Min (BPM) | BPM | `CanonicalCGMRecord.heart_rate` | $[30.0, 240.0]\text{ BPM}$ |
| **Serum Creatinine** | `float64` | $\text{mg/dL}$ | $\text{mg/dL}$ or $\mu\text{mol/L}$ | `CanonicalLabRecord.value_numeric` | $[0.2, 25.0]\text{ mg/dL}$ |
| **Estimated GFR (eGFR)** | `float64` | $\text{mL/min/1.73m}^2$ | $\text{mL/min/1.73m}^2$ | `CanonicalLabRecord.value_numeric` | $[1.0, 150.0]\text{ mL/min/1.73m}^2$ |
| **Medication Change Code** | `str` | Enum | Categorical | `CanonicalMedicationEvent.record_type` | `No`, `Steady`, `Up`, `Down` |
| **30-Day Hospital Readmission** | `str` | Enum | Categorical | Binary Label | `<30`, `>30`, `NO` |
