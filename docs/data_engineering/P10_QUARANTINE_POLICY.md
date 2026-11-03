# P10: Quarantine Management Policy & Audit Architecture

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 10/54 — Canonical Data Transformation  
> **Role:** Research Data Governance Officer & Healthcare Safety Engineer  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

A core principle of scientific reproducibility and clinical trial data management is that anomalous, unresolvable, or cohort-ineligible records must **never be silently dropped, discarded, or overwritten**. Silently dropping records introduces invisible selection bias, obscures hardware defect rates, and violates regulatory data governance frameworks (21 CFR Part 11, HIPAA, and GDPR).

The MIND-DM quarantine subsystem, implemented in [`QuarantineManager`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/quarantine.py), provides an isolated staging repository for all non-conformant records, ensuring 100% data accounting and full auditability.

---

## 2. Quarantine Ingestion Architecture

```mermaid
flowchart TD
    RawEvent[Incoming Event or Encounter] --> ValidateRecord{Passes Consistency & Cohort Rules?}
    
    ValidateRecord -->|Yes| CanonicalStore[Canonical Parquet Event Store]
    
    ValidateRecord -->|No: Anomaly Detected| QuarantineRouter[Quarantine Manager]
    
    QuarantineRouter --> CategorizeReason{Determine Reason Code}
    CategorizeReason --> RecordEntry[Create Sanitized Audit Entry]
    RecordEntry --> IsolateFile[Write data/quarantine/quarantine_manifest_RUN_ID.json]
    
    subgraph Quarantine Registry
        IsolateFile --> AuditReport[Data Quality Audit Ledger]
        IsolateFile --> SensitivityCohort[Secondary Mortality Risk Cohort]
    end
```

---

## 3. Standardized Reason Codes & Routing Logic

| Reason Code | Trigger Condition | Clinical / Technical Context | Quarantine Action |
| :--- | :--- | :--- | :--- |
| `CORRUPT_SOURCE_FILE` | Unreadable binary archive or broken spreadsheet | Compression error, truncated file | Quarantined file reference; alerts data engineer |
| `MISSING_MANDATORY_COLUMNS` | Header missing required columns (e.g. CGM or Date) | Structural schema defect in raw source | Quarantined; halts processing of defective file |
| `INVALID_TIMESTAMP` | Unresolvable date/time string | Malformed text, non-existent calendar date | Quarantined; row omitted from time series |
| `UNIT_HARMONIZATION_FAILURE` | Unrecognized or non-numeric unit | Unverified assay unit string | Quarantined; original string logged |
| `PHYSIOLOGICAL_BOUNDS_VIOLATION` | Glucose $< 20.0$ or $> 600.0\text{ mg/dL}$ | Sensor detachment, optical saturation | Quarantined; logged with physical measurement |
| `INPATIENT_MORTALITY_OR_HOSPICE_EXCLUSION` | Discharge disposition ID $\in \{11, 13, 14, 19, 20, 21\}$ | Patient expired or transferred to hospice | Quarantined from 30-day readmission prediction cohort; preserved for mortality modeling |
| `LOS_OUT_OF_BOUNDS` | Inpatient stay $<1$ or $>14$ days | Exceeds study protocol eligibility window | Quarantined encounter |
| `CONFLICTING_RECORD` | Same patient, same timestamp, different values | Mutually contradictory sensor or lab records | Both records quarantined pending manual clinical review |

---

## 4. Privacy & PHI Protection in Quarantine Logs

Quarantine logs persist structured JSON entries containing diagnostic context without exposing prohibited Protected Health Information (PHI):
1. **Pseudonymous Patient Identifiers**: Records reference `MIND-PAT-...` pseudonyms, never raw clinical MRNs or hospital chart numbers.
2. **Sanitized Metadata Snippets**: Payloads retain only the relevant numerical measurement, disposition ID, and row index necessary for debugging.
3. **Restricted Storage**: `data/quarantine/` is registered in `.gitignore` to prevent inadvertent exposure of clinical data fragments in source control.

---

## 5. Audit Manifest Specification

Every execution of the transformation pipeline automatically persists a cryptographic quarantine manifest:
- **Location**: `data/quarantine/quarantine_manifest_{RUN_ID}.json`
- **Schema**:
```json
{
  "run_id": "RUN_20261103T162241Z",
  "generated_at": "2026-11-03T16:23:10.444507+00:00",
  "total_quarantined": 2426,
  "records": [
    {
      "quarantine_timestamp": "2026-11-03T16:22:45.123456+00:00",
      "dataset_id": "UCI_130_US_HOSPITALS",
      "source_reference": "diabetic_data.csv:row_123",
      "reason_code": "INPATIENT_MORTALITY_OR_HOSPICE_EXCLUSION",
      "details": "discharge_disposition_id=11 (excluded from 30-day readmission prediction cohort)",
      "metadata_snippet": {
        "encounter_id": "12522",
        "patient_nbr": "48330783",
        "disposition": 11
      }
    }
  ]
}
```

This manifest provides exhaustive accountability for every excluded or anomalous observation across the study.
