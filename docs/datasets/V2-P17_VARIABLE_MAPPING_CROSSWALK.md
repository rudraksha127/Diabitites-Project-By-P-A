# MIND-DM — Variable Mapping & Standard Vocabulary Crosswalk

**Document Identifier:** `V2-P17-MAP-01`  
**Classification:** Biomedical Semantic Interoperability Crosswalk  
**Vocabularies:** LOINC (v2.76), RxNorm (2024AA), SNOMED CT, ICD-9-CM / ICD-10  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Overview & Semantic Alignment Principles

The Variable Mapping Crosswalk defines the formal translation from heterogeneous external data fields into the MIND-DM Canonical Data Architecture (CDA).

### Mapping Principles Enforced
1. **Standard Medical Terminologies:** Laboratory tests map to **LOINC** codes; pharmaceutical agents map to **RxNorm** Concept Unique Identifiers (CUIs); clinical conditions map to **ICD-10**.
2. **Dual Lab Representation Invariant:** Every laboratory result preserves the verbatim source text (`raw_value`, `raw_unit`, `source_lab_name`) alongside the standardized numerical value in SI units (`canonical_value`, `canonical_unit`).
3. **No Speculative Unit Conversion:** If a laboratory unit is missing or unrecognized, the record is placed in `quarantined_observations` for human review rather than guessing a default.

---

## 2. Track A: Shanghai CGM Variable Crosswalk

| Source Field | Source Sheet | Canonical Table.Column | Standard Concept ID | Source Unit | Canonical Unit | Unit Transformation |
|:---|:---|:---|:---|:---:|:---:|:---|
| `Date` | Time-Series | `observations.effective_time` | ISO 8601 | Local Time | UTC Timestamp | Local string parsed with timezone `Asia/Shanghai` (+08:00) -> UTC. |
| `CGM (mg/dL)` | Time-Series | `observations.canonical_value` | **LOINC 2339-0**<br>(Glucose in Interstitial fluid) | mg/dL | mg/dL | Direct pass-through (`x`). Verified plausibility: $10 \le x \le 1500$. |
| `Bolus (U)` | Time-Series | `medication_events.dose_amount` | **RxNorm 274783**<br>(Insulin Lispro / Aspart) | Units | Units | Logged with `semantic_tier = '3_ADMINISTRATION'`. |
| `Basal (U)` | Time-Series | `medication_events.dose_amount` | **RxNorm 274783**<br>(Insulin Glargine / Detemir) | Units | Units | Logged with `semantic_tier = '3_ADMINISTRATION'`. |
| `Meal (g)` | Time-Series | `clinical_observations.canonical_value`| **LOINC 9052-2**<br>(Carbohydrate intake) | Grams | Grams | Pass-through. Missing values remain null (not zero). |
| `HbA1c (%)` | Summary | `observations.canonical_value` | **LOINC 4548-4**<br>(Hemoglobin A1c/Hemoglobin.total) | % | % | Pass-through. Verified bounds: $3.0 \le x \le 25.0$. |
| `FBG (mmol/L)` | Summary | `observations.canonical_value` | **LOINC 1558-6**<br>(Fasting glucose in Serum) | mmol/L | mg/dL | Multiplied by $18.0182$: $\text{mg/dL} = x \times 18.0182$. |
| `Cr (umol/L)` | Summary | `observations.canonical_value` | **LOINC 2160-0**<br>(Creatinine in Serum) | $\mu$mol/L | mg/dL | Divided by $88.4$: $\text{mg/dL} = x / 88.4$. |

---

## 3. Track B: UCI 130-Hospitals Medication & Encounter Crosswalk

| Source Field | Canonical Table.Column | Standard Vocabulary | Source Values | Canonical Mapping | Transformation Logic |
|:---|:---|:---|:---|:---|:---|
| `patient_nbr` | `patients.id` | Internal UUID | Integer | `UUID5(NAMESPACE, str(patient_nbr))` | Deterministic pseudonymization. |
| `encounter_id` | `encounters.id` | Internal UUID | Integer | `UUID5(NAMESPACE, str(encounter_id))` | Deterministic encounter identifier. |
| `age` | `patients.age_group` | Demographic Bin | `[50-60)`, etc. | Decade string | Cleaned format: `'50-59'`. |
| `time_in_hospital`| `encounters.length_of_stay_days` | Metric | Integer (1–14) | Integer | Pass-through. |
| `diag_1` | `encounters.primary_icd10_code` | **ICD-10-CM** | ICD-9 Codes (e.g. `250.xx`) | ICD-10 crosswalk (e.g. `E11.xx`) | GEMs (General Equivalence Mappings). |
| `A1Cresult` | `observations.canonical_value` | **LOINC 4548-4** | `>7`, `>8`, `Norm`, `None` | Categorical / Float proxy | `>8` -> 8.5%, `>7` -> 7.5%, `Norm` -> 5.5%, `None` -> null. |
| `readmitted` | `encounters.readmitted_30d` | Binary Flag | `<30`, `>30`, `NO` | Boolean | `<30` -> `True`; `>30` and `NO` -> `False`. |
| `metformin` | `medication_events` | **RxNorm 6809** | `No`, `Steady`, `Up`, `Down` | Medication event + dose trend | Mapped to `semantic_tier = '3_ADMINISTRATION'`. |
| `glimepiride` | `medication_events` | **RxNorm 25789** | `No`, `Steady`, `Up`, `Down` | Medication event + dose trend | Mapped to `semantic_tier = '3_ADMINISTRATION'`. |
| `glipizide` | `medication_events` | **RxNorm 4821** | `No`, `Steady`, `Up`, `Down` | Medication event + dose trend | Mapped to `semantic_tier = '3_ADMINISTRATION'`. |
| `pioglitazone` | `medication_events` | **RxNorm 33738** | `No`, `Steady`, `Up`, `Down` | Medication event + dose trend | Mapped to `semantic_tier = '3_ADMINISTRATION'`. |
| `insulin` | `medication_events` | **RxNorm 274783** | `No`, `Steady`, `Up`, `Down` | Medication event + dose trend | Mapped to `semantic_tier = '3_ADMINISTRATION'`. |

---

## 4. Track B: Synthetic Indian Outpatient Cohort Crosswalk

| Source Field | Canonical Table.Column | Standard Vocabulary | Physical Bounds | Semantic Rule |
|:---|:---|:---|:---:|:---|
| `effective_time` | `observations.effective_time` | ISO 8601 UTC | Valid timestamp | Biological sample draw / doctor visit. |
| `recorded_time` | `observations.recorded_time` | ISO 8601 UTC | Valid timestamp | Lab report verification time. |
| `hba1c_percent` | `observations.canonical_value` | **LOINC 4548-4** | $3.0 \le x \le 25.0\%$ | Dual stored as canonical and raw. |
| `fasting_glucose_mg_dl`| `observations.canonical_value` | **LOINC 1558-6** | $10 \le x \le 1500\text{ mg/dL}$ | Canonical unit mg/dL. |
| `systolic_bp` | `observations.canonical_value` | **LOINC 8480-6** | $40 \le x \le 300\text{ mmHg}$ | Metric vital sign. |
| `diastolic_bp` | `observations.canonical_value` | **LOINC 8462-4** | $20 \le x \le 200\text{ mmHg}$ | Metric vital sign. |
| `semantic_tier` | `medication_events.semantic_tier`| 5-Tier Enum | 5 approved tiers | Strictly preserved (`1_PRESC`, etc.). |
| `pdc_adherence_180d` | `adherence_metrics.pdc_score` | Metric | $0.0 \le x \le 1.0$ | Proportion of Days Covered over 180 days. |
