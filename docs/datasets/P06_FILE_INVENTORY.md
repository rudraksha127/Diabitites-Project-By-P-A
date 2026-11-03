# MIND-DM: Comprehensive Dataset File & Directory Inventory
## Document ID: `P06_FILE_INVENTORY.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 06 of 54 — Dataset Schema Inspection & Canonical Mapping  
**Document Version:** 1.0.0  
**Status:** Executed & Verified Audit Dossier  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P05_ACQUISITION_REPORT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P05_ACQUISITION_REPORT.md) | [P05_RAW_DATA_POLICY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P05_RAW_DATA_POLICY.md)  
**Companion Config:** [file_inventory.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/file_inventory.yaml)

---

## 1. Executive Summary

This inventory establishes the complete physical and logical file accounting for the MIND-DM project. All files residing in `data/raw/` have been audited using automated, read-only inspection tooling ([`scripts/datasets/inspect_dataset_schema.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/scripts/datasets/inspect_dataset_schema.py)).

```
+----------------------------------------------------------------------------------------------------+
|                                    PHYSICAL FILE INVENTORY SUMMARY                                 |
+----------------------------------------------------------------------------------------------------+
|  Total Files in data/raw/:         134 files                                                       |
|  Total Extracted Research Files:   132 files (130 Track A CGM files; 2 Track B tabular files)      |
|  Compressed Archives:             2 files (data.zip, dataset_diabetes.zip)                         |
|  Formats Present:                 101 XLS (.xls), 29 XLSX (.xlsx), 2 CSV (.csv), 2 ZIP (.zip)      |
|  Total Extracted Uncompressed:    32,053,859 bytes (~32.05 MB)                                     |
|  Total Acquired Compressed:       6,588,293 bytes (~6.59 MB)                                       |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. Directory Tree Hierarchy

```
data/
├── acquisition_logs/
│   ├── .gitkeep                                         <- Tracked in Git
│   └── acquisition.log                                  <- Local audit log (ignored)
├── manifests/
│   └── .gitkeep                                         <- Schema manifest anchor
├── raw/                                                 <- IMMUTABLE RAW STORE (Read-Only)
│   ├── track_a/
│   │   ├── shanghai/
│   │   │   ├── data.zip                                 <- Original Figshare archive (3,418,039 B)
│   │   │   └── extracted/
│   │   │       └── 2022.11.../
│   │   │           ├── Shanghai_T1DM/                   <- 19 patient CGM workbooks
│   │   │           │   ├── 1001_0_20210730.xlsx
│   │   │           │   ├── 1002_0_20210504.xls
│   │   │           │   └── ... (17 more files)
│   │   │           ├── Shanghai_T1DM_Summary.xlsx       <- Baseline lab & clinical profile (16,411 B)
│   │   │           ├── Shanghai_T2DM/                   <- 109 patient CGM workbooks
│   │   │           │   ├── 2000_0_20201230.xlsx
│   │   │           │   ├── 2001_0_20201102.xlsx
│   │   │           │   └── ... (107 more files)
│   │   │           └── Shanghai_T2DM_Summary.xlsx       <- Baseline lab & clinical profile (38,688 B)
│   │   ├── diatrend/                                    <- Reserved for credentialed PhysioNet data
│   │   └── hupa_ucm/                                    <- Reserved for selective Mendeley API pull
│   └── track_b/
│       ├── uci_diabetes_130/
│       │   ├── dataset_diabetes.zip                     <- Original UCI archive (3,170,254 B)
│       │   └── extracted/
│       │       ├── diabetic_data.csv                    <- 101,766 inpatient encounters (19,159,383 B)
│       │       └── IDS_mapping.csv                      <- Clinical mapping dictionary (2,547 B)
│       ├── sidiap/                                      <- Reserved for institutional CEIC transfer
│       └── diamond/                                     <- Reserved for Vivli clinical trial transfer
└── processed/
    └── .gitkeep                                         <- Reserved for Prompt 06+ clean parquet store
```

---

## 3. Physical Storage & Format Inventory

### 3.1 Track A: Shanghai Continuous Glucose Monitoring Cohort
* **Storage Location:** `data/raw/track_a/shanghai/extracted/`
* **Distribution Archive:** `data.zip` (3,418,039 bytes, SHA-256: `5ea3d97d189edc38de69a73ab5a7b653085c5cda4691b2eabe2a474295e0d05e`).
* **Sub-Directory `Shanghai_T1DM/`:**
  * Total files: 19 files.
  * Formats: 7 `.xlsx` (OpenXML), 12 `.xls` (BIFF8 legacy Excel).
  * Cohort participants: 12 Type 1 Diabetes individuals (several patients have repeat monitoring sessions, e.g. `1002_0`, `1002_1`, `1002_2`).
  * Total uncompressed size: $\sim 3.4\text{ MB}$.
* **Sub-Directory `Shanghai_T2DM/`:**
  * Total files: 109 files.
  * Formats: 20 `.xlsx`, 89 `.xls`.
  * Cohort participants: 105 Type 2 Diabetes individuals.
  * Total uncompressed size: $\sim 9.4\text{ MB}$.
* **Summary Tables:**
  * `Shanghai_T1DM_Summary.xlsx`: 16,411 bytes; 33 columns; 12 patient rows.
  * `Shanghai_T2DM_Summary.xlsx`: 38,688 bytes; 33 columns; 105 patient rows.

### 3.2 Track B Baseline: UCI Diabetes 130-US Hospitals
* **Storage Location:** `data/raw/track_b/uci_diabetes_130/extracted/`
* **Distribution Archive:** `dataset_diabetes.zip` (3,170,254 bytes, SHA-256: `f82ac129da2ddd2299391ff6fbae3a6a58b3edcf59ac9d7bd480c00fe453112a`).
* **File 1:** `diabetic_data.csv`:
  * Size: 19,159,383 bytes (~19.16 MB).
  * Format: Standard comma-separated values (CSV), UTF-8 encoding.
  * Records: 1 header row + 101,766 clinical encounter rows.
  * Dimensions: 50 columns.
  * Unique Patients: 71,518 distinct patients (`patient_nbr`).
* **File 2:** `IDS_mapping.csv`:
  * Size: 2,547 bytes.
  * Format: CSV lookup dictionary structured in 3 concatenated sections:
    * Section 1: `admission_type_id,description` (8 rows)
    * Section 2: `discharge_disposition_id,description` (30 rows)
    * Section 3: `admission_source_id,description` (26 rows)

---

## 4. Documented Remote Catalogs (Non-Acquired)

| Dataset | Tier | Catalog Verification | Discovered Size | Planned Format | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`HUPA_UCM`** | Cat. A (Selective) | Mendeley REST API (`3hbcscwz44`) | 5,697 files, 391.95 MB | CSV | Multimodal FreeStyle Libre 2 + Fitbit Ionic telemetry |
| **`DIATREND`** | Cat. B (Credentialed) | PhysioNet v1.0.0 | 54 subjects, ~27,000 days | CSV, JSON | Dexcom G6 CGM + Empatica E4 physiological telemetry |
| **`MIMIC_IV`** | Cat. B (Credentialed) | PhysioNet v2.2 | ~50,000 admissions | CSV.GZ, Parquet | ICU eMAR insulin infusions, bedside blood glucose, and labs |
| **`SIDIAP`** | Cat. C (Institutional) | Catalan Primary Care / IDIAPJGol | ~400,000 trajectories | OMOP CDM | 15-year longitudinal EHR with serial HbA1c and pharmacy ATC |
| **`DIAMOND`** | Cat. C (Institutional) | Vivli / dbGaP | 158 MDI subjects | SAS7BDAT, CSV | Multi-center randomized clinical trial (serial HbA1c + CGM) |
