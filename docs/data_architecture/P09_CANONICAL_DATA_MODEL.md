# MIND-DM: Canonical Patient Event Data Model & Architecture (Prompt 09)

**Document ID:** `MIND-DM-DOC-P09-001`  
**Stage:** Prompt 09 of 54 — Canonical Patient Event Schema & Longitudinal Data Architecture  
**Project:** Medication-Aware Longitudinal Diabetes Management System (MIND-DM)  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Traceability:** Builds upon [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md), [P06_CANONICAL_VARIABLE_MAPPING.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P06_CANONICAL_VARIABLE_MAPPING.md), and [P08_DATASET_FREEZE_DECISION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P08_DATASET_FREEZE_DECISION.md).

---

## 1. Executive Architecture & Design Rationale

The **MIND-DM Canonical Patient Event Data Model** defines an event-oriented, normalized, longitudinal clinical schema that bridges high-frequency sensor telemetry (Track A continuous glucose streams) and macro-scale discrete hospital encounters (Track B inpatient admissions).

### Rejection of a Single Flat Table
In biomedical informatics and machine learning, attempting to force all patient data into a single wide flat table (e.g. one row per patient or one row per timestamp) is an anti-pattern that causes catastrophic failures:
1. **Multi-Scale Temporal Incompatibility**: Track A records measurements every 15 minutes (96 rows/day), while Track B records episodic hospital stays months or years apart. Merging these into a single wide table induces >99.9% structural null values.
2. **Combinatorial Explosion of Prescriptions and Events**: A patient may have multiple concurrent medications titrated, laboratory tests drawn simultaneously, and multiple diagnosis codes billed at discharge. Flat denormalization forces arbitrary column duplication (`med_1`, `med_2`, ..., `med_N`).
3. **Decoupled Schema Evolution & Quality Auditing**: Isolating sensor telemetry from billing claims allows independent auditing of sensor compression artefacts (PISA) and administrative coding shifts without corrupting clinical ground truth.

---

## 2. Canonical Entity-Relationship Architecture

The canonical data architecture consists of **11 normalized domain entities** linked by explicit primary and foreign keys:

```mermaid
erDiagram
    PATIENT_RECORD ||--o{ CGM_OBSERVATION : "monitored_via"
    PATIENT_RECORD ||--o{ CLINICAL_OBSERVATION : "measured_in"
    PATIENT_RECORD ||--o{ ENCOUNTER_RECORD : "admitted_for"
    PATIENT_RECORD ||--o{ MEDICATION_EVENT : "prescribed_or_titrated"
    PATIENT_RECORD ||--o{ DIAGNOSIS_RECORD : "diagnosed_with"
    PATIENT_RECORD ||--o{ OUTCOME_RECORD : "evaluated_for"
    PATIENT_RECORD ||--o{ DEVICE_SENSOR_RECORD : "wears"
    
    ENCOUNTER_RECORD ||--o{ CLINICAL_OBSERVATION : "contains_labs"
    ENCOUNTER_RECORD ||--o{ MEDICATION_EVENT : "contains_orders"
    ENCOUNTER_RECORD ||--o{ DIAGNOSIS_RECORD : "bills_codes"
    
    CGM_OBSERVATION ||--o| DATA_QUALITY_RECORD : "audited_by"
    CLINICAL_OBSERVATION ||--o| DATA_QUALITY_RECORD : "audited_by"
    
    PATIENT_RECORD ||--|| PROVENANCE_RECORD : "derived_from"
    CGM_OBSERVATION ||--|| PROVENANCE_RECORD : "derived_from"
    CLINICAL_OBSERVATION ||--|| PROVENANCE_RECORD : "derived_from"
    ENCOUNTER_RECORD ||--|| PROVENANCE_RECORD : "derived_from"
```

---

## 3. The 11 Canonical Domain Entities

| Entity Name | Primary Key | Foreign Keys | Domain Responsibility |
|---|---|---|---|
| **1. `PatientRecord`** | `patient_key` | `provenance_reference` | Stores pseudonymous research identity, baseline cohort, and demographic bounds. |
| **2. `EventBase`** | `event_id` | `patient_key`, `provenance_reference` | Base temporal contract governing timestamps, timezone, precision, and missingness. |
| **3. `CGMObservationRecord`** | `event_id` | `patient_key`, `device_id` | High-frequency continuous glucose telemetry, derivatives, and sensor quality flags. |
| **4. `ClinicalObservationRecord`** | `event_id` | `patient_key`, `encounter_id` | Inpatient laboratory chemistry (HbA1c, glucose, creatinine, eGFR, lipid panels). |
| **5. `PrescriptionEvent`** | `event_id` | `patient_key`, `encounter_id` | Documented physician medication orders, active ingredients, doses, and schedules. |
| **6. `MedicationAdministrationEvent`**| `event_id` | `patient_key` | Bedside nurse verification or logged patient self-administration of insulin. |
| **7. `RegimenChangeEvent`** | `event_id` | `patient_key`, `encounter_id` | Inpatient drug titration dynamics (`Up`, `Down`, `Steady`, `No`). |
| **8. `DiagnosisRecord`** | `event_id` | `patient_key`, `encounter_id` | Primary discharge diagnoses and secondary comorbidities (ICD-9/10). |
| **9. `EncounterRecord`** | `encounter_id` | `patient_key` | Acute inpatient hospitalization admission, discharge, LOS, and disposition. |
| **10. `OutcomeRecord`** | `outcome_id` | `patient_key` | Standardized research prediction targets, horizons, and follow-up censorship. |
| **11. `ProvenanceRecord`** | `provenance_id` | `target_entity_id` | Cryptographic SHA-256 traceability linking entities to immutable raw files. |

---

## 4. Architectural Boundaries: Track A vs Track B

To respect the fundamental population differences established in P01 and frozen in P08:
- **Track A (Continuous Glucose Telemetry)**:
  - Entities utilized: `PatientRecord`, `DeviceSensorRecord`, `CGMObservationRecord`, `DataQualityRecord`, `MedicationAdministrationEvent` (insulin doses), `OutcomeRecord`, `ProvenanceRecord`.
  - Storage profile: High-frequency time-series partitioned by `cohort` and `patient_key`.
- **Track B (Longitudinal Inpatient Intelligence)**:
  - Entities utilized: `PatientRecord`, `EncounterRecord`, `ClinicalObservationRecord`, `PrescriptionEvent`, `RegimenChangeEvent`, `DiagnosisRecord`, `OutcomeRecord`, `ProvenanceRecord`.
  - Storage profile: Relational longitudinal event tables partitioned by `encounter_id` and `patient_nbr`.

---

## 5. Implementation & Schema Contract Index

- **Typed Pydantic Implementations**: [`src/mind_dm/data_engineering/canonical_schemas.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/canonical_schemas.py)
- **JSON Schemas**:
  - [`schemas/patient.schema.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/schemas/patient.schema.json)
  - [`schemas/cgm_observation.schema.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/schemas/cgm_observation.schema.json)
  - [`schemas/clinical_observation.schema.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/schemas/clinical_observation.schema.json)
  - [`schemas/medication_event.schema.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/schemas/medication_event.schema.json)
  - [`schemas/diagnosis.schema.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/schemas/diagnosis.schema.json)
  - [`schemas/encounter.schema.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/schemas/encounter.schema.json)
  - [`schemas/outcome.schema.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/schemas/outcome.schema.json)
  - [`schemas/provenance.schema.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/schemas/provenance.schema.json)
- **Validation Test Suite**: [`tests/contracts/test_canonical_schemas.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/tests/contracts/test_canonical_schemas.py)
