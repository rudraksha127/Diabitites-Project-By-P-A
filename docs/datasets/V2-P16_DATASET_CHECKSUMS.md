# MIND-DM — Dataset Cryptographic Checksums & Integrity Verification

**Document Identifier:** `V2-P16-CHK-01`  
**Classification:** Quality Assurance & Data Integrity Record  
**Standard:** NIST FIPS 180-4 Secure Hash Standard (SHA-256)  
**Status:** Approved & Verified  
**Date:** November 2026  

---

## 1. Cryptographic Verification Summary

To guarantee reproducibility and tamper-evidence across the entire data engineering and machine learning lifecycle, all raw acquired dataset archives are hashed with SHA-256 upon acquisition and re-verified prior to ingestion.

```
+----------------------------------------------------------------------------------------------------+
|                                    SHA-256 INTEGRITY AUDIT TABLE                                   |
+----------------------+--------------------+--------------------------------------------------------+
| Dataset Identifier   | Archive File       | Verifiable SHA-256 Cryptographic Fingerprint           |
+----------------------+--------------------+--------------------------------------------------------+
| SHANGHAI_T2DM / T1DM | data.zip           | 5ea3d97d189edc38de69a73ab5a7b653085c5cda4691b2eabe2a474|
|                      |                    | 295e0d05e                                              |
|                      |                    | Verified Size: 3,418,039 bytes                         |
+----------------------+--------------------+--------------------------------------------------------+
| UCI_130_HOSPITALS    | dataset_diabetes   | f82ac129da2ddd2299391ff6fbae3a6a58b3edcf59ac9d7bd480c0|
|                      | .zip               | 0fe453112a                                             |
|                      |                    | Verified Size: 3,170,254 bytes                         |
+----------------------+--------------------+--------------------------------------------------------+
```

---

## 2. Independent Verification Procedures

### Windows PowerShell Verification Command
```powershell
# Verify Shanghai continuous glucose monitoring dataset archive
Get-FileHash -Path "data/raw/track_a/shanghai/data.zip" -Algorithm SHA256

# Verify UCI 130-US Hospitals multi-encounter diabetes archive
Get-FileHash -Path "data/raw/track_b/uci_diabetes_130/dataset_diabetes.zip" -Algorithm SHA256
```

### Linux / POSIX Verification Command
```bash
sha256sum -c data/manifests/V2-P16_SHA256_CHECKSUMS.txt
```

---

## 3. Tamper-Evidence Invariant
Any discrepancy between the registered checksum and the physical file hash halts the ingestion pipeline with an immediate `DataCorruptionException`. Raw archives are mounted in read-only mode during feature extraction to prevent in-place file mutation.
