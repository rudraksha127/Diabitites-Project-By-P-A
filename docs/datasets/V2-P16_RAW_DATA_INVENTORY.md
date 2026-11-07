# MIND-DM — Raw Biomedical Data Inventory

**Document Identifier:** `V2-P16-INV-01`  
**Classification:** Data Platform Physical Inventory  
**Target Root:** `data/raw/` and `data/canonical/`  
**Status:** Approved & Audited  
**Date:** November 2026  

---

## 1. Inventory Summary & Storage Architecture

All raw external biomedical datasets are segregated into Track A (Continuous Telemetry) and Track B (Longitudinal EHR & Encounters) within the `data/raw/` directory. Files are preserved in their original vendor/repository formats with immutable read-only permissions.

```
data/
├── raw/
│   ├── track_a/
│   │   └── shanghai/
│   │       ├── data.zip                               [Original Figshare Archive, 3.4 MB]
│   │       └── extracted/
│   │           └── 2022.11╫╙▒φ▓╣│Σ╓╨╬─╥√╩│/
│   │               ├── Shanghai_T1DM_Summary.xlsx     [12 Patient Clinical Baselines]
│   │               ├── Shanghai_T2DM_Summary.xlsx     [105 Patient Clinical Baselines]
│   │               ├── Shanghai_T1DM/                 [16 Patient Continuous Telemetry Sheets]
│   │               └── Shanghai_T2DM/                 [109 Patient Continuous Telemetry Sheets]
│   └── track_b/
│       └── uci_diabetes_130/
│           ├── dataset_diabetes.zip                   [Original UCI Archive, 3.2 MB]
│           └── extracted/
│               ├── diabetic_data.csv                  [101,766 Inpatient Encounters, 19.2 MB]
│               └── IDS_mapping.csv                    [Categorical Admission/Discharge Code Map]
└── canonical/
    └── track_b/
        └── synth_india_t2d.parquet                    [5,000 Synthetic Outpatient Profiles, 5-Tier Meds]
```

---

## 2. Track A File-by-File Inventory

### 2.1 Shanghai Continuous Glucose Monitoring Cohort
| File Relative Path | Format | File Size | Record / Entity Count | Clinical Description |
|:---|:---:|:---:|:---:|:---|
| `data/raw/track_a/shanghai/data.zip` | ZIP | 3,418,039 B | Archive | Master compressed Figshare distribution. |
| `.../Shanghai_T2DM_Summary.xlsx` | Excel | 38,688 B | 105 rows, 14 cols | Demographic and baseline laboratory panel: Age, Gender, BMI, Fasting Glucose, HbA1c, 2h-PPG, Total Cholesterol, Triglycerides, HDL, LDL, BUN, Creatinine, eGFR. |
| `.../Shanghai_T1DM_Summary.xlsx` | Excel | 16,411 B | 12 rows, 14 cols | Baseline clinical panel for T1D comparison cohort. |
| `.../Shanghai_T2DM/*.xlsx` (109 files) | Excel | ~25–45 KB/file | 112,287 total rows | Individual patient CGM records: Timestamp, Interstitial Glucose (mg/dL), Subcutaneous Insulin Bolus/Basal, Meal Carbohydrate intake. |
| `.../Shanghai_T1DM/*.xlsx` (16 files) | Excel | ~25–40 KB/file | 15,695 total rows | T1D individual patient CGM telemetry series. |

---

## 3. Track B File-by-File Inventory

### 3.1 Diabetes 130-US Hospitals (UCI ML Repository)
| File Relative Path | Format | File Size | Record Count | Clinical Description |
|:---|:---:|:---:|:---:|:---|
| `data/raw/track_b/uci_diabetes_130/dataset_diabetes.zip` | ZIP | 3,170,254 B | Archive | Master compressed archive from UCI repository. |
| `.../extracted/diabetic_data.csv` | CSV | 19,159,383 B | 101,766 rows | 50 features: encounter_id, patient_nbr, race, gender, age, admission_type_id, time_in_hospital, primary ICD-9 diagnosis, 23 antidiabetic medications (Metformin, Glimepiride, Pioglitazone, Rosiglitazone, Insulin, etc.), HbA1c result, and 30-day readmission status. |
| `.../extracted/IDS_mapping.csv` | CSV | 2,547 B | 65 rows | Code dictionary for admission_type_id, discharge_disposition_id, and admission_source_id. |

### 3.2 MIND-DM Synthetic Indian Outpatient Cohort (`SYNTH_INDIA_T2D`)
| File Relative Path | Format | Target Size | Record Count | Clinical Description |
|:---|:---:|:---:|:---:|:---|
| `data/canonical/track_b/synth_india_t2d.parquet` | Parquet | ~8.5 MB | 5,000 patients<br>25,000 encounters | Longitudinal outpatient follow-up profiles modeled over 2–5 years: multi-quarter HbA1c tests, fasting/random glucose, blood pressure, lipid panels, full 5-tier medication event ledger (Prescription, Dispensing, Admin, Self-Report, Ingestion) with Indian generic/brand names. |

---

## 4. Integrity & Access Restrictions
All raw files in `data/raw/` are tracked by SHA-256 manifests and are excluded from Git commits via `.gitignore` to prevent repository bloat and enforce clean data separation.
