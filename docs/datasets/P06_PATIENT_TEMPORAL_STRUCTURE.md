# MIND-DM: Patient Identifier & Temporal Structure Specification
## Document ID: `P06_PATIENT_TEMPORAL_STRUCTURE.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 06 of 54 — Dataset Schema Inspection & Canonical Mapping  
**Document Version:** 1.0.0  
**Status:** Executed & Audited  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Security Standard:** HIPAA De-Identification 45 CFR § 164.514(b) | Zero PHI in Documentation  
**Foundation References:** [P06_SCHEMA_INSPECTION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P06_SCHEMA_INSPECTION.md) | [relationship_registry.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/relationship_registry.yaml)

---

## 1. Patient & Entity Identifier Architecture

To prevent patient re-identification while maintaining longitudinal linkage, entity identifiers are audited across all project datasets:

```mermaid
flowchart LR
    subgraph Shanghai["Shanghai CGM Cohort (Track A)"]
        SP["Summary: Patient Number"] -->|"1:1 Linkage"| SF["Workbook: {patient_id}_{session}_{date}.xlsx"]
    end

    subgraph UCI["UCI Diabetes 130 (Track B Baseline)"]
        UP["patient_nbr (71,518 Unique Patients)"] -->|"1:N Linkage"| UE["encounter_id (101,766 Inpatient Encounters)"]
    end
```

### 1.1 Shanghai Patient Identifier Topology
* **Field Name:** `Patient Number` in summary spreadsheets; filename prefix in timeseries folders.
* **Structural Encoding:** Tripartite composite string: `{Subject_ID}_{Session_Index}_{Date_YYYYMMDD}` (e.g. `1001_0_20210730`).
  * `Subject_ID`: Series `1001` to `1012` for Type 1 Diabetes; series `2000` to `2104` for Type 2 Diabetes.
  * `Session_Index`: Integer `0`, `1`, `2` representing distinct 14-day continuous monitoring periods for the same individual.
  * `Date`: Acquisition start date.
* **Cardinaity:** 1 summary row per participant monitoring workbook.
* **Linkage Constraint:** Shanghai T1D and T2D cohort IDs are disjoint and cannot be joined across diabetes types.

### 1.2 UCI Diabetes 130 Identifier Topology
* **Longitudinal Patient Key:** `patient_nbr` (nominal integer). Identifies the individual across repeat hospital admissions over 10 years.
* **Encounter Event Key:** `encounter_id` (nominal integer). Unique primary key for each hospital admission.
* **Cardinality:**
  * 71,518 unique patients account for 101,766 hospitalizations.
  * 54,711 patients had exactly 1 admission.
  * 16,807 patients had $\ge 2$ repeat hospital admissions (longitudinal readmission trajectories).

---

## 2. Temporal Representation & Resolution

| Dataset & Entity | Temporal Field | Format & Precision | Timezone Support | Temporal Nature | Sampling Interval |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Shanghai CGM Series** | `Date` | ISO 8601 Datetime (`YYYY-MM-DD hh:mm:ss`) | Unspecified (Hospital Local Time, Asia/Shanghai) | Absolute chronological timestamp | **15-Minute Discrete Epochs** |
| **Shanghai Summaries** | Baseline Table | Static enrollment record | N/A | Cross-sectional baseline | Single enrollment observation |
| **UCI `diabetic_data`** | `time_in_hospital` | Integer days (1 to 14) | N/A | Encounter interval duration | Daily aggregate stay |
| **UCI Readmission** | `readmitted` | Categorical window | N/A | Prospective follow-up | 30-day post-discharge window |
| **SIDIAP (OMOP)** | `event_date` | Date (`YYYY-MM-DD`) | Europe/Madrid | Long-term observational EHR | Encounter / Dispensing event |
| **DIAMOND Trial** | Study Week | Study Protocol Week | UTC Normalized | Clinical Trial Epoch | 12-week clinical visits + 5-min CGM |

---

## 3. Temporal Alignment Invariants & Precautions

1. **Sampling Regularity vs Missingness Gaps:**
   * In Shanghai CGM data, rows are expected every 15 minutes. However, periods of sensor detachment, swimming, or sensor expiration result in absent rows or NaN values. Downstream preprocessing (Prompt 06+) must detect these missingness intervals rather than assuming uninterrupted continuity.
2. **Event-Time vs Entry-Time:**
   * In UCI 130, `time_in_hospital` measures total patient stay, but medication change indicators (`Up`, `Down`, `Steady`) reflect aggregate changes made across the entire hospital admission, not exact hourly timestamps.
3. **No Cross-Dataset Time Joining:**
   * Datasets are collected in completely disparate geographies and observation eras (UCI: 1999–2008 in US; Shanghai: 2020–2022 in China). Cross-dataset temporal joining is scientifically invalid and strictly forbidden.
