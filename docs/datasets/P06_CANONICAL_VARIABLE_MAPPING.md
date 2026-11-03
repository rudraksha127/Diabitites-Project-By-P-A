# MIND-DM: Canonical Variable Mapping Specification
## Document ID: `P06_CANONICAL_VARIABLE_MAPPING.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 06 of 54 — Dataset Schema Inspection & Canonical Mapping  
**Document Version:** 1.0.0  
**Status:** Executed & Audited  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md) | [canonical_variable_mapping.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/canonical_variable_mapping.yaml)

---

## 1. Executive Summary & Mapping Principles

The MIND-DM Canonical Schema provides a harmonized biomedical ontology for multi-scale diabetes data. To prevent scientific distortion, the following invariants are enforced:
1. **Evidence-Based Mapping:** Field equivalences are established strictly upon published peer-reviewed documentation, verified protocols, and direct schema inspection.
2. **Preservation of Native Units:** Units are documented, but **no value conversions or mathematical transformations are applied during Prompt 06**.
3. **Explicit Uncertainty:** Any field whose clinical equivalence cannot be established with $100\%$ certainty is marked as `PARTIALLY_VERIFIED`, `INFERRED`, or `NOT_AVAILABLE`.
4. **Epistemic States:** All mappings conform to the standard project states: `VERIFIED`, `PARTIALLY_VERIFIED`, `INFERRED`, `NOT_AVAILABLE`, `NOT_VERIFIED`, and `NOT_APPLICABLE`.

---

## 2. Canonical Domain Mappings: Track A (CGM Time-Series Intelligence)

### 2.1 CGM Sensor Observations & Glycemic References
| Dataset ID | Source File / Table | Original Field | Canonical Field | Original Type | Canonical Semantic Type | Source Unit | Target Unit | Status | Confidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| `SHANGHAI_CGM` | `patient_cgm_timeseries` | `Date` | `measurement_timestamp` | `datetime` | `timestamp_iso8601` | YYYY-MM-DD hh:mm | UTC ISO 8601 | **VERIFIED** | HIGH |
| `SHANGHAI_CGM` | `patient_cgm_timeseries` | `CGM (mg / dl)` | `glucose_cgm_interstitial` | `float` | `continuous_numeric` | $\text{mg/dL}$ | $\text{mg/dL}$ | **VERIFIED** | HIGH |
| `SHANGHAI_CGM` | `patient_cgm_timeseries` | `CBG (mg / dl)` | `glucose_capillary_reference`| `float` | `continuous_numeric` | $\text{mg/dL}$ | $\text{mg/dL}$ | **VERIFIED** | HIGH |
| `SHANGHAI_CGM` | `patient_cgm_timeseries` | `Blood Ketone (mmol / L)` | `blood_ketone_concentration`| `float` | `continuous_numeric` | $\text{mmol/L}$ | $\text{mmol/L}$ | **VERIFIED** | HIGH |

### 2.2 Exogenous Interventions & Prandial Events
| Dataset ID | Source File / Table | Original Field | Canonical Field | Original Type | Canonical Semantic Type | Source Unit | Target Unit | Status | Confidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| `SHANGHAI_CGM` | `patient_cgm_timeseries` | `Dietary intake` | `meal_description_text` | `string` | `text_unstructured` | text | string | **VERIFIED** | HIGH |
| `SHANGHAI_CGM` | `patient_cgm_timeseries` | `饮食` | `meal_description_chinese`| `string` | `text_unstructured` | text | string | **VERIFIED** | HIGH |
| `SHANGHAI_CGM` | `patient_cgm_timeseries` | `Insulin dose - s.c.` | `insulin_dose_subcutaneous`| `float` | `continuous_numeric` | $\text{IU}$ | $\text{IU}$ | **VERIFIED** | HIGH |
| `SHANGHAI_CGM` | `patient_cgm_timeseries` | `Non-insulin hypoglycemic agents`| `oral_hypoglycemic_agent` | `string` | `categorical_compound` | text | standardized drug | **VERIFIED** | HIGH |
| `SHANGHAI_CGM` | `patient_cgm_timeseries` | `CSII - bolus insulin (Novolin R, IU)` | `insulin_pump_prandial_bolus` | `float` | `continuous_numeric` | $\text{IU}$ | $\text{IU}$ | **VERIFIED** | HIGH |
| `SHANGHAI_CGM` | `patient_cgm_timeseries` | `CSII - basal insulin (Novolin R, IU / H)` | `insulin_pump_basal_rate` | `float` | `continuous_numeric` | $\text{IU/h}$ | $\text{IU/h}$ | **VERIFIED** | HIGH |
| `SHANGHAI_CGM` | `patient_cgm_timeseries` | `Insulin dose - i.v.` | `insulin_dose_intravenous` | `float` | `continuous_numeric` | $\text{IU}$ | $\text{IU}$ | **VERIFIED** | HIGH |

---

## 3. Canonical Domain Mappings: Track B (Longitudinal T2D & Clinical Benchmarks)

### 3.1 Patient Identity & Clinical History
| Dataset ID | Source File / Table | Original Field | Canonical Field | Original Type | Canonical Semantic Type | Source Unit | Target Unit | Status | Confidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| `UCI_130_HOSP` | `diabetic_data.csv` | `patient_nbr` | `patient_id` | `integer` | `nominal_identifier` | nominal ID | unique_patient_id | **VERIFIED** | HIGH |
| `UCI_130_HOSP` | `diabetic_data.csv` | `encounter_id` | `encounter_id` | `integer` | `nominal_identifier` | nominal ID | unique_encounter_id | **VERIFIED** | HIGH |
| `UCI_130_HOSP` | `diabetic_data.csv` | `time_in_hospital`| `hospital_stay_duration_days` | `integer` | `discrete_numeric` | days (1-14) | days | **VERIFIED** | HIGH |
| `UCI_130_HOSP` | `diabetic_data.csv` | `A1Cresult` | `hba1c_category` | `string` | `categorical_ordinal` | >8, >7, Norm, None | ordinal indicator | **VERIFIED** | HIGH |
| `UCI_130_HOSP` | `diabetic_data.csv` | `diag_1` | `primary_diagnosis_icd9` | `string` | `clinical_concept_code` | ICD-9 | ICD-9 | **VERIFIED** | HIGH |

### 3.2 Medication Change Dynamics & Clinical Outcomes
| Dataset ID | Source File / Table | Original Field | Canonical Field | Original Type | Canonical Semantic Type | Source Unit | Target Unit | Status | Confidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| `UCI_130_HOSP` | `diabetic_data.csv` | `metformin` | `medication_change_metformin` | `string` | `categorical_ordinal` | Up/Down/Steady/No | dosage direction | **VERIFIED** | HIGH |
| `UCI_130_HOSP` | `diabetic_data.csv` | `insulin` | `medication_change_insulin` | `string` | `categorical_ordinal` | Up/Down/Steady/No | dosage direction | **VERIFIED** | HIGH |
| `UCI_130_HOSP` | `diabetic_data.csv` | `change` | `medication_regimen_change_flag` | `string` | `categorical_binary` | Ch / No | binary flag | **VERIFIED** | HIGH |
| `UCI_130_HOSP` | `diabetic_data.csv` | `readmitted` | `hospital_readmission_30d` | `string` | `categorical_binary` | <30, >30, NO | binary outcome | **VERIFIED** | HIGH |

### 3.3 Target Outpatient Trajectory: SIDIAP (Catalan Primary Care OMOP CDM)
| Dataset ID | Source File / Table | Original Field | Canonical Field | Original Type | Canonical Semantic Type | Source Unit | Target Unit | Status | Confidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| `SIDIAP` | `measurement` | `value_as_number` | `hba1c_longitudinal_value` | `float` | `continuous_numeric` | % or mmol/mol | standardized % | **PARTIALLY_VERIFIED** | HIGH |
| `SIDIAP` | `drug_exposure` | `drug_concept_id` | `pharmacy_dispensation_atc` | `integer` | `standardized_concept` | ATC Code | WHO ATC A10 | **PARTIALLY_VERIFIED** | HIGH |
| `SIDIAP` | `condition_occurrence`| `condition_concept_id`| `complication_diagnosis_code`| `integer` | `standardized_concept` | SNOMED / ICD-10 | ICD-10-CM | **PARTIALLY_VERIFIED** | HIGH |

---

## 4. Verification Evidence & Quality Assurance

All variable mappings are verified by:
* Machine-readable schema registry: [`configs/datasets/schema_registry.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/schema_registry.yaml)
* Canonical mapping registry: [`configs/datasets/canonical_variable_mapping.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/canonical_variable_mapping.yaml)
* Automated validation tests: [`tests/datasets/test_schema_inspection.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/tests/datasets/test_schema_inspection.py)
