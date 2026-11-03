# MIND-DM: Schema-Level Column Inspection Dossier
## Document ID: `P06_SCHEMA_INSPECTION.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 06 of 54 — Dataset Schema Inspection & Canonical Mapping  
**Document Version:** 1.0.0  
**Status:** Executed & Audited  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P06_FILE_INVENTORY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P06_FILE_INVENTORY.md) | [schema_registry.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/schema_registry.yaml)

---

## 1. Inspection Methodology & Domain Taxonomy

In accordance with Prompt 06 Section 3, all columns across acquired tables were inspected without modifying the original data. Each field is assigned to one of seventeen mutually exclusive clinical and technical semantic domains:

* **A. `PATIENT_IDENTIFIER`:** Pseudonymized person-level key.
* **B. `ENCOUNTER_IDENTIFIER`:** Visit, admission, or encounter key.
* **C. `TIMESTAMP_DATE`:** Chronological index or duration marker.
* **D. `GLUCOSE_MEASUREMENT`:** Interstitial or blood glucose level.
* **E. `LABORATORY_MEASUREMENT`:** Certified clinical biomarker (e.g. $\text{HbA}_{1c}$, C-peptide, lipid profile).
* **F. `MEDICATION_EVENT`:** Prescription or administration indicator.
* **G. `MEDICATION_DOSAGE`:** Quantitative dose amount or continuous infusion rate.
* **H. `PRESCRIPTION_RECORD`:** Physician drug order metadata.
* **I. `DISPENSING_RECORD`:** Pharmacy fulfillment event.
* **J. `ADHERENCE_EVIDENCE`:** Ingestion or refill adherence evidence.
* **K. `DEMOGRAPHIC_VARIABLE`:** Age, biological sex, anthropometry, lifestyle.
* **L. `CLINICAL_DIAGNOSIS`:** ICD diagnosis codes, comorbidity flags.
* **M. `CLINICAL_OUTCOME`:** Readmission, acute hypoglycemia, complication event, mortality.
* **N. `ACTIVITY_MEAL_INFO`:** Dietary intake logs, physical actigraphy.
* **O. `SENSOR_QUALITY_INDICATOR`:** Signal artefact or calibration flag.
* **P. `ADMINISTRATIVE_VARIABLE`:** Healthcare utilization, billing, specialty.
* **Q. `UNKNOWN_UNCLASSIFIED`:** Ambiguous or unverified fields.

---

## 2. Table 1: Shanghai CGM Patient Trajectories (11 Columns)

Applies to all 128 individual participant workbooks in `Shanghai_T1DM/` and `Shanghai_T2DM/`:

| Index | Field Name | Data Type | Semantic Domain | Unit | Granularity | Mandatory | Sensitive | Status |
| :---: | :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| 1 | `Date` | `datetime` | `TIMESTAMP_DATE` | YYYY-MM-DD hh:mm | 15-min epoch | Yes | No | VERIFIED |
| 2 | `CGM (mg / dl)` | `float` | `GLUCOSE_MEASUREMENT` | mg/dL | 15-min continuous | Yes | No | VERIFIED |
| 3 | `CBG (mg / dl)` | `float` | `GLUCOSE_MEASUREMENT` | mg/dL | Event-driven | No | No | VERIFIED |
| 4 | `Blood Ketone (mmol / L)` | `float` | `LABORATORY_MEASUREMENT` | mmol/L | Event-driven | No | No | VERIFIED |
| 5 | `Dietary intake` | `string` | `ACTIVITY_MEAL_INFO` | text description | Prandial event | No | No | VERIFIED |
| 6 | `饮食` | `string` | `ACTIVITY_MEAL_INFO` | text (Chinese) | Prandial event | No | No | VERIFIED |
| 7 | `Insulin dose - s.c.` | `float` | `MEDICATION_DOSAGE` | IU | Injection event | No | No | VERIFIED |
| 8 | `Non-insulin hypoglycemic agents` | `string` | `MEDICATION_EVENT` | compound text | Admin event | No | No | VERIFIED |
| 9 | `CSII - bolus insulin (Novolin R, IU)` | `float` | `MEDICATION_DOSAGE` | IU | Pump bolus | No | No | VERIFIED |
| 10 | `CSII - basal insulin (Novolin R, IU / H)` | `float` | `MEDICATION_DOSAGE` | IU/h | Hourly rate | No | No | VERIFIED |
| 11 | `Insulin dose - i.v.` | `float` | `MEDICATION_DOSAGE` | IU | Infusion event | No | No | VERIFIED |

---

## 3. Table 2: Shanghai Patient Clinical Baseline Summaries (33 Columns)

Applies to `Shanghai_T1DM_Summary.xlsx` and `Shanghai_T2DM_Summary.xlsx`:

| Index | Field Name | Data Type | Semantic Domain | Unit | Granularity | Sensitive | Status |
| :---: | :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| 1 | `Patient Number` | `string` | `PATIENT_IDENTIFIER` | nominal ID | Baseline | Yes | VERIFIED |
| 2 | `Gender (Female=1, Male=2)` | `integer` | `DEMOGRAPHIC_VARIABLE` | binary (1/2) | Baseline | No | VERIFIED |
| 3 | `Age (years)` | `integer` | `DEMOGRAPHIC_VARIABLE` | years | Baseline | No | VERIFIED |
| 4 | `Height (m)` | `float` | `DEMOGRAPHIC_VARIABLE` | meters | Baseline | No | VERIFIED |
| 5 | `Weight (kg)` | `float` | `DEMOGRAPHIC_VARIABLE` | kilograms | Baseline | No | VERIFIED |
| 6 | `BMI (kg/m2)` | `float` | `DEMOGRAPHIC_VARIABLE` | $\text{kg/m}^2$ | Baseline | No | VERIFIED |
| 7 | `Smoking History (pack year)` | `float` | `DEMOGRAPHIC_VARIABLE` | pack-years | Lifetime | No | VERIFIED |
| 8 | `Alcohol Drinking History` | `string` | `DEMOGRAPHIC_VARIABLE` | categorical | Lifetime | No | VERIFIED |
| 9 | `Type of Diabetes` | `string` | `CLINICAL_DIAGNOSIS` | categorical | Baseline | No | VERIFIED |
| 10 | `Duration of Diabetes  (years)` | `float` | `CLINICAL_DIAGNOSIS` | years | Baseline | No | VERIFIED |
| 11 | `Acute Diabetic Complications` | `string` | `CLINICAL_DIAGNOSIS` | text | Baseline | No | VERIFIED |
| 12 | `Diabetic Macrovascular  Complications` | `string` | `CLINICAL_DIAGNOSIS` | text | Baseline | No | VERIFIED |
| 13 | `Diabetic Microvascular Complications` | `string` | `CLINICAL_DIAGNOSIS` | text | Baseline | No | VERIFIED |
| 14 | `Comorbidities` | `string` | `CLINICAL_DIAGNOSIS` | text | Baseline | No | VERIFIED |
| 15 | `Hypoglycemic Agents` | `string` | `MEDICATION_EVENT` | text | Baseline | No | VERIFIED |
| 16 | `Other Agents` | `string` | `MEDICATION_EVENT` | text | Baseline | No | VERIFIED |
| 17 | `Fasting Plasma Glucose (mg/dl)` | `float` | `LABORATORY_MEASUREMENT` | mg/dL | Baseline lab | No | VERIFIED |
| 18 | `2-hour Postprandial Glucose (mg/dl)` | `float` | `LABORATORY_MEASUREMENT` | mg/dL | Challenge lab | No | VERIFIED |
| 19 | `Fasting C-peptide (nmol/L)` | `float` | `LABORATORY_MEASUREMENT` | nmol/L | Baseline lab | No | VERIFIED |
| 20 | `2-hour Postprandial C-peptide` | `float` | `LABORATORY_MEASUREMENT` | nmol/L | Challenge lab | No | VERIFIED |
| 21 | `Fasting Insulin (pmol/L)` | `float` | `LABORATORY_MEASUREMENT` | pmol/L | Baseline lab | No | VERIFIED |
| 22 | `2-hour Postprandial Insulin` | `float` | `LABORATORY_MEASUREMENT` | pmol/L | Challenge lab | No | VERIFIED |
| 23 | `HbA1c (mmol/mol)` | `float` | `LABORATORY_MEASUREMENT` | mmol/mol | Baseline lab | No | VERIFIED |
| 24 | `Glycated Albumin (%)` | `float` | `LABORATORY_MEASUREMENT` | percentage | Baseline lab | No | VERIFIED |
| 25 | `Total Cholesterol (mmol/L)` | `float` | `LABORATORY_MEASUREMENT` | mmol/L | Baseline lab | No | VERIFIED |
| 26 | `Triglyceride (mmol/L)` | `float` | `LABORATORY_MEASUREMENT` | mmol/L | Baseline lab | No | VERIFIED |
| 27 | `HDL Cholesterol (mmol/L)` | `float` | `LABORATORY_MEASUREMENT` | mmol/L | Baseline lab | No | VERIFIED |
| 28 | `LDL Cholesterol (mmol/L)` | `float` | `LABORATORY_MEASUREMENT` | mmol/L | Baseline lab | No | VERIFIED |
| 29 | `Creatinine (umol/L)` | `float` | `LABORATORY_MEASUREMENT` | $\mu\text{mol/L}$ | Baseline lab | No | VERIFIED |
| 30 | `eGFR (ml/min/1.73m2)` | `float` | `LABORATORY_MEASUREMENT` | $\text{mL/min/1.73m}^2$ | Baseline lab | No | VERIFIED |
| 31 | `Uric Acid (mmol/L)` | `float` | `LABORATORY_MEASUREMENT` | mmol/L | Baseline lab | No | VERIFIED |
| 32 | `Blood Urea Nitrogen (mmol/L)` | `float` | `LABORATORY_MEASUREMENT` | mmol/L | Baseline lab | No | VERIFIED |
| 33 | `Hypoglycemia (yes/no)` | `string` | `CLINICAL_OUTCOME` | binary (yes/no) | Historical | No | VERIFIED |

---

## 4. Table 3: UCI Diabetes 130-US Hospitals (`diabetic_data.csv`, 50 Columns)

| Index | Field Name | Data Type | Semantic Domain | Unit | Granularity | Sensitive | Status |
| :---: | :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| 1 | `encounter_id` | `integer` | `ENCOUNTER_IDENTIFIER` | nominal ID | Admission event | Yes | VERIFIED |
| 2 | `patient_nbr` | `integer` | `PATIENT_IDENTIFIER` | nominal ID | Longitudinal key | Yes | VERIFIED |
| 3 | `race` | `string` | `DEMOGRAPHIC_VARIABLE` | categorical | Static | No | VERIFIED |
| 4 | `gender` | `string` | `DEMOGRAPHIC_VARIABLE` | categorical | Static | No | VERIFIED |
| 5 | `age` | `string` | `DEMOGRAPHIC_VARIABLE` | 10-year band | Encounter | No | VERIFIED |
| 6 | `weight` | `string` | `DEMOGRAPHIC_VARIABLE` | 25-lb band | Encounter | No | VERIFIED |
| 7 | `admission_type_id` | `integer` | `ENCOUNTER_IDENTIFIER` | code (1-8) | Encounter | No | VERIFIED |
| 8 | `discharge_disposition_id` | `integer` | `ENCOUNTER_IDENTIFIER` | code (1-30) | Discharge | No | VERIFIED |
| 9 | `admission_source_id` | `integer` | `ENCOUNTER_IDENTIFIER` | code (1-26) | Admission | No | VERIFIED |
| 10 | `time_in_hospital` | `integer` | `TIMESTAMP_DATE` | days (1-14) | Encounter duration | No | VERIFIED |
| 11 | `payer_code` | `string` | `ADMINISTRATIVE_VARIABLE` | categorical | Billing | No | VERIFIED |
| 12 | `medical_specialty` | `string` | `ADMINISTRATIVE_VARIABLE` | categorical | Provider | No | VERIFIED |
| 13 | `num_lab_procedures` | `integer` | `LABORATORY_MEASUREMENT` | count | Encounter sum | No | VERIFIED |
| 14 | `num_procedures` | `integer` | `ADMINISTRATIVE_VARIABLE` | count | Encounter sum | No | VERIFIED |
| 15 | `num_medications` | `integer` | `MEDICATION_EVENT` | count | Encounter sum | No | VERIFIED |
| 16 | `number_outpatient` | `integer` | `ADMINISTRATIVE_VARIABLE` | count | Prior 12 months | No | VERIFIED |
| 17 | `number_emergency` | `integer` | `ADMINISTRATIVE_VARIABLE` | count | Prior 12 months | No | VERIFIED |
| 18 | `number_inpatient` | `integer` | `ADMINISTRATIVE_VARIABLE` | count | Prior 12 months | No | VERIFIED |
| 19 | `diag_1` | `string` | `CLINICAL_DIAGNOSIS` | ICD-9 | Primary diagnosis | No | VERIFIED |
| 20 | `diag_2` | `string` | `CLINICAL_DIAGNOSIS` | ICD-9 | Secondary diagnosis | No | VERIFIED |
| 21 | `diag_3` | `string` | `CLINICAL_DIAGNOSIS` | ICD-9 | Comorbidity | No | VERIFIED |
| 22 | `number_diagnoses` | `integer` | `CLINICAL_DIAGNOSIS` | count | Encounter sum | No | VERIFIED |
| 23 | `max_glu_serum` | `string` | `GLUCOSE_MEASUREMENT` | categorical | Encounter peak | No | VERIFIED |
| 24 | `A1Cresult` | `string` | `LABORATORY_MEASUREMENT` | categorical | Encounter test | No | VERIFIED |
| 25-47| *(23 discrete drug indicators)* | `string` | `MEDICATION_EVENT` | Up/Down/Steady/No | Encounter regimen | No | VERIFIED |
| 48 | `change` | `string` | `MEDICATION_EVENT` | Ch / No | Encounter regimen | No | VERIFIED |
| 49 | `diabetesMed` | `string` | `MEDICATION_EVENT` | Y / N | Encounter regimen | No | VERIFIED |
| 50 | `readmitted` | `string` | `CLINICAL_OUTCOME` | <30, >30, NO | 30-day window | No | VERIFIED |
