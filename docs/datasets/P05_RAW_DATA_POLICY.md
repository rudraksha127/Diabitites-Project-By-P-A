# MIND-DM: Raw Data Governance & Immutability Policy
## Document ID: `P05_RAW_DATA_POLICY.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 05 of 54 — Dataset Acquisition & Integrity Verification  
**Document Version:** 1.0.0  
**Status:** Mandatory Engineering Standard  
**Effective Date:** 2026-11-03  
**Compliance Mandate:** ISO 27001 | HIPAA Security Rule (45 CFR § 164.312) | GDPR Article 32  
**Foundation References:** [P02_SECURITY_PRIVACY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md) | [P03_DATA_PROVENANCE_SPECIFICATION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_DATA_PROVENANCE_SPECIFICATION.md) | [acquisition_manifest.yaml](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/datasets/acquisition_manifest.yaml)

---

## 1. Principle of Raw Data Immutability

The fundamental tenet of scientific reproducibility in the MIND-DM project is **raw data immutability**. 

Once clinical data files or source archives are written to `data/raw/`, they are designated as **Write-Once, Read-Many (WORM)** scientific evidence. Under no circumstances may any preprocessor, model training script, cleaning routine, or automated agent modify, overwrite, truncate, append to, or delete files residing in `data/raw/`.

```mermaid
flowchart LR
    SOURCE["External Source Repository"] -->|"Streaming Ingest (acquire_datasets.py)"| RAW["data/raw/ (IMMUTABLE WORM)"]
    RAW -.->|"PROHIBITED: Mutation / In-Place Cleaning"| FORBIDDEN["In-Place Modification (DENIED)"]
    RAW -->|"Read-Only Extraction"| TRANSFORM["Data Pipelines (Prompt 06+)"]
    TRANSFORM -->|"New Derived Artifacts"| PROCESSED["data/processed/ & data/interim/"]
    PROCESSED -->|"Immutable Hashes Logged"| MLRUNS["MLflow & Provenance Tracker"]
```

---

## 2. Directory Separation & Storage Boundaries

The file system is strictly segmented into discrete functional tiers:

1. **`data/raw/` (Immutable Raw Zone):**
   * Stores unmodified downloaded archives (`data.zip`, `dataset_diabetes.zip`) and their byte-for-byte extracted contents.
   * Access mode: **Strictly Read-Only** after acquisition.
   * Version control: **Permanently Excluded** via `.gitignore`.
2. **`data/interim/` (Staging Zone):**
   * Intermediate representations generated during cleaning, timestamp harmonization, and unit conversion.
   * May be purged or regenerated idempotently at any time from `data/raw/`.
3. **`data/processed/` (Curated Analysis Zone):**
   * Final analysis-ready, anonymized parquet datasets partitioned by cohort and track.
   * Must include immutable metadata sidecars containing source SHA-256 hashes and transformation lineage.
4. **`data/manifests/` (Provenance & Schema Zone):**
   * Version-controlled YAML manifests (`acquisition_manifest.yaml`, `dataset_registry.yaml`).
   * Contains only cryptographic fingerprints, metadata, column contracts, and licensing definitions—never patient data.

---

## 3. Cryptographic Re-Verification Protocol

Before any future processing phase (e.g., Prompt 06 Data Preprocessing) consumes data from `data/raw/`, the ingestion pipeline must execute the cryptographic integrity check:

$$\text{SHA-256}(\text{local\_file}) \equiv \text{SHA-256}(\text{manifest\_record})$$

* If any byte difference is detected, the pipeline must immediately abort execution with a `DataCorruptionError`.
* Silent re-computation or updating of manifests to match mutated data is strictly prohibited by [GRAVITAS Invariants](file:///c:/Users/lucky/.gemini/config/rules/gravitas-invariants.md).

---

## 4. Patient Privacy, Anonymization & Security Standards

1. **Zero Protected Health Information (PHI) in Version Control:**
   * Raw clinical data files (`.csv`, `.xlsx`, `.zip`, `.parquet`) are blocked by `.gitignore`.
   * Staging hooks and CI pipelines verify that no clinical data files are committed to Git.
2. **Local Environment Isolation:**
   * Patient-level records remain confined to designated local encrypted storage partitions.
   * No patient-level records may be transmitted to external LLM APIs or unverified third-party endpoints.
3. **Disaster Recovery & Backup Policy:**
   * Because raw datasets are acquired from public DOIs and official repositories, raw data can be recreated identically at any time by executing:
     ```bash
     python scripts/datasets/acquire_datasets.py --url <source_url> --target <target_path>
     ```
   * The cryptographic manifest guarantees that any re-downloaded archive is byte-identical to the original research baseline.
