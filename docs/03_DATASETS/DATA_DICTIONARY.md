# MIND-DM Comprehensive Data Dictionary

This document defines the schema, data types, physical units, LOINC/SNOMED-CT standardized ontologies, biological sanity bounds, and missingness representations across all MIND-DM dataset tables.

---

## 1. Track A: Continuous Glucose Monitoring (CGM) Telemetry

Applies to `data/canonical/track_a/shanghai_t2dm/telemetry.parquet` and `shanghai_t1dm/telemetry.parquet`.

| Column Name | Data Type | Canonical Unit | LOINC / Ontology | Biological Bounds | Missingness Token | Description |
|---|---|---|---|---|---|---|
| `event_id` | `String` | — | UUIDv4 / Canonical | — | NOT NULL | Unique deterministic event identifier (`EVT-SHA-...`). |
| `patient_key` | `String` | — | Pseudonymized UHID | — | NOT NULL | Patient cohort identifier (`MIND-PAT-SHA-...`). |
| `source_dataset_id` | `String` | — | Enumeration | — | NOT NULL | `SHANGHAI_T2DM` or `SHANGHAI_T1DM`. |
| `event_type` | `String` | — | FHIR Observation | — | NOT NULL | `CGM_MEASUREMENT`. |
| `event_time` | `Datetime[μs]` | UTC / Local | ISO 8601 | 2018–2026 | NOT NULL | Physical biological timestamp of the glucose reading. |
| `recorded_time` | `Datetime[μs]` | UTC / Local | ISO 8601 | 2018–2026 | NOT NULL | Timestamp when sensor controller registered observation. |
| `timestamp_precision`| `String` | — | ISO 8601 Precision | — | NOT NULL | `MINUTE` (15-minute epoch). |
| `timezone_information`| `String` | — | IANA Timezone | — | NOT NULL | `Asia/Shanghai` / `UTC+08:00`. |
| `event_source` | `String` | — | Provenance Code | — | NOT NULL | `ABBOTT_FREESTYLE_LIBRE`. |
| `source_record_reference`| `String` | — | Origin File Ref | — | NOT NULL | Pointer to source raw Excel workbook and row index. |
| `original_glucose_value`| `Float64` | `mmol/L` or `mg/dL` | Source Sensor Native | 0.5 – 83.3 | NULL | Raw recorded glucose value from sensor. |
| `original_glucose_unit` | `String` | — | UCUM (`mg/dL` / `mmol/L`)| — | NULL | Original sensor measurement unit. |
| `glucose_canonical_value`| `Float64`| `mg/dL` | LOINC `2339-0` | **10.0 – 1500.0 mg/dL** | NOT NULL | Harmonized standardized glucose concentration. |
| `glucose_canonical_unit` | `String` | — | UCUM `mg/dL` | — | NOT NULL | Fixed canonical unit `mg/dL`. |
| `conversion_applied` | `String` | — | Provenance Tag | — | NOT NULL | `NONE` or `MMOL_L_TO_MG_DL_X_18_0182`. |
| `source_sampling_interval_min` | `Float64` | `minutes` | Interval Metric | 1.0 – 60.0 | NOT NULL | `15.0` minutes. |
| `rate_of_change` | `Float64` | `mg/dL/min` | First Derivative | -15.0 – +15.0 | NULL | Calculated slope over adjacent sampling intervals. |
| `is_pisa_artefact` | `Boolean` | — | Quality Flag | True / False | NOT NULL | Sensor pressure-induced attenuation flag. |
| `is_warmup_period` | `Boolean` | — | Quality Flag | True / False | NOT NULL | Sensor break-in period indicator (<12 hours from start). |
| `quality_tier` | `String` | — | Clinical Quality Tier | — | NOT NULL | `GOLD` (verified), `SILVER` (standard), `BRONZE` (imputed). |
| `data_quality_status`| `String` | — | Validation Flag | — | NOT NULL | `PASSED_CANONICAL_GATES` or `QUARANTINED`. |
| `provenance_type` | `String` | — | Provenance Class | — | NOT NULL | `OBSERVED`, `DERIVED`, or `SYNTHETIC`. |

---

## 2. Track B: Multi-Encounter EHR (UCI 130 Hospitals)

Applies to `data/canonical/track_b/uci_130/encounters.parquet`.

| Column Name | Data Type | Canonical Unit | Coding System | Biological Bounds | Missingness Token | Description |
|---|---|---|---|---|---|---|
| `encounter_id` | `String` | — | Unique Inpatient ID | — | NOT NULL | Admission episode identifier (`ENC-UCI-...`). |
| `patient_key` | `String` | — | Unique Patient MRN | — | NOT NULL | De-identified patient identifier (`MIND-PAT-UCI-...`). |
| `event_type` | `String` | — | Encounter Class | — | NOT NULL | `INPATIENT_HOSPITALIZATION`. |
| `admit_time` | `Datetime[μs]` | Date | ISO 8601 | 1999–2008 | NOT NULL | Hospital admission timestamp. |
| `discharge_time` | `Datetime[μs]` | Date | ISO 8601 | 1999–2008 | NOT NULL | Hospital discharge timestamp. |
| `length_of_stay_days` | `Float64` | `days` | Stay Duration | **1.0 – 14.0 days** | NOT NULL | Inpatient length of stay. |
| `admission_type_id` | `Int64` | — | CMS Form 1450 | 1 – 8 | NOT NULL | 1: Emergency, 2: Urgent, 3: Elective, 4: Newborn, 7: Trauma. |
| `discharge_disposition_id`| `Int64` | — | CMS Discharge Codes | 1 – 30 | NOT NULL | 1: Discharged to home, 11: Expired, 13: Hospice, etc. |
| `race` | `String` | — | OMB Race Categories | — | `?` / `nan` | Caucasian, AfricanAmerican, Asian, Hispanic, Other. |
| `gender` | `String` | — | Administrative Sex | — | NOT NULL | Female, Male, Unknown/Invalid. |
| `age_bracket` | `String` | — | 10-Year Decades | — | NOT NULL | `[0-10)`, `[10-20)`, ..., `[90-100)`. |
| `num_lab_procedures` | `Int64` | Count | Laboratory Metric | 1 – 150 | NOT NULL | Number of lab tests performed during encounter. |
| `num_procedures` | `Int64` | Count | Procedure Metric | 0 – 10 | NOT NULL | Non-lab surgical or diagnostic procedures performed. |
| `num_medications` | `Int64` | Count | Pharmacy Metric | 1 – 100 | NOT NULL | Distinct medication administrations during encounter. |
| `diag_1` | `String` | — | ICD-9-CM | — | `?` | Primary admitting diagnosis code (e.g. 250.xx for Diabetes). |
| `diag_2` | `String` | — | ICD-9-CM | — | `?` | Secondary comorbidity diagnosis code. |
| `diag_3` | `String` | — | ICD-9-CM | — | `?` | Additional secondary diagnosis code. |
| `number_diagnoses` | `Int64` | Count | Diagnosis Count | 1 – 16 | NOT NULL | Total diagnoses documented. |
| `max_glu_serum` | `String` | `mg/dL` | LOINC `2345-7` | — | `None` / `nan` | `>200`, `>300`, `Norm`, or `None` if unmeasured. |
| `a1c_result` | `String` | `%` | LOINC `4548-4` | — | `None` / `nan` | `>7`, `>8`, `Norm`, or `None` if unmeasured. |
| `diabetes_med` | `String` | — | Binary Medication Flag| — | NOT NULL | `Yes` or `No` (whether any diabetes med was prescribed). |
| `change` | `String` | — | Regimen Change Flag | — | NOT NULL | `Ch` (change in dosage/med) or `No` (regimen maintained). |
| `readmitted` | `String` | — | Readmission Outcome | — | NOT NULL | `<30` (rapid 30d), `>30` (late), `NO` (no readmission). |
| `readmission_30d_binary` | `Int64` | — | Binary Model Target | 0 or 1 | NOT NULL | `1` if readmitted within 30 days, else `0`. |

---

## 3. Track B: Medication Ingestion & Semantics

Applies to `data/canonical/track_b/uci_130/medications.parquet`.

| Column Name | Data Type | Vocabulary | Description |
|---|---|---|---|
| `event_id` | `String` | UUIDv4 | Unique medication administration event (`EVT-MED-...`). |
| `encounter_id` | `String` | Enc Ref | Associated hospital stay. |
| `patient_key` | `String` | Patient Ref | De-identified patient identifier. |
| `medication_concept`| `String` | RxNorm / Generic | One of 23 tracked diabetes compounds (e.g. `metformin`, `glipizide`, `insulin`). |
| `active_ingredient` | `String` | WHO ATC chemical | Canonical chemical compound. |
| `regimen_status` | `String` | Regimen State | `Active`, `Discontinued`, or `Tapering`. |
| `change_type` | `String` | Dosage Change | `No`, `Steady`, `Up` (dose increase), `Down` (dose decrease). |
| `event_time` | `Datetime[μs]` | ISO 8601 | Administration or order timestamp. |
| `provenance_type` | `String` | Provenance Level | `OBSERVED_ADMINISTRATION` (Tier 3). |

---

## 4. Track B: Indian Outpatient Longitudinal Cohort

Applies to `data/canonical/track_b/synth_india_t2d.parquet`.

| Field Name | Data Type | Units / Range | Ontology Code | Description |
|---|---|---|---|---|
| `tenant_id` | `String` | Slug | Health System ID | e.g. `org-apollo-delhi`, `org-max-gurgaon`. |
| `patient_id` | `String` | ID | ABHA / UHID Pseudo | Unique outpatient ID (`IND-T2D-...`). |
| `encounter_id` | `String` | ID | Visit Ref | Scheduled clinical consultation identifier. |
| `age` | `Int64` | 25 – 85 years | SNOMED `424144002` | Patient chronological age. |
| `gender` | `String` | `MALE` / `FEMALE` | Administrative Gender | Biological sex. |
| `effective_time` | `String` | ISO 8601 | Decoupled Tier 1 | Physical timestamp of consultation / lab draw. |
| `recorded_time` | `String` | ISO 8601 | Decoupled Tier 2 | EHR entry time. |
| `received_time` | `String` | ISO 8601 | Decoupled Tier 3 | Cloud platform arrival time. |
| `available_time` | `String` | ISO 8601 | Decoupled Tier 4 | Feature store indexing / inference readiness time. |
| `hba1c_percent` | `Float64` | % (4.0 – 16.0) | LOINC `4548-4` | Glycated hemoglobin laboratory assay. |
| `fasting_glucose_mg_dl` | `Float64` | mg/dL (50 – 500) | LOINC `1558-6` | Fasting Plasma Glucose (FPG). |
| `systolic_bp` | `Int64` | mmHg (70 – 250) | LOINC `8480-6` | Systolic Blood Pressure. |
| `diastolic_bp` | `Int64` | mmHg (40 – 150) | LOINC `8462-4` | Diastolic Blood Pressure. |
| `medication_name` | `String` | PMBJP / Brand | Generic/Brand name | Metformin, Teneligliptin, Dapagliflozin, Glimepiride, etc. |
| `rxnorm_code` | `String` | RxNorm CUI | RxNorm Standard | Authoritative compound concept code. |
| `semantic_tier` | `String` | Tier 1 to 5 | 5-Tier Semantic Model | Prescribed, Dispensed, Administered, Self-Reported, Ingested. |
| `pdc_adherence_180d` | `Float64` | 0.00 – 1.00 index | PDC Adherence Index | Proportion of Days Covered over 180-day lookback window. |
| `is_diagnostic` | `Boolean` | Fixed `False` | FDA 520(o) / CDSCO | Statutory Non-Device CDS assertion. |
