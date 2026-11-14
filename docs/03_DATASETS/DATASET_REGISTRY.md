# MIND-DM Dataset Registry & Acquisition Inventory

This registry provides the authoritative catalog of all clinical research cohorts and observational datasets utilized across the **MIND-DM** (Medication-Aware Longitudinal Diabetes Management) research platform.

---

## 1. Executive Cohort Inventory (100% Coverage)

| Dataset ID | Research Track | Clinical Population | Modality | Distinct Patients | Total Records | Observation Window | Acquisition & Governance |
|---|---|---|---|---|---|---|---|
| **SHANGHAI_T2DM** | Track A | Adult Type 2 Diabetes Mellitus | 15-min Continuous Glucose Monitoring (CGM) | 100 | 112,287 | 2018–2021 (Multi-day sessions) | Figshare / Nature SD (CC BY 4.0) |
| **SHANGHAI_T1DM** | Track A | Type 1 Diabetes Mellitus | 15-min CGM + CSII Insulin | 12 | 15,695 | 2018–2021 (Multi-day sessions) | Figshare / Nature SD (CC BY 4.0) |
| **UCI_130_HOSPITALS** | Track B | Multi-Center Inpatient EHR | Inpatient Encounters & 23 Diabetes Medications | 71,518 | 101,766 encounters (120,054 med events) | 1999–2008 (10-year registry) | UCI Machine Learning Repository (CC BY 4.0) |
| **SYNTH_INDIA_T2D** | Track B | Indian Outpatient Longitudinal Cohort | Outpatient Clinical Follow-up & 5-Tier Medications | 5,000 | 59,774 visits | 2022–2026 (Longitudinal tracking) | MIND-DM Sovereign Synthetic Engine (DPDP Act 2023) |
| **BENCHMARK_RESULTS** | Evaluation | Validation & Benchmark Manifests | Imputation, Recurrent, Calibration, SHAP | 10 Manifests | 10 Evaluation Suites | Frozen Research Benchmarks | Canonical Manifests in `data/manifests/` |

**Total Patients Across Registry:** 76,630 distinct patients  
**Total Clinical Records Processed:** 409,576 records

---

## 2. Track A: Continuous Glucose Monitoring (CGM) Cohorts

### 2.1 Shanghai T2DM (`SHANGHAI_T2DM`)
* **Source Reference:** *Nature Scientific Data* (DOI: `10.1038/s41597-023-02450-0`).
* **Sensor Modality:** Abbott FreeStyle Libre flash glucose monitoring system.
* **Sampling Rate:** 15-minute discrete intervals.
* **Clinical Target:** Adult Type 2 Diabetes follow-up, glycemic variability, and short-term excursion risk.
* **Raw Files:** 109 Excel spreadsheets located at `data/raw/track_a/shanghai/extracted/.../Shanghai_T2DM`.
* **Canonical Storage:** `data/canonical/track_a/shanghai_t2dm/telemetry.parquet` (112,287 rows, 26 harmonized columns).
* **Summary Baseline Metrics:**
  * Mean Glucose: 140.2 mg/dL
  * Time-in-Range (TIR 70–180 mg/dL): **78.7%**
  * Time-above-Range (TAR >180 mg/dL): **18.9%**
  * Time-below-Range (TBR <70 mg/dL): **2.3%**
  * Severe Hypoglycemia (<54 mg/dL): 471 observations flagged.

### 2.2 Shanghai T1DM (`SHANGHAI_T1DM`)
* **Source Reference:** *Nature Scientific Data* (DOI: `10.1038/s41597-023-02450-0`).
* **Sensor Modality:** Abbott FreeStyle Libre CGM paired with Continuous Subcutaneous Insulin Infusion (CSII Novolin R).
* **Sampling Rate:** 15-minute discrete intervals.
* **Canonical Storage:** `data/canonical/track_a/shanghai_t1dm/telemetry.parquet` (15,695 rows, 26 harmonized columns).

---

## 3. Track B: Multi-Encounter EHR & Outpatient Cohorts

### 3.1 Diabetes 130-US Hospitals (`UCI_130_HOSPITALS`)
* **Source Reference:** Strack et al., *BioMed Research International* (DOI: `10.1155/2014/781670`).
* **Population:** 130 hospital facilities across the United States representing diabetic inpatient care.
* **Eligibility Bounds:** Hospital stay between 1 and 14 days, laboratory tests performed, diabetes medications administered.
* **Canonical Encounters:** `data/canonical/track_b/uci_130/encounters.parquet` (101,766 admissions across 71,518 patients).
* **Canonical Medications:** `data/canonical/track_b/uci_130/medications.parquet` (120,054 medication events across 23 tracked compounds).
* **Outcomes Monitored:**
  * Rapid 30-Day Readmission (`readmitted == '<30'`): **11.16%** (11,357 encounters).
  * Late Readmission (`readmitted == '>30'`): **34.93%** (35,545 encounters).
  * No Readmission (`readmitted == 'NO'`): **53.91%** (54,864 encounters).
  * Top Tracked Medications: Insulin (54,383), Glipizide (12,686), Glyburide (10,608), Pioglitazone (7,328), Glimepiride (5,191).

### 3.2 India T2D Longitudinal Cohort (`SYNTH_INDIA_T2D`)
* **Specification:** Outpatient ambulatory follow-up tailored to Indian diabetic demographics and clinical care protocols.
* **Canonical Storage:** `data/canonical/track_b/synth_india_t2d.parquet` (59,774 visits across 5,000 distinct patients).
* **Tracked Variables:**
  * HbA1c trajectory (mean: 8.79%, median: 8.6%)
  * Fasting blood glucose (mean: 154.2 mg/dL)
  * Blood Pressure (mean SBP: 131.4 mmHg, mean DBP: 83.2 mmHg)
  * 5-Tier medication semantic lifecycle
  * Proportion of Days Covered (PDC) 180-day adherence index (mean: 0.70).

---

## 4. Model Benchmarking & Evaluation Manifests

Located in `data/manifests/`, the research platform maintains cryptographic frozen results for all model experiments:

1. `V2-P26_IMPUTATION_BENCHMARK_RESULTS.json`: Missingness reconstruction error benchmarks (KNN, MICE, Mean, Zero).
2. `V2-P27_RECURRENT_BENCHMARK_RESULTS.json`: LSTM and GRU sequence modeling benchmarks.
3. `V2-P28_IRREGULAR_TIME_BENCHMARK_RESULTS.json`: Time-delta decay and irregular sampling adapters.
4. `V2-P29_MEDICATION_FUSION_RESULTS.json`: Multi-modal temporal fusion vs. unimodal baselines.
5. `V2-P30_TUNING_AND_ABLATION_RESULTS.json`: Optuna hyperparameter tuning and ablation studies.
6. `V2-P31_CALIBRATION_RESULTS.json`: Platt scaling and Isotonic regression calibration (Brier score & ECE).
7. `V2-P32_ABSTENTION_RESULTS.json`: Conformal prediction, data sufficiency bounds, and abstention behavior.
8. `V2-P33_ROBUSTNESS_RESULTS.json`: Subgroup fairness across age, gender, and demographic slices.
9. `V2-P34_EXPLAINABILITY_RESULTS.json`: SHAP global feature importances and patient archetypes.
10. `V2-P35_EXTERNAL_VALIDATION_RESULTS.json`: Generalization bounds and clinical false-alert burden.

---

## 5. REST API Access for New Frontend

All 76,630 patients and 409,576 records are queryable via the FastAPI backend:

* `GET /api/v1/datasets`: Overview catalog.
* `GET /api/v1/datasets/stats/global`: Global totals for dashboard headers.
* `GET /api/v1/datasets/{dataset_id}/summary`: Aggregate clinical distributions.
* `GET /api/v1/datasets/{dataset_id}/patients`: Paginated patient search & risk filtering.
* `GET /api/v1/datasets/{dataset_id}/patients/{patient_id}`: Comprehensive patient dossier.
* `GET /api/v1/datasets/{dataset_id}/patients/{patient_id}/cgm`: CGM time-series stream (raw, 1h, 1d).
* `GET /api/v1/datasets/{dataset_id}/patients/{patient_id}/encounters`: All admissions/visits.
* `GET /api/v1/datasets/{dataset_id}/patients/{patient_id}/medications`: Active regimens & medication events.
* `GET /api/v1/datasets/benchmarks/all`: All 10 model benchmark suites.
