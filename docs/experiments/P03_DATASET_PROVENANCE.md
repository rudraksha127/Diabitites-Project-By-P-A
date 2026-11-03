# MIND-DM: Dataset Provenance & Cryptographic Manifest Management
## Document ID: `P03_DATASET_PROVENANCE.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 03 of 54 — Reproducibility, Experiment Tracking & Development Standards  
**Document Version:** 1.0.0  
**Status:** Approved Scientific Specification  
**Foundation References:** [P01_DATASET_STRATEGY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DATASET_STRATEGY.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md) | [P02_SECURITY_PRIVACY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md)  
**Companion Documents:** [P03_EXPERIMENT_CONFIGURATION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_EXPERIMENT_CONFIGURATION.md) | [P03_REPRODUCIBILITY_PROTOCOL.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_REPRODUCIBILITY_PROTOCOL.md) | [P03_EXPERIMENT_TRACKING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_EXPERIMENT_TRACKING.md) | [P03_MODEL_VERSIONING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_MODEL_VERSIONING.md) | [P03_DATA_SPLITTING_POLICY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_DATA_SPLITTING_POLICY.md)

---

## 1. Provenance Architecture & Data Integrity Invariants

Clinical and continuous physiological sensor datasets are subject to strict regulatory, ethical, and reproducibility standards. MIND-DM governs dataset provenance through four mandatory invariants:

1. **Source Immutability:** Raw downloaded or mounted dataset files stored in `data/raw/` or `data/external/` are strictly read-only. Preprocessing pipelines never alter, overwrite, or mutate raw source files.
2. **Cryptographic Fingerprinting:** Every file within an ingested dataset is fingerprinted using cryptographic SHA-256 hashing. Any bit-level modification or silent disk corruption is detected immediately before ingestion.
3. **Zero Patient Identifiers in Manifests:** Manifest files are tracked in Git under `data/manifests/`. Manifests contain only metadata, file inventory paths, sizes, and SHA-256 hashes. Manifests **never** contain patient names, dates of birth, MRNs, or raw numerical measurements.
4. **Air-Gapped Clinical Storage:** Actual clinical datasets remain strictly outside version control, enforced by root [`.gitignore`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/.gitignore) rules.

---

## 2. Dataset Manifest Specification

The dataset manifest schema is implemented as an immutable Pydantic v2 model in [`src/mind_dm/data_platform/provenance.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_platform/provenance.py) and formatted as canonical JSON in `data/manifests/<dataset_id>_manifest.json`:

```json
{
  "manifest_version": "1.0.0",
  "dataset_id": "SHANGHAI_T1DM",
  "source_name": "Shanghai Jiao Tong University Affiliated Sixth People's Hospital",
  "citation_or_url": "https://doi.org/10.1038/s41597-023-02450-0",
  "dataset_release": "v1.0.0 (2023)",
  "acquisition_date": "2026-11-03",
  "access_tier": "Open Research",
  "license_type": "CC-BY-4.0",
  "cohort_definition": "12 adult Type 1 Diabetes inpatients/outpatients with Abbott FreeStyle Libre CGM",
  "research_track": "TRACK_A_CGM",
  "preprocessing_version": "0.1.0",
  "file_inventory": [
    {
      "relative_path": "raw/Patient_01.csv",
      "sha256_hash": "a1b2c3d4e5f67890abcdef1234567890abcdef1234567890abcdef1234567890",
      "size_bytes": 524288,
      "last_modified_utc": "2026-11-03T10:00:00Z"
    }
  ],
  "total_size_bytes": 524288,
  "known_limitations": [
    "Initial 12-hour sensor warmup exhibits elevated MARD",
    "Contains nocturnal pressure-induced sensor attenuation (PISA) compression artefacts"
  ],
  "contains_no_raw_phi": true
}
```

---

## 3. Evaluation of Data Versioning Frameworks: DVC vs. Manifest Architecture

As required by Prompt 02 and Prompt 03, we evaluated Data Version Control (DVC) against a native cryptographic manifest architecture:

| Dimension | Data Version Control (DVC) | MIND-DM Native Cryptographic Manifests |
| :--- | :--- | :--- |
| **Operational Complexity** | High. Requires separate DVC CLI, external remote storage drivers (S3, GCS, SSH), and `.dvc` cache pointers. | Low. Pure Python Pydantic models; zero external binaries; native JSON schemas. |
| **Healthcare Privacy & Air-Gapping** | High risk of accidental remote push if cloud remote is misconfigured in `.dvc/config`. | Zero risk. Manifests contain only file hashes and metadata; raw data is strictly local. |
| **Auditability & Regulatory Review** | Requires DVC tooling to inspect file ancestry and diffs. | Human-readable JSON/YAML manifests directly viewable in Git, IDEs, and clinical audit packages. |
| **Computational Footprint** | Additional daemon and file symlink/hardlink overhead. | Direct SHA-256 verification integrated natively into Python data loaders. |
| **DECISION** | **REJECTED** | **APPROVED & IMPLEMENTED** |

**Rationale:** DVC introduces unnecessary external tooling dependencies and cloud sync risks without providing additional clinical or cryptographic value beyond our native `DatasetManifest` system.

---

## 4. Manifest Integrity Verification Workflow

Before any raw dataset is consumed by the Data Engineering or Feature Engineering layers, the pipeline executes the verification routine:

```mermaid
flowchart TD
    M["Load DatasetManifest JSON"] --> CheckFiles["Scan Local Dataset Directory"]
    CheckFiles --> CheckExists{"All Files Exist?"}
    CheckExists -- No --> ErrMissing["Raise FileNotFoundError: Report Missing Files"]
    CheckExists -- Yes --> CheckHash{"Compute SHA-256: Match Expected Hashes?"}
    CheckHash -- No --> ErrTamper["Raise SecurityError: Hash Mismatch / Corruption Detected"]
    CheckHash -- Yes --> VerifyPHI{"contains_no_raw_phi == True?"}
    VerifyPHI -- No --> ErrPHI["Raise ComplianceError: Uncertified PHI Boundary"]
    VerifyPHI -- Yes --> Approved["Dataset Approved: Ingestion Pipeline Unlocked"]
```
