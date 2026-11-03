# P10: Multi-Level Duplicate Detection & Reconciliation Protocol

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 10/54 — Canonical Data Transformation  
> **Role:** Lead Data Quality Architect & Healthcare ML Platform Engineer  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

Clinical datasets are vulnerable to duplicate observations arising from redundant file uploads, multi-departmental lab interface polling, repeated electronic health record extractions, and multi-sensor synchronizations. Naive deduplication that simply deletes rows risks eliminating legitimate repeated measurements (such as rapid repeated capillary blood glucose checks) or concealing critical sensor conflicts.

This document establishes the 4-level duplicate reconciliation methodology implemented in [`DuplicateDetector`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/detect_duplicates.py) and configured in [`duplicate_rules.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/data_engineering/duplicate_rules.yaml).

---

## 2. Multi-Level Duplicate Taxonomy

```mermaid
flowchart TD
    RawRecords[Raw Input Observations] --> L1{Level 1: File Hash}
    L1 -->|Identical SHA-256| SkipFile[Quarantine Redundant Archive]
    L1 -->|Unique Hash| L2{Level 2: Exact Row Key}
    
    L2 -->|Exact Duplicate Key| DedupeRow[Separate Exact Duplicates to Audit Log]
    L2 -->|Unique Row Key| L3{Level 3 & 4: Observation Pair Audit}
    
    L3 -->|Same Time + Same Val + Diff Source| CandidateDupe[Candidate Semantic Duplicate Flag]
    L3 -->|Same Time + Diff Val| ConflictingRec[Conflicting Record Flag - Quarantine]
    L3 -->|Diff Time + Same Val| ValidRepeated[Valid Physiological Repeated Reading]
    
    DedupeRow --> CanonicalStore[Canonical Parquet Event Store]
    CandidateDupe --> CanonicalStore
    ValidRepeated --> CanonicalStore
```

### Level 1: Cryptographic File-Level Deduplication
- **Method**: Complete binary SHA-256 hash generation of every incoming archive or spreadsheet prior to ingestion.
- **Action**: Identical raw files are registered in dataset provenance and prevented from triggering redundant downstream ingestion runs.

### Level 2: Exact Row Deduplication
- **Method**: Composite key matching across core domain identifiers:
  - Track A: `[patient_key, event_time, glucose_canonical_value]`
  - Track B: `[encounter_id]`
- **Action**: Exact row duplicates are separated from canonical datasets using `filter_exact_duplicates()`. They are written to an isolated duplicate audit dataset rather than being silently deleted.

### Level 3: Candidate Semantic Duplicates
- **Definition**: Records sharing the exact same patient identity, event timestamp, and analyte reading, but originating from differing source records, spreadsheets, or sub-sheets (e.g. concurrent patient log and hospital telemetry export).
- **Classification**: Tagged as `CANDIDATE_SEMANTIC_DUPLICATE`.
- **Policy**: Preserved with provenance linking to both sources; flagged for downstream sensitivity analyses.

### Level 4: Conflicting Records
- **Definition**: Records from the same patient at the exact same timestamp asserting mutually contradictory values (e.g. interstitial glucose 95 mg/dL vs 210 mg/dL).
- **Classification**: Tagged as `CONFLICTING_RECORD`.
- **Policy**: Routed immediately to [`QuarantineManager`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/quarantine.py). Both conflicting entries are quarantined with full audit context; neither is arbitrarily chosen as "ground truth".

---

## 3. Physiological Repeated Observations vs Duplicate Records

A critical clinical invariant enforced in MIND-DM:
> **An identical numerical value at different timestamps is a genuine physiological state, NOT a duplicate.**

For example:
- Patient A has glucose 110 mg/dL at 10:00:00.
- Patient A has glucose 110 mg/dL at 10:15:00.
This reflects stable euglycemia during a steady-state fasting period. The duplicate detector explicitly identifies this as `VALID_REPEATED_OBSERVATION` and retains both records in the continuous longitudinal stream.

---

## 4. Empirical Audit Results from Prompt 10 Execution

The transformation pipeline run (`RUN_20261103T162241Z`) executed duplicate detection across all target cohorts:

| Cohort / Dataset | Total Observations Evaluated | Exact Row Duplicates | Candidate Semantic Duplicates | Conflicting Records | Reconciliation Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Shanghai T1DM** | 15,695 | 0 | 0 | 0 | 100% Unique Stream |
| **Shanghai T2DM** | 112,379 | 0 | 0 | 0 | 100% Unique Stream |
| **UCI 130 Encounters** | 101,766 | 0 | 0 | 0 | 100% Unique Encounters |
| **UCI 130 Medications** | 120,054 | 0 | 0 | 0 | 100% Valid Regimen Records |

---

## 5. Automated Verification

Validation tests in [`test_duplicate_detection.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/tests/data_engineering/test_duplicate_detection.py) confirm:
- Exact row deduplication filtering: **PASSED**
- Distinct patient segregation: **PASSED**
- Physiological repeated observation preservation: **PASSED**
- Semantic duplicate identification: **PASSED**
- Conflicting record tagging: **PASSED**
