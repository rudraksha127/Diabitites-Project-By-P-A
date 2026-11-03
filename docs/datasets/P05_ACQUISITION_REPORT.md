# MIND-DM: Dataset Acquisition Execution Report
## Document ID: `P05_ACQUISITION_REPORT.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 05 of 54 — Dataset Acquisition & Integrity Verification  
**Document Version:** 1.0.0  
**Status:** Executed & Verified Audit Dossier  
**Execution Timestamp:** 2026-11-03T14:55:00Z  
**Executing Engineer:** Senior Biomedical Data Engineer & MLOps Architect  
**Foundation References:** [P05_ACQUISITION_PLAN.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P05_ACQUISITION_PLAN.md) | [acquisition_manifest.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/acquisition_manifest.yaml) | [acquisition_status.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/acquisition_status.yaml)

---

## 1. Executive Summary

During Prompt 05 execution, automated streaming ingestion pipelines were initialized and executed for approved Category A open-access datasets. Download integrity was confirmed via cryptographic hash verification (SHA-256 and MD5) against verified institutional endpoints. Archives were extracted into isolated subdirectories under `data/raw/` using safe extraction routines enforcing strict ZipSlip path traversal rejection.

```
+---------------------------------------------------------------------------------------------------------+
|                                    PROMPT 05 ACQUISITION SUMMARY                                        |
+---------------------------------------------------------------------------------------------------------+
|  Total Data Acquired:             6,588,293 compressed bytes (~6.59 MB)                                |
|  Total Data Uncompressed:         32,053,859 uncompressed bytes (~32.05 MB)                             |
|  Total Files Acquired & Extracted: 132 files across Track A and Track B                                 |
|  Network Transfer Failures:       0                                                                     |
|  Hash Verification Pass Rate:     100.0% (NIST FIPS 180-4 SHA-256)                                      |
|  Security Rejections:             0 malicious path traversals detected; all checks passed               |
+---------------------------------------------------------------------------------------------------------+
```

---

## 2. Acquired Datasets Detailed Dossier

### 2.1 Track A: Shanghai CGM Cohort Bundle (`ShanghaiT1DM` & `ShanghaiT2DM`)

* **Primary Reference:** *Scientific Data* (Nature Publishing Group, 2023), DOI: [10.6084/m9.figshare.20444397](https://doi.org/10.6084/m9.figshare.20444397).
* **Official Download URL:** `https://ndownloader.figshare.com/files/38259264`
* **Local Storage Path:** `data/raw/track_a/shanghai/data.zip`
* **Compressed File Size:** 3,418,039 bytes (3.42 MB)
* **Cryptographic Hashes:**
  * **SHA-256:** `5ea3d97d189edc38de69a73ab5a7b653085c5cda4691b2eabe2a474295e0d05e`
  * **MD5:** `ecadc819dd20aeb92d60ce41ceb16fd2`
* **Archive Audit:**
  * Valid ZIP format confirmed.
  * Internal member count: 130 files.
  * Uncompressed size: 12,891,929 bytes (~12.89 MB).
  * Effective compression ratio: $3.81 : 1$.
  * Path traversal check: 0 warnings, verified safe.
* **Extracted Contents (`data/raw/track_a/shanghai/extracted/`):**
  * `Shanghai_T1DM/`: 19 individual CGM monitoring files across 12 Type 1 Diabetes participants.
  * `Shanghai_T1DM_Summary.xlsx`: 16,411 bytes; cohort demographics, laboratory baselines ($\text{HbA}_{1c}$, fasting C-peptide), and baseline insulin regimens.
  * `Shanghai_T2DM/`: 109 individual CGM monitoring files across 105 Type 2 Diabetes participants.
  * `Shanghai_T2DM_Summary.xlsx`: Baseline clinical profiles, oral hypoglycemic agents, meal timings, and laboratory parameters.

---

### 2.2 Track B Baseline: UCI Diabetes 130-US Hospitals (1999–2008)

* **Primary Reference:** *Computers in Biology and Medicine* (2014), DOI: [10.1016/j.compbiomed.2014.05.006](https://doi.org/10.1016/j.compbiomed.2014.05.006).
* **Official Repository Endpoint:** UCI Machine Learning Repository Dataset #296.
* **Direct Download URL:** `https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip`
* **Local Storage Path:** `data/raw/track_b/uci_diabetes_130/dataset_diabetes.zip`
* **Compressed File Size:** 3,170,254 bytes (3.17 MB)
* **Cryptographic Hashes:**
  * **SHA-256:** `f82ac129da2ddd2299391ff6fbae3a6a58b3edcf59ac9d7bd480c00fe453112a`
  * **MD5:** `47100411c9c5ca5d97bd9f21afc02e69`
* **Extracted Contents (`data/raw/track_b/uci_diabetes_130/extracted/`):**
  1. `diabetic_data.csv`:
     * File Size: 19,159,383 bytes (~19.16 MB).
     * **SHA-256:** `0689e7ec031237dc63031b938805c48377748761a3b26acab621567afa24df97`.
     * Total Encounter Rows: 101,766 clinical encounters.
     * Unique Patient Count: 71,518 unique diabetic individuals.
     * Feature Dimension: 50 columns (including encounter identifiers, demographics, admission/discharge sources, time in hospital, lab procedures, 23 discrete medication change indicators, $\text{HbA}_{1c}$ categorical results, and 30-day readmission status).
  2. `IDS_mapping.csv`:
     * File Size: 2,547 bytes.
     * **SHA-256:** `f1bb82b471cb34649352597572c9b1fb00bd27f77b9f5a22a03dc3eb1039749e`.
     * Content: Code mapping dictionary for `admission_type_id`, `discharge_disposition_id`, and `admission_source_id`.

---

## 3. Remote Catalog Audits (Selective Pull Candidates)

### 3.1 HUPA-UCM (Multimodal T1D Smartwatch Telemetry)
* **Official Landing Page:** Mendeley Data, DOI: [10.17632/3hbcscwz44.1](https://doi.org/10.17632/3hbcscwz44.1).
* **API Endpoint Audited:** `https://data.mendeley.com/public-api/datasets/3hbcscwz44`.
* **Total Discovered Files:** 5,697 individual daily telemetry CSV files.
* **Total Volume:** 410,993,777 bytes (~391.95 MB).
* **Ingestion Strategy:** Catalog verified live via Mendeley REST API. Because the repository distributes 5,697 granular per-day files (calories, steps, heart rate, sleep epochs), full bulk download is scheduled as selective cohort extractions during multimodal model development to prevent network throttling.

---

## 4. Acquisition Tooling Verification & Provenance

The acquisition operations were conducted using the project's native tooling:
* Ingestion engine: [`scripts/datasets/acquire_datasets.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/scripts/datasets/acquire_datasets.py)
* Verification engine: [`scripts/datasets/verify_downloads.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/scripts/datasets/verify_downloads.py)
* Archive safety inspector: [`scripts/datasets/inspect_archives.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/scripts/datasets/inspect_archives.py)
* Execution audit trail logged to `data/acquisition_logs/acquisition.log`.
