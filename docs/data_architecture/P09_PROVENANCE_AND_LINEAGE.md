# MIND-DM: Cryptographic Provenance & Data Lineage Architecture (Prompt 09)

**Document ID:** `MIND-DM-DOC-P09-007`  
**Stage:** Prompt 09 of 54 — Canonical Patient Event Schema & Longitudinal Data Architecture  
**Subject:** End-to-End Cryptographic Traceability, Lineage Tracking & Reproducibility Guarantees  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Traceability:** Implements reproducibility frameworks from [P03_PROVENANCE_TRACKING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P03_PROVENANCE_TRACKING.md) and [P05_INTEGRITY_VERIFICATION_REPORT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P05_INTEGRITY_VERIFICATION_REPORT.md).

---

## 1. Executive Provenance Principles

In high-stakes biomedical AI, opacity in data transformation is disqualifying. Regulators, clinicians, and auditors must be able to inspect any model prediction and trace its input features backward through every mathematical transformation to the exact row, column, and file in the immutable raw dataset.

MIND-DM implements a **zero-loss cryptographic lineage contract**:
1. **Raw Preservation**: Original values and raw units are preserved alongside harmonized values.
2. **Cryptographic Binding**: Every canonical entity references a unique `ProvenanceRecord` containing the SHA-256 hash of the source archive and the Git commit hash of the executing code.
3. **Deterministic Reproducibility**: Given the raw data archive, code commit hash, and provenance record, any canonical event can be re-derived byte-identically.

---

## 2. Provenance Entity Specification (`ProvenanceRecord`)

```
PROVENANCE ENTITY (ProvenanceRecord):
┌────────────────────────────────────────────────────────────────────────┐
│ ENTITY: ProvenanceRecord                                               │
├───────────────────────────────┬────────────────────────────────────────┤
│ Field Name                    │ Definition & Audit Function            │
├───────────────────────────────┼────────────────────────────────────────┤
│ provenance_id                 │ Unique Provenance UUID (PROV-01HQ...)  │
│ target_entity_type            │ Canonical Entity Name (e.g. Patient...)│
│ target_entity_id              │ Foreign Key -> target primary key      │
│ source_dataset_id             │ Dataset Identifier (SHANGHAI_T1DM...)  │
│ source_dataset_version        │ Frozen Dataset Version (v1.0.0)        │
│ source_file_path              │ Exact relative path in data/raw/       │
│ source_table_or_sheet         │ Table name, CSV, or Excel sheet        │
│ source_row_index              │ Zero-indexed row number in source file │
│ source_column_name            │ Exact raw column header string         │
│ source_raw_value              │ Raw unmodified string from source      │
│ source_raw_unit               │ Raw unmodified unit string             │
│ mapping_rule_version          │ Version of mapping contract applied    │
│ transformation_description    │ Description of parsing / harmonization │
│ transformation_timestamp      │ UTC timestamp of transformation        │
│ pipeline_code_commit_hash     │ Git SHA-1 commit hash of pipeline code │
│ validation_status             │ CRYPTOGRAPHICALLY_VERIFIED, CONFORMANT │
└───────────────────────────────┴────────────────────────────────────────┘
```

---

## 3. Preservation of Raw Clinical Values

A canonical transformation must **never overwrite or erase the original recorded value**.

### Example: Track A CGM Conversion
```json
{
  "event_id": "EVT-CGM-1002-045",
  "patient_key": "MIND-PAT-1002",
  "glucose_original_value": 7.8,
  "glucose_original_unit": "mmol/L",
  "glucose_canonical_value": 140.54,
  "glucose_canonical_unit": "mg/dL",
  "provenance_reference": "PROV-CGM-1002-045"
}
```
*Audit Benefit*: If the standard conversion constant ($1\text{ mmol/L} = 18.0182\text{ mg/dL}$) is later queried or updated for specific biochemical enantiomers, the original measurement remains accessible without data loss.

---

## 4. End-to-End Lineage Flow

```
Raw File in data/raw/ (Immutable SHA-256)
  │
  ├──> Extracted by Pipeline Script (Git Commit: 46225da)
  │      │
  │      └──> Verified by Schema Validator (Pydantic Config extra='forbid')
  │             │
  │             ├──> Emits Canonical Domain Entity (e.g. CGMObservationRecord)
  │             └──> Emits Cryptographic ProvenanceRecord (PROV-01HQ...)
```

This architecture ensures complete transparency, satisfies FDA 21 CFR Part 11 electronic record traceability guidelines, and prevents silent bugs from propagating into downstream feature engineering.
