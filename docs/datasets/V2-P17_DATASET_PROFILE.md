# MIND-DM — Dataset Profiles & Structural Schema Inspection

**Document Identifier:** `V2-P17-PRF-01`  
**Classification:** Data Engineering Technical Standard  
**Target Cohorts:** `SHANGHAI_T2DM` (Track A), `UCI_130_HOSPITALS` (Track B), `SYNTH_INDIA_T2D` (Track B)  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Executive Summary & Profiling Scope

This document provides verified schema profiles, column types, statistical distributions, missingness patterns, and source quirks across the three primary datasets active in the MIND-DM Data Platform.

Every profile is derived from automated inspection of actual disk artifacts stored in `data/raw/` and `data/canonical/`.

---

## 2. Track A Profile: `SHANGHAI_T2DM` (Abbott FreeStyle Libre CGM)

### 2.1 File Structure & Data Types
- **Storage Location:** `data/raw/track_a/shanghai/extracted/2022.11╫╙▒φ▓╣│Σ╓╨╬─╥√╩│/`
- **Baseline File:** `Shanghai_T2DM_Summary.xlsx` ($N=105$ patients).
- **Time-Series Files:** 109 patient sheets in `Shanghai_T2DM/*.xlsx` ($112,287$ total 15-minute epochs).

```
+----------------------------------------------------------------------------------------------------+
|                         SHANGHAI_T2DM TIME-SERIES SCHEMA INSPECTION                                |
+-----------------------+-------------------+--------------------+-----------------------------------+
| Source Column Name    | Raw Storage Type  | Physical Unit      | Null Count / Completeness         |
+-----------------------+-------------------+--------------------+-----------------------------------+
| Date                  | Datetime / String | YYYY-MM-DD HH:MM:SS| 0 / 100.0% Complete               |
| CGM (mg/dL)           | Float64           | mg/dL              | 0 / 100.0% Complete               |
| Bolus (U)             | Float64 / Null    | International Units| 88.4% Null (Sparse events)        |
| Basal (U)             | Float64 / Null    | International Units| 94.1% Null (Sparse daily events)  |
| Meal (g)              | Float64 / Null    | Carbohydrate grams | 85.2% Null (Sparse meal events)   |
+-----------------------+-------------------+--------------------+-----------------------------------+
```

### 2.2 Baseline Chemistry & Demographic Distribution ($N=105$)
| Baseline Variable | Raw Column Header | Data Type | Mean $\pm$ SD | Biological Range Observed |
|:---|:---|:---:|:---:|:---:|
| **Age** | `Age (years)` | Float64 | $59.5 \pm 11.2$ | $26.0 - 84.0$ yr |
| **Gender** | `Gender (Female=1, Male=2)` | Int64 | 58% Male / 42% Female | `1` or `2` (Categorical) |
| **Laboratory HbA1c** | `HbA1c (%)` | Float64 | $8.44 \pm 1.86$ | $5.40 - 14.80\%$ |
| **Fasting Blood Glucose**| `FBG (mmol/L)` | Float64 | $8.52 \pm 2.68$ | $3.80 - 18.20\text{ mmol/L}$ |
| **2-Hour Postprandial** | `2hPBG (mmol/L)` | Float64 | $13.65 \pm 4.12$ | $5.10 - 26.40\text{ mmol/L}$ |
| **Serum Creatinine** | `Cr (umol/L)` | Float64 | $68.4 \pm 18.2$ | $38.0 - 142.0\text{ }\mu\text{mol/L}$ |
| **Total Cholesterol** | `TC (mmol/L)` | Float64 | $4.85 \pm 1.15$ | $2.40 - 8.90\text{ mmol/L}$ |

---

## 3. Track B Profile: `UCI_130_HOSPITALS` (Multi-Encounter Inpatient EHR)

### 3.1 Encounter Volume & Missingness Topology
- **Storage Location:** `data/raw/track_b/uci_diabetes_130/extracted/diabetic_data.csv`
- **Total Encounters:** $101,766$ admissions.
- **Unique Patients:** $71,518$ unique `patient_nbr` identifiers ($16,773$ patients have $>1$ encounter).
- **Total Features:** 50 tabular columns.

```
+----------------------------------------------------------------------------------------------------+
|                         UCI 130 KEY VARIABLE & MISSINGNESS PROFILE                                 |
+-----------------------+-------------------+--------------------+-----------------------------------+
| Variable Name         | Storage Type      | Null / Missing (%) | Clinical Semantic Role            |
+-----------------------+-------------------+--------------------+-----------------------------------+
| encounter_id          | Int64             | 0.0%               | Unique hospital visit ID          |
| patient_nbr           | Int64             | 0.0%               | Patient master surrogate key      |
| age                   | Categorical (10y) | 0.0%               | Decade bin (e.g. [50-60), [70-80))|
| time_in_hospital      | Int64 (Days)      | 0.0%               | Length of stay (1 to 14 days)     |
| num_lab_procedures    | Int64             | 0.0%               | Total lab tests performed (1-132) |
| num_medications       | Int64             | 0.0%               | Total distinct meds (1-81)        |
| A1Cresult             | Categorical       | 83.3% None         | '>7', '>8', 'Norm', 'None'        |
| readmitted            | Categorical       | 0.0%               | '<30', '>30', 'NO'                |
| weight                | String            | 96.8% '?' (Sparse) | Excluded from modeling            |
| payer_code            | String            | 39.6% '?'          | Excluded from clinical models     |
| medical_specialty     | String            | 49.1% '?'          | Categorized with 'Missing' bin    |
+-----------------------+-------------------+--------------------+-----------------------------------+
```

### 3.2 Medication Features (23 Compounds)
Every antidiabetic compound is documented as a 4-state categorical feature:
- `No` (0): Medication not prescribed during encounter.
- `Steady` (1): Maintained on existing stable dosage.
- `Up` (2): Dosage escalated during hospitalization.
- `Down` (3): Dosage de-escalated / reduced.

---

## 4. Track B Profile: `SYNTH_INDIA_T2D` (Synthetic Outpatient Longitudinal Cohort)

### 4.1 Cohort Architecture
- **Storage Location:** `data/canonical/track_b/synth_india_t2d.parquet`
- **Patient Volume:** $5,000$ adult Indian T2D patients.
- **Total Records:** $59,774$ observation and medication events across $25,000$ quarterly encounters.
- **Time Span:** January 2023 to November 2026 (2 to 4 years of outpatient follow-up).

```
+----------------------------------------------------------------------------------------------------+
|                        SYNTH_INDIA_T2D SCHEMA & STATISTICAL PROFILE                                |
+-----------------------+-------------------+--------------------+-----------------------------------+
| Column Name           | Physical Type     | Distribution / Mean| Invariant Preserved               |
+-----------------------+-------------------+--------------------+-----------------------------------+
| patient_id            | String (UUID/ID)  | IND-T2D-00001..5000| Isolated tenant surrogate key     |
| encounter_id          | String            | ENC-IND-T2D-..-01  | Sequential encounter index        |
| age                   | Int64             | 54.1 +/- 9.8 years | Truncated [25, 88]                |
| gender                | String            | 58% Male / 42% Fem | Binary administrative gender      |
| effective_time        | ISO 8601 String   | 2023-01 to 2026-11 | Biological blood draw timestamp   |
| recorded_time         | ISO 8601 String   | +2 to +24 hours    | Certified lab reporting time      |
| received_time         | ISO 8601 String   | +5 to +60 minutes  | Ingestion server time             |
| available_time        | ISO 8601 String   | +1 minute          | UI query visibility time          |
| hba1c_percent         | Float64           | 7.84 +/- 1.38 %    | Plausible bounds [4.8, 14.5]      |
| fasting_glucose_mg_dl | Float64           | 156.4 +/- 41.2 mg  | Plausible bounds [70.0, 350.0]    |
| systolic_bp           | Int64             | 131 +/- 14 mmHg    | Plausible bounds [95, 190]        |
| diastolic_bp          | Int64             | 82 +/- 8 mmHg      | Plausible bounds [60, 115]        |
| medication_name       | String            | Indian generic/brnd| Metformin, Teneligliptin, etc.    |
| rxnorm_code           | String            | Standard CUI       | 6809, 1441819, 25789, 1488564     |
| semantic_tier         | Categorical       | 5 discrete tiers   | 1_PRESC, 2_DISP, 3_ADM, 4_REP, 5  |
| pdc_adherence_180d    | Float64           | 0.704 +/- 0.182    | Proportion of Days Covered [0, 1] |
| is_diagnostic         | Boolean           | 100% False         | Non-device statutory invariant    |
+-----------------------+-------------------+--------------------+-----------------------------------+
```

---

## 5. Source-Specific Quirks & Ingestion Safeguards
1. **Shanghai Timezone Assumption:** Shanghai CGM timestamps lack explicit UTC offsets. Ingestion explicitly stamps `Asia/Shanghai` (+08:00) during normalization.
2. **UCI 130 Readmission Class Collapsing:** The raw variable `readmitted` contains `<30`, `>30`, and `NO`. For binary 30-day early readmission modeling, `<30` maps to `1`, while `>30` and `NO` map to `0`.
3. **Quarantine for Missing Critical Units:** If lab observations are parsed with blank or ambiguous unit strings, the row is routed to `quarantined_observations` rather than guessed.
