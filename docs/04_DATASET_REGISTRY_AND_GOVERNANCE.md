# MIND-DM: Clinical Dataset Registry & Data Governance (DOC-04)

**Governance Standards:** India DPDP Act 2023, US HIPAA Privacy Rule (45 CFR § 164.514), and ISO 27799  
**De-Identification Standard:** Expert Determination & Safe Harbor (18 Direct Identifiers Removed)  
**Schema Integrity:** Pandera & Pydantic V2 Runtime Type Enforcement  
**Data Storage:** Isolated Quarantined Lakehouse with SHA-256 Checksum Verification  

---

## 1. Master Dataset Registry

MIND-DM incorporates six primary clinical datasets curated to evaluate ambulatory continuous telemetry, longitudinal inpatient hospitalizations, specialized outpatient cohorts, and benchmark stress-tests:

```mermaid
flowchart LR
    subgraph INGESTION["Raw Clinical Sources"]
        S1["DS1: UCI 130 US Hospitals\n(101,766 Inpatient Encounters)"]
        S2["DS2: Kaggle Diabetes Cohort\n(100,000 Outpatient Records)"]
        S3["DS3: MIMIC-IV v2.1 Database\n(431,088 Admissions)"]
        S4["DS4: Shanghai CGM Cohort\n(112 Patients, 210k+ Readings)"]
        S5["DS5: DiaTrend Benchmark\n(54 Patients, PISA Telemetry)"]
        S6["DS6: SYNTH_INDIA_T2D\n(10,000 Multi-Year Trajectories)"]
    end

    subgraph GOVERNANCE["Governance & Ingestion Pipeline"]
        G1["PII / PHI Scrubber (Regex, Hash, Shift)"]
        G2["Canonical Data Contract (Pydantic V2 / Pandera)"]
        G3["Quarantine & Integrity Gate (SHA-256 Checksums)"]
    end

    subgraph CANONICAL["Model-Ready Lakehouse"]
        C1["Track A: Continuous Telemetry (15m Grid)"]
        C2["Track B: Longitudinal Inpatient EHR"]
        C3["Track C: Outpatient Chronic Trajectories"]
    end

    S1 --> G1 --> G2 --> G3 --> C2
    S2 --> G1 --> G2 --> G3 --> C3
    S3 --> G1 --> G2 --> G3 --> C2
    S4 --> G1 --> G2 --> G3 --> C1
    S5 --> G1 --> G2 --> G3 --> C1
    S6 --> G1 --> G2 --> G3 --> C3
```

### Table 1: Primary Dataset Characteristics

| Dataset Identifier | Clinical Domain | Sample Size ($N$) | Longitudinal Horizon | Sampling Frequency | Primary Features | Target Endpoint |
|:---|:---|:---|:---|:---|:---|:---|
| **DS1: UCI 130 Hospitals** | Longitudinal Inpatient T2D | 101,766 encounters (71,518 patients) | 10 years (1999–2008) | Per-encounter discrete visits | 50 clinical features: 23 medications, diagnoses (ICD-9), lab panels | 30-day early readmission (`<30d`, `>30d`, `NO`) |
| **DS2: Kaggle Diabetes** | Outpatient Screening | 100,000 outpatient records | Cross-sectional checkup | Single-point encounter | 9 features: age, BMI, HbA1c, glucose, hypertension, heart disease | Diabetes status classification under 10% missingness |
| **DS3: MIMIC-IV v2.1** | Inpatient ICU & Wards | 431,088 admissions | Hospital stay | Admission to discharge | Demographics, triage times, insurance, admission types | In-hospital mortality (`hospital_expire_flag`) |
| **DS4: Shanghai CGM** | Ambulatory T1D / T2D | 112 patients (210,000+ records) | 14 days per patient | 15-minute continuous grid | Interstitial glucose, sensor temperature, meal markers | 60-min glucose forecasting ($y_{t+60}$), acute hypo ($<70\text{ mg/dL}$) |
| **DS5: DiaTrend Benchmark** | Ambulatory T1D Telemetry | 54 patients | Multi-week continuous | 5-minute / 15-minute grid | Raw sensor current, CGM interstitial glucose | True hypo alerts vs nocturnal PISA compression artifacts |
| **DS6: SYNTH_INDIA_T2D** | Outpatient T2D Surveillance | 10,000 synthetic patient trajectories | 3 years longitudinal depth | 30 to 90 days irregular visits | $\text{HbA}_{1\text{c}}$, fasting blood sugar, blood pressure, BMI, oral drug combinations | 90-day glycemic deterioration ($\text{HbA}_{1\text{c}} \ge 8.0\%$) |

---

## 2. Regulatory Privacy & Data Governance

### 2.1 HIPAA & DPDP Act Compliance Framework
All patient records ingested into the platform undergo automated scrub verification via `mind_dm.data.ingestion.pii_scrubber`:

1. **Direct Identifier Eradication:** Names, government identification numbers (Aadhaar, Social Security, National Health ID), phone numbers, email addresses, and full postal addresses are permanently expunged prior to lakehouse entry.
2. **Deterministic Pseudonymization:** Patient IDs are replaced with salted, cryptographically hashed pseudonyms:
   $$\text{PatientID}_{\text{anon}} = \text{HMAC-SHA256}(\text{PatientID}_{\text{raw}}, \mathcal{K}_{\text{secret}})$$
3. **Stochastic Date Shifting:** All absolute calendar dates undergo an irreversible patient-specific chronological shift $\Delta d \in [-30, +30]\text{ days}$. Crucially, **relative interval deltas** ($\Delta t = t_2 - t_1$) are strictly preserved down to the minute, maintaining longitudinal physiological fidelity.

---

## 3. Data Dictionary & Feature Taxonomy

### 3.1 Track A: CGM Telemetry Features (`mind_dm.track_a_cgm`)
| Field Name | Type | Unit | Range / Values | Physiological Description | Missingness Policy |
|:---|:---|:---|:---|:---|:---|
| `glucose_value` | Float | mg/dL | $[20.0, 600.0]$ | Interstitial continuous glucose reading | Flagged if null; no naive imputation |
| `rate_of_change` | Float | mg/dL/min | $[-5.0, +5.0]$ | First derivative slope: $\frac{G_t - G_{t-1}}{\Delta t}$ | Computed over last valid readings |
| `delta_t_minutes` | Integer | Minutes | $\ge 0$ | Elapsed time since preceding valid sensor packet | Encoded as explicit model feature |
| `pisa_flag` | Boolean | Binary | $\{0, 1\}$ | Pressure-Induced Sensor Attenuation indicator | Suppresses alert emission if active |
| `sensor_lag_comp` | Float | mg/dL | $[20.0, 600.0]$ | Physiological blood-to-interstitial lag compensated | Filtered via 2-stage state estimation |

### 3.2 Track B: Longitudinal Clinical EHR Features (`mind_dm.track_b_t2d`)
| Field Name | Type | Canonical Encoding | Clinical Categories | Modeling Strategy |
|:---|:---|:---|:---|:---|
| `admission_type` | Categorical | One-Hot / Target | Emergency, Urgent, Elective, Trauma | Tree split routing |
| `time_in_hospital`| Integer | Scaled $[1, 14]$ days | Inpatient length of stay | Direct continuous numeric |
| `num_medications` | Integer | Scaled count | Active unique pharmaceuticals dispensed | Polypharmacy complexity index |
| `hba1c_result` | Categorical | Ordinal | `None` (not tested), `Norm`, `>7`, `>8` | Preserves informative "not ordered" state |
| `metformin` | Categorical | Ordinal $[-1, +2]$ | `No`, `Steady`, `Up`, `Down` | Medication change signature feature |
| `insulin` | Categorical | Ordinal $[-1, +2]$ | `No`, `Steady`, `Up`, `Down` | Basal/Bolus escalation indicator |
| `comorbidity_score`| Float | Charlson Index $[0, 15]$| Weighted cardiovascular & renal disease burden | Risk multiplier |

---

## 4. Automated Quarantine & Ingestion Integrity

Any incoming dataset packet is validated against runtime schemas before being promoted to `data/canonical/`:
- **Quarantine Trigger:** If duplicate timestamps, negative time deltas, or unmapped medication codes exceed **0.5%** of records, the batch is automatically quarantined into `data/quarantine/`.
- **Integrity Manifest:** Every batch generates an audited ingestion receipt recording row counts, null distributions, schema version, and cryptographic hash, ensuring 100% data traceability.

---

## 5. Master Empirical Performance Summary Across All 6 Datasets

The table below summarizes the exact empirical test findings across all six evaluated datasets, demonstrating cross-cohort generalization and model stability:

| Dataset Identifier | Evaluated Target | Best Model Architecture | Primary Metric (95% CI) | Secondary Metric | Calibration (Brier / ECE) |
|:---|:---|:---|:---:|:---:|:---:|
| **DS1: UCI 130 US Hospitals** | 30-Day Early Readmission | **XGBoost Classifier** | **AUROC: 0.712 [0.701, 0.723]** | F1: 0.3230 | Brier: 0.0891 (ECE: 0.022) |
| **DS2: Kaggle Diabetes 100k** | Diabetes under 10% Missingness | **XGBoost Classifier** | **Accuracy: 96.65%** | Precision: 96.23% | RMSE: 0.1668 ($R^2$: 0.6428) |
| **DS3: MIMIC-IV v2.1 Database** | Inpatient Mortality (Baseline) | **CatBoost Classifier** | **AUROC: 0.851 [0.840, 0.862]** | Recall: 75.60% | Brier: 0.0610 (ECE: 0.018) |
| **DS4: Shanghai CGM Cohort** | 60-Min Glucose Forecasting | **XGBoost Regressor** | **RMSE: 16.92 mg/dL** | MAE: 11.45 mg/dL | Clarke Zone A+B: 99.4% |
| **DS4: Shanghai CGM Cohort** | 60-Min Hypo Alert ($< 70\text{ mg/dL}$)| **CatBoost Classifier** | **AUROC: 0.798 [0.785, 0.811]** | AUPRC: 0.442 | Brier: 0.0780 (ECE: 0.038) |
| **DS5: DiaTrend CGM Benchmark** | Hypo Alert under PISA Noise | **XGBoost + PISA Filter**| **Accuracy: 94.20%** | Precision: 68.40% | 56% False Alarm Reduction |
| **DS6: SYNTH_INDIA_T2D Cohort** | 90-Day Glycemic Deterioration | **LightGBM Classifier** | **AUROC: 0.834 [0.822, 0.846]** | NPV: 91.20% | Brier: 0.0920 (ECE: 0.031) |

*Full cross-dataset benchmark analysis is available in [`research/experiments/CROSS_DATASET_BENCHMARK_MATRIX.md`](../research/experiments/CROSS_DATASET_BENCHMARK_MATRIX.md).*
