# MIND-DM: Dataset Integrity & Security Verification Report
## Document ID: `P05_INTEGRITY_REPORT.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 05 of 54 — Dataset Acquisition & Integrity Verification  
**Document Version:** 1.0.0  
**Status:** Cryptographically Verified & Audited  
**Audit Timestamp:** 2026-11-03T14:56:00Z  
**Verification Standards:** NIST FIPS 180-4 (SHA-256) | RFC 1321 (MD5) | ISO/IEC 10118-3  
**Foundation References:** [P05_ACQUISITION_REPORT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P05_ACQUISITION_REPORT.md) | [acquisition_manifest.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/acquisition_manifest.yaml) | [test_integrity.py](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/tests/datasets/test_integrity.py)

---

## 1. Cryptographic Hash Verification Matrix

Every acquired dataset artifact underwent independent cryptographic verification using chunked binary streaming ($64\text{ KB}$ buffers) to guarantee that zero byte corruption, truncation, or network injection occurred during transport.

| File Identifier & Path | Exact Size (Bytes) | Computed SHA-256 (NIST FIPS 180-4) | Computed MD5 | Verification Result |
| :--- | :--- | :--- | :--- | :--- |
| `data/raw/track_a/shanghai/data.zip` | 3,418,039 | `5ea3d97d189edc38de69a73ab5a7b653085c5cda4691b2eabe2a474295e0d05e` | `ecadc819dd20aeb92d60ce41ceb16fd2` | **PASSED (100% Match)** |
| `data/raw/track_b/uci_diabetes_130/dataset_diabetes.zip` | 3,170,254 | `f82ac129da2ddd2299391ff6fbae3a6a58b3edcf59ac9d7bd480c00fe453112a` | `47100411c9c5ca5d97bd9f21afc02e69` | **PASSED (100% Match)** |
| `data/raw/track_b/uci_diabetes_130/extracted/diabetic_data.csv` | 19,159,383 | `0689e7ec031237dc63031b938805c48377748761a3b26acab621567afa24df97` | `f5999ad4faef13a9675276ad1a329d2f` | **PASSED (100% Match)** |
| `data/raw/track_b/uci_diabetes_130/extracted/IDS_mapping.csv` | 2,547 | `f1bb82b471cb34649352597572c9b1fb00bd27f77b9f5a22a03dc3eb1039749e` | `482a93798782f0aaae38cfd52a22f30d` | **PASSED (100% Match)** |

---

## 2. Archive Structural & Security Audit

Archives were subjected to pre-extraction safety auditing via [`scripts/datasets/inspect_archives.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/scripts/datasets/inspect_archives.py):

### 2.1 Shanghai Bundle (`data.zip`)
1. **Archive Header & CRC Check:** Built-in CRC-32 testing (`zf.testzip()`) reported `None` (zero corrupted members).
2. **Path Traversal Audit (ZipSlip):** All 130 member filenames were scanned for directory traversal sequences (`..`, leading `/` or `\\`). Result: `0` path traversal vectors detected.
3. **Executable Extension Shield:** Scanned for prohibited file extensions (`.exe`, `.bat`, `.sh`, `.cmd`, `.ps1`, `.vbs`). Result: `0` suspicious extensions detected.
4. **Compression Ratio:** Uncompressed bytes: 12,891,929; compressed bytes: 3,388,063; compression ratio: $3.81:1$.

### 2.2 UCI Diabetes 130 Bundle (`dataset_diabetes.zip`)
1. **Archive Header & CRC Check:** Passed CRC-32 verification without errors.
2. **Path Traversal Audit:** Scanned 2 members (`diabetic_data.csv`, `IDS_mapping.csv`). Result: `0` traversal sequences.
3. **Executable Extension Shield:** Zero executable extensions detected.
4. **Compression Ratio:** Uncompressed bytes: 19,161,930; compressed bytes: 3,170,254; compression ratio: $6.04:1$.

---

## 3. Tabular & Schema Conformance Inspection

Tabular structures were audited using [`scripts/datasets/verify_downloads.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/scripts/datasets/verify_downloads.py):

### 3.1 `diabetic_data.csv` Inspection
* **Encoding & Line Endings:** UTF-8 compatible ASCII, clean newline separators.
* **Delimiter:** Standard comma (`,`).
* **Column Count:** Exactly 50 columns present in header.
* **Header Structure Audit:**
  * Identifiers: `encounter_id`, `patient_nbr`
  * Demographics: `race`, `gender`, `age`, `weight`
  * Encounter Details: `admission_type_id`, `discharge_disposition_id`, `admission_source_id`, `time_in_hospital`, `payer_code`, `medical_specialty`
  * Clinical Utilization: `num_lab_procedures`, `num_procedures`, `num_medications`, `number_outpatient`, `number_emergency`, `number_inpatient`
  * Diagnoses: `diag_1`, `diag_2`, `diag_3`, `number_diagnoses`
  * Laboratory Tests: `max_glu_serum`, `A1Cresult`
  * Medication Regimens (23 discrete antidiabetic drugs): `metformin`, `repaglinide`, `nateglinide`, `chlorpropamide`, `glimepiride`, `acetohexamide`, `glipizide`, `glyburide`, `tolbutamide`, `pioglitazone`, `rosiglitazone`, `acarbose`, `miglitol`, `troglitazone`, `tolazamide`, `examide`, `citoglipton`, `insulin`, `glyburide-metformin`, `glipizide-metformin`, `glimepiride-pioglitazone`, `metformin-rosiglitazone`, `metformin-pioglitazone`
  * Treatment Dynamics: `change`, `diabetesMed`
  * Target Outcome: `readmitted` (`<30`, `>30`, `NO`)
* **Total Encounters:** 101,766 verified rows.

### 3.2 `IDS_mapping.csv` Inspection
* **Columns:** `admission_type_id`, `description` (maps admission types, discharge categories, and admission sources to human-readable clinical concepts).

---

## 4. Automated Test Verification Evidence

All integrity checks are codified into regression tests in [`tests/datasets/test_integrity.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/tests/datasets/test_integrity.py) and [`tests/datasets/test_acquisition.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/tests/datasets/test_acquisition.py).

* **Test Suite Execution Result:** 30 passed in 2.83 seconds.
* **Checksum Mismatch Detection:** Verified by synthetic mutation tests in `test_verify_file_integrity_mismatch`.
* **Corrupted Archive Detection:** Verified by synthetic corrupted zip test in `test_inspect_archive_corrupted`.
* **Path Traversal Shield:** Verified by synthetic ZipSlip injection test in `test_safe_extract_zip_blocks_zipslip_traversal`.
