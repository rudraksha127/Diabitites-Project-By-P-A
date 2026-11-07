# MIND-DM — Exception & Failure Recovery Catalog

**Document Identifier:** `V2-P06-EXC-01`  
**Version:** 1.0 (Authoritative Exception Handling)  
**Standard Compliance:** ISO 14971 (Risk Management), RFC 7807 (Problem Details for HTTP APIs)  
**Status:** Approved for System Implementation  

---

## 1. Exception Handling Architecture & Principles

MIND-DM employs a structured, deterministic exception management framework designed to:
1. **Prevent Corrupt Data Ingestion:** Isolate and quarantine anomalous records without failing entire clean transactions where possible.
2. **Ensure Clinical Safety:** Fail closed on clinical decision support ambiguities; display explicit abstention notices rather than fabricated or uncalibrated risk scores.
3. **Protect Medical Confidentiality:** Never expose raw stack traces, database schema details, or cleartext PHI in client-facing error payloads.
4. **Comply with RFC 7807:** All API error responses return structured `application/problem+json` envelopes containing standard error codes, human-readable summaries, and tracing correlation IDs.

```json
{
  "type": "https://mind-dm.org/errors/ERR_ING_003_BOUNDS_OUTLIER",
  "title": "Laboratory Observation Physiological Bound Outlier",
  "status": 422,
  "detail": "The uploaded fasting glucose value (1850 mg/dL) exceeds maximum physiological limits (1500 mg/dL).",
  "instance": "/api/v1/ingestion/batches/b7a94f1c/rows/42",
  "code": "ERR_ING_003",
  "correlation_id": "req_8f1a239b_20261107"
}
```

---

## 2. Comprehensive Exception Registry

### Category 1: Ingestion & Data Transformation Exceptions (ING)

| Exception ID | Name & Description | Trigger Condition | Severity | Retry Policy | Compensation / Rollback | User-Facing Message | Audit & Alerting |
|:---|:---|:---|:---:|:---|:---|:---|:---|
| **EXC-ING-001** | `CORRUPT_FILE_PARSE_FAILURE` | File is unreadable, truncated, password-protected, or not valid CSV/JSON/PDF. | `MEDIUM` | `NO_RETRY` | Abort ingestion transaction. Raw file moved to quarantine bucket. | "The selected file could not be parsed. Please verify the file is not corrupted or password-protected." | Log `BATCH_PARSE_FAILED`. Emit Sentry event with file hash. |
| **EXC-ING-002** | `SCHEMA_CONTRACT_MISMATCH` | Mandatory columns missing from lab upload (e.g., missing test name or result value). | `MEDIUM` | `NO_RETRY` | Entire batch marked `FAILED`. Zero rows committed to database. | "File format is missing required columns (Test Name, Result). Please use the standard lab template." | Log `BATCH_SCHEMA_INVALID`. Capture missing headers. |
| **EXC-ING-003** | `PHYSIOLOGICAL_BOUNDS_OUTLIER` | Result value outside hard biological limits (e.g., HbA1c $<3.0\%$ or $>25.0\%$, Glucose $>1500\text{ mg/dL}$). | `HIGH` | `MANUAL_REVIEW` | Faulty row routed to `quarantined_observations`. Valid rows staged. Batch set to `PARTIALLY_QUARANTINED`. | "Row 14 contains an extreme value (HbA1c 28.5%) that was placed in the Quarantine Queue for review." | Log `ROW_QUARANTINED`. Flag row with reason code. |
| **EXC-ING-004** | `UNRECOGNIZED_LAB_UNIT` | Ingestion parser encounters unknown measurement unit (e.g., "mg%", "units", "arb"). | `LOW` | `MANUAL_REVIEW` | Row quarantined until operator maps unit to canonical SI concept. | "Row 22 uses unrecognized unit 'mg%'. Please specify the canonical unit in the Quarantine Manager." | Log `UNIT_MAPPING_REQUIRED`. |
| **EXC-ING-005** | `MISSING_COLLECTION_TIMESTAMP` | Lab report lacks specimen draw timestamp; only has reporting or printing date. | `LOW` | `NO_RETRY` | System auto-substitutes reporting date and sets `FLAG_ESTIMATED_COLLECTION_TIME`. | "Specimen collection time was not provided; reporting time was used as an approximation." | Log `TIMING_APPROXIMATION_FLAGGED`. |
| **EXC-ING-006** | `BATCH_ROLLBACK_TIMEOUT` | User attempts to rollback an ingestion batch after the 24-hour statutory window has lapsed. | `MEDIUM` | `NO_RETRY` | Rollback rejected. Records can only be amended via individual clinician correction. | "Rollback window has expired (24 hours). Individual records must be reviewed or amended by a clinician." | Log `ROLLBACK_WINDOW_EXPIRED`. |

---

### Category 2: Patient Matching & Identity Exceptions (PAT)

| Exception ID | Name & Description | Trigger Condition | Severity | Retry Policy | Compensation / Rollback | User-Facing Message | Audit & Alerting |
|:---|:---|:---|:---:|:---|:---|:---|:---|
| **EXC-PAT-001** | `EXACT_DUPLICATE_DETECTED` | New registration has identical `phone_hash` + `year_of_birth` to an existing active patient. | `HIGH` | `MANUAL_REVIEW` | Registration halts. Form prompts user to merge or enter verified non-duplicate rationale. | "A patient with this phone number and year of birth already exists (P-1024). Review existing record?" | Log `DUPLICATE_CANDIDATE_EVALUATED`. |
| **EXC-PAT-002** | `MERGE_CONCURRENCY_CONFLICT` | Secondary patient record was modified by another user while merge review was open. | `MEDIUM` | `EXP_BACKOFF` (3 attempts, max 1s) | Abort merge transaction. Reload fresh state for clinician review. | "The patient record was updated during review. Please re-open the merge review to inspect latest changes." | Log `CONCURRENCY_CONFLICT`. |
| **EXC-PAT-003** | `INVALID_ABHA_ID_FORMAT` | ABHA ID does not conform to National Health Authority 14-digit format or PHR address pattern. | `LOW` | `NO_RETRY` | Registration proceeds with warning; ABHA field cleared. | "The entered ABHA ID format is invalid. Patient registered without ABHA linking." | Log `ABHA_VALIDATION_FAILED`. |
| **EXC-PAT-004** | `PATIENT_ALREADY_MERGED` | Attempting an operation on a patient record that is already in `MERGED` status. | `MEDIUM` | `NO_RETRY` | System redirects request to primary surviving `patient_id`. | "This record was consolidated into primary record P-1024. Redirecting..." | Log `MERGED_RECORD_ACCESSED`. |

---

### Category 3: 5-Tier Medication & Adherence Exceptions (MED)

| Exception ID | Name & Description | Trigger Condition | Severity | Retry Policy | Compensation / Rollback | User-Facing Message | Audit & Alerting |
|:---|:---|:---|:---:|:---|:---|:---|:---|
| **EXC-MED-001** | `UNMAPPED_COMMERCIAL_BRAND` | Entered Indian commercial brand is absent from RxNorm and national brand catalogs. | `LOW` | `NO_RETRY` | System creates temporary concept with `FLAG_UNMAPPED_BRAND`. Requests active molecule name. | "Brand name not recognized in standard catalog. Please specify active ingredients (e.g., Metformin 500mg)." | Log `UNMAPPED_BRAND_ENTERED`. Queue for terminology curator. |
| **EXC-MED-002** | `TIER_MISALIGNMENT_ERROR` | Attempting to calculate PDC adherence on Tier 1 (Prescription) or Tier 4 (Self-Report) records. | `HIGH` | `NO_RETRY` | Abort PDC calculation. Set adherence metric to `DATA_UNAVAILABLE`. | "Adherence (PDC) requires pharmacy dispensing or refill records. Cannot infer PDC from prescriptions alone." | Log `ILLEGAL_METRIC_TIER_INVOCATION`. |
| **EXC-MED-003** | `PATIENT_THERAPY_DISCORDANCE` | Patient self-reported daily dose (Tier 4) contradicts active doctor prescription (Tier 1). | `MEDIUM` | `NO_RETRY` | Retain both records independently. Render discordance badge on clinician review summary. | "Therapy Discordance: Patient reports taking once daily; active prescription is twice daily." | Log `THERAPY_DISCORDANCE_FLAGGED`. |
| **EXC-MED-004** | `OVERLAPPING_DISPENSING_WINDOWS` | Pharmacy refill logged before previous supply has finished (early refill $<75\%$ interval). | `LOW` | `NO_RETRY` | PDC engine pushes forward start date of new supply (standard adherence convention). | "Early refill detected: Supply window adjusted to prevent artificial adherence inflation." | Log `EARLY_REFILL_ADJUSTED`. |

---

### Category 4: Clinical Decision Support & Prediction Exceptions (CDS)

| Exception ID | Name & Description | Trigger Condition | Severity | Retry Policy | Compensation / Rollback | User-Facing Message | Audit & Alerting |
|:---|:---|:---|:---:|:---|:---|:---|:---|
| **EXC-CDS-001** | `INSUFFICIENT_LONGITUDINAL_DATA` | Patient has $<2$ HbA1c observations in 12 months or longitudinal observation gap $>18\text{ months}$. | `LOW` | `NO_RETRY` | Model engine ABSTAINS from inference. CDS card suppressed or replaced with neutral status. | "Decision Support Abstained: Patient longitudinal laboratory history is insufficient for conformal prediction." | Log `PREDICTION_ABSTAINED_SPARSE_DATA`. |
| **EXC-CDS-002** | `CONFORMAL_COVERAGE_VIOLATION` | Calibration engine fails to achieve $\ge 90\%$ empirical marginal coverage on calibration set. | `CRITICAL` | `NO_RETRY` | Safety interlock engages. Model immediately downgraded to Tier 1 (Shadow-Mode). | "Decision Support Temporarily Unavailable: Model is undergoing re-calibration." | Log `CRITICAL_CONFORMAL_COVERAGE_FAILURE`. Alert ML Ops. |
| **EXC-CDS-003** | `STATUTORY_WATERMARK_MISSING` | UI render engine detects that the non-device statutory disclaimer was removed or hidden via CSS. | `CRITICAL` | `NO_RETRY` | Warning card component crashes intentionally; replaces with blank fallback. | "Display Error: Regulatory notice failed to render. Contact system administrator." | Log `REGULATORY_WATERMARK_ABSENT`. Sentry critical alert. |
| **EXC-CDS-004** | `SHADOW_MODE_LEAKAGE_DETECTED` | Model marked as Tier 1 (Shadow-Mode) attempts to push prediction payload to clinical UI endpoint. | `CRITICAL` | `NO_RETRY` | API Gateway intercepts response and strips prediction fields before forwarding to client. | "No decision support cards available for this patient." | Log `SECURITY_SHADOW_LEAK_INTERCEPTED`. PagerDuty alert. |

---

### Category 5: Security, Tenant & Multi-Tenant Exceptions (SEC)

| Exception ID | Name & Description | Trigger Condition | Severity | Retry Policy | Compensation / Rollback | User-Facing Message | Audit & Alerting |
|:---|:---|:---|:---:|:---|:---|:---|:---|
| **EXC-SEC-001** | `CROSS_TENANT_ACCESS_ATTEMPT` | User attempts to access `patient_id` belonging to a different clinic `tenant_id`. | `CRITICAL` | `NO_RETRY` | PostgreSQL RLS denies row access. Return HTTP 403 Forbidden. Session flagged. | "Access Denied: You do not have permission to view records from another clinic organization." | Log `SECURITY_CROSS_TENANT_VIOLATION`. SIEM high-priority alert. |
| **EXC-SEC-002** | `MFA_VERIFICATION_REQUIRED` | Authenticated user with clinical role attempts clinical API call with `mfa_verified == FALSE`. | `HIGH` | `NO_RETRY` | Return HTTP 403 Forbidden with `code: MFA_REQUIRED`. | "Multi-factor authentication (MFA) is required to access clinical health records. Please enroll TOTP." | Log `MFA_CHALLENGE_REQUIRED`. |
| **EXC-SEC-003** | `BREAK_GLASS_EXPIRED` | Platform Operator attempts to execute query after 60-minute break-glass emergency window has closed. | `HIGH` | `NO_RETRY` | Break-glass session terminates immediately; database connection terminated. | "Emergency break-glass session has expired. Request a new dual-custody authorization." | Log `BREAK_GLASS_SESSION_EXPIRED`. |
| **EXC-SEC-004** | `AUDIT_CHAIN_TAMPER_DETECTED` | Scheduled integrity verification finds SHA-256 HMAC hash break in `audit_blocks` table. | `CRITICAL` | `NO_RETRY` | System enters read-only lockdown for administrative exports. | "System Security Warning: Audit ledger integrity check failed. Administrative exports suspended." | Log `AUDIT_INTEGRITY_TAMPER_ALERT`. Direct notification to DPO. |

---

### Category 6: DPDP Subject Rights & Compliance Exceptions (DPDP)

| Exception ID | Name & Description | Trigger Condition | Severity | Retry Policy | Compensation / Rollback | User-Facing Message | Audit & Alerting |
|:---|:---|:---|:---:|:---|:---|:---|:---|
| **EXC-DPDP-001** | `DPDP_SLA_BREACH_WARNING` | Data Subject Right request has elapsed $>48\text{ hours}$ without administrative completion. | `HIGH` | `IMMEDIATE` | Automated escalation email dispatched to Clinic Admin and Data Protection Officer. | "Statutory Notice: DPDP request #42 has 24 hours remaining to meet legal 72-hour turnaround." | Log `DPDP_SLA_APPROACHING_DEADLINE`. |
| **EXC-DPDP-002** | `ERASURE_RESTRICTED_BY_STATUTE` | Patient requests total erasure of records, but records fall under NMC 3-year medical record retention rule. | `MEDIUM` | `NO_RETRY` | Identifiers (Name, Phone, Address) are permanently anonymized; clinical labs/meds preserved under anonymous hash. | "Under Indian Medical Council Regulations, clinical records must be retained for 3 years. Personal identifiers have been permanently removed." | Log `DPDP_ERASURE_STATUTORY_RETENTION_APPLIED`. |
| **EXC-DPDP-003** | `RESEARCH_ETL_CONSENT_REVOKED` | Patient revokes Purpose C (Research) consent. | `LOW` | `IMMEDIATE` | Research sync job removes patient's de-identified rows from future analytics data marts. | "Research consent successfully withdrawn. Historical data will be excluded from future research extracts." | Log `RESEARCH_CONSENT_REVOKED`. |
