# MIND-DM: Data Ingestion Error Handling & Quarantine Architecture
## Stage V2-P18 — Ingestion and Canonical Event Pipeline Specification

**Document Identifier:** `MIND-SPEC-P18-ERR-001`  
**Security Classification:** Restricted / Internal Healthcare Engineering  
**Regulatory Alignment:** US FDA 520(o) Non-Device CDS, CDSCO Medical Device Rules 2017, India DPDP Act 2023  
**Status:** Canonical & Approved  

---

## 1. Executive Summary & Zero Silent Drops Mandate

In safety-critical clinical intelligence platforms, silent data corruption—such as silently dropping invalid rows, coercing corrupted strings to zeroes, or silently ignoring unrecognized units—leads to diagnostic error, distorted longitudinal trends, and potential clinical catastrophe.

The **MIND-DM Ingestion Architecture** strictly enforces the **Zero Silent Drops Policy**:
1. **Complete Accounting:** Every input record presented to an ingestion adapter must either successfully commit as a valid canonical observation/medication, or be routed to the quarantined registry with an explicit, machine-readable reason code.
2. **Deterministic Traceability:** Every rejected record retains its source file reference, row index, and a sanitized snippet of its raw payload.
3. **No Phantom Imputation at Ingestion:** Ingestion adapters are forbidden from guessing missing units, interpolating dropped timestamps, or substituting default dosages.
4. **PII Redaction Invariant:** Raw payloads routed to quarantine must be stripped of patient identifiers (Aadhaar, PAN, phone numbers, real names) under the DPDP Act 2023.

---

## 2. Quarantine Reason Code Taxonomy

The pipeline classifies all anomalies using the standard enumeration `QuarantineReasonCode`:

| Reason Code | Category | Clinical / Technical Trigger | Example Source Artifact | Remediation Action |
|:---|:---|:---|:---|:---|
| `PHYSIOLOGICAL_OUT_OF_BOUNDS` | Biological Safety | Value outside hard physiological survival bounds (e.g. Glucose $<10$ or $>1500$ mg/dL, HbA1c $<3.0$ or $>25.0\%$). | `{"glucose": -999.0}` or `{"hba1c": 99.0}` | Clinical data audit; check for equipment error or missing decimal point. |
| `QUALITATIVE_NON_NUMERIC` | Assay Semantics | Lab returns non-numeric qualitative assay string that cannot be coerced to a metric float. | `"<0.1"`, `"Hemolyzed"`, `"QNS"`, `"Inconclusive"` | Escalate to lab manager; check if semi-quantitative threshold can be mapped. |
| `UNRECOGNIZED_UNIT` | Standardization | Recorded unit is absent from UCUM crosswalk or clinically incompatible with the analyte. | `{"unit": "drops/min"}` for HbA1c | Update variable mapping dictionary if legitimate alternate unit. |
| `CORRUPTED_TIMESTAMP` | Temporal Integrity | Timestamp string cannot be parsed as ISO-8601 or date format, or is entirely null. | `{"timestamp": "2026-02-31"}` or `{"date": null}` | Re-extract encounter timestamp from header or audit log. |
| `MISSING_MANDATORY_FIELD` | Schema Conformance | Mandatory clinical field (e.g. patient key, measurement value, drug name) is absent. | `{"medication_name": null}` | Verify EHR extract query to ensure mandatory foreign keys are projected. |
| `SCHEMA_VIOLATION` | Type Safety | Record structure fails Pydantic v2 contract validation (e.g. invalid type or forbidden field). | Extra unexpected keys in strict schema | Update adapter schema or sanitize source payload. |
| `UNRESOLVED_VOCABULARY` | Semantic Mapping | Analyte or drug concept not mapped to standard LOINC or RxNorm nomenclature. | `{"metric": "mystery_test_42"}` | Add verified synonym to LOINC/RxNorm crosswalk catalog. |
| `DUPLICATE_PAYLOAD` | Idempotency | Identical payload re-submitted within active transactional staging buffer. | Duplicate HTTP POST or repeated file row | Deduplicated automatically; logged for audit. |

---

## 3. PII Redaction in Quarantine Registries

To guarantee full compliance with Section 8 of the **Digital Personal Data Protection Act, 2023 (DPDP Act)**, quarantined records must never persist direct Patient Identifying Information (PII) or Protected Health Information (PHI) in plaintext logs or database stores:

### 3.1 Automated Redaction Regex Engine
All quarantine payload snippets pass through `scrub_payload()`:
- **Indian Mobile Numbers:** Regex matching `(?:\+91[\-\s]?)?[6-9]\d{9}\b` replaced with `[REDACTED_PHONE]`.
- **Aadhaar Numbers:** Regex matching `\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b` replaced with `[REDACTED_AADHAAR]`.
- **PAN Cards:** Regex matching `\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b` replaced with `[REDACTED_PAN]`.
- **Email Addresses:** Regex matching standard RFC email patterns replaced with `[REDACTED_EMAIL]`.
- **Identity Keys:** Dictionary keys containing `name`, `mrn`, `address`, `phone`, `aadhaar`, `pan` are immediately replaced with `[REDACTED_PII]`.

---

## 4. Reconciliation and Safe Reprocessing Protocol

When quarantine records accumulate, clinical data managers execute a structured 4-step reconciliation workflow:

```mermaid
flowchart TD
    A["Raw Ingestion Batch"] --> B{"Validation & Biological Check"}
    B -- Valid --> C["Canonical Observation / Medication (Committed)"]
    B -- Invalid / Anomalous --> D["PII Scrubber Engine"]
    D --> E["Quarantined Record Store (Reason Coded)"]
    E --> F["Data Steward Review & Root-Cause Analysis"]
    F --> G{"Remediation Type"}
    G -- "Dictionary Gap (e.g. New Unit/Name)" --> H["Update Crosswalk & Re-run Batch"]
    G -- "True Clinical Anomaly (e.g. Out of bounds)" --> I["Flag to Clinic Laboratory"]
    G -- "Uncorrectable Corruption" --> J["Mark Archive (Permanent Quarantine)"]
    H --> A
```

### 4.1 Safe Replay Guarantee (Idempotency)
Because every canonical observation and medication is identified by a deterministic SHA-256 hash of its source coordinates (`source_system:patient_id:source_file:source_row_index:...`), replaying a corrected file or batch:
1. **Never duplicates** already-committed records.
2. **Only processes** records that were previously quarantined once the underlying dictionary or mapping rule has been updated.
3. Protects longitudinal EHR history from duplicate inflation.
