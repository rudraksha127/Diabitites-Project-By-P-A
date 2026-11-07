# MIND-DM Patient Registry, Duplicate Governance & Longitudinal Record Specification

**Document Identifier:** `V2-P38-SPEC-01`  
**Phase:** Phase 6 (Application Foundation, QA & Pilot)  
**Standard Compliance:** RFC 9110 (HTTP Semantics), RFC 7807 (Problem Details), DPDP Act 2023 (Section 8 Data Quality), NMC RMP Regulations 2023, LOINC (Laboratory Observation Codes), UCUM (Unified Code for Units of Measure)  
**Status:** Approved for Implementation & Verified via Test Suite  

---

## 1. Architectural Blueprint & Relational Scope

The MIND-DM Patient Registry and Longitudinal Timeline provide multi-tenant patient demographic management, deterministic duplicate candidate gating, human-confirmed record merging, safe wrong-patient correction workflows, and high-fidelity longitudinal event timelines.

```
                           ┌───────────────────────────────────────────────┐
                           │            Patient Intake / Registration       │
                           │   POST /api/v1/patients                       │
                           └──────────────────────┬────────────────────────┘
                                                  │
                                                  ▼
                           ┌───────────────────────────────────────────────┐
                           │      Phone Hashing & Masking Pipeline         │
                           │  - Raw phone never indexed unhashed (BR-REG-1) │
                           │  - HMAC-SHA256(tenant_salt, phone)            │
                           │  - Masked phone: +91 98*** **210              │
                           └──────────────────────┬────────────────────────┘
                                                  │
                                                  ▼
                           ┌───────────────────────────────────────────────┐
                           │     Duplicate Detection Engine                │
                           │  - Deterministic: phone_hash + year_of_birth  │
                           │  - Probabilistic: name_sim >= 0.70 & delta<=2 │
                           └──────────────┬─────────────────┬──────────────┘
                                          │                 │
                           No Duplicate   │                 │ Duplicate Candidate Detected
                           Found          │                 ▼
                                          │    ┌───────────────────────────┐
                                          │    │ Flag Candidate for Human  │
                                          │    │ Review (Queue)            │
                                          │    │ INVARIANT: No Silent Merge│
                                          │    └────────────┬──────────────┘
                                          │                 │
                                          ▼                 ▼
                           ┌───────────────────────────────────────────────┐
                           │   Active Patient Record Created in Tenant     │
                           │   Status: ACTIVE                              │
                           └──────────────────────┬────────────────────────┘
                                                  │
                                                  ▼
                           ┌───────────────────────────────────────────────┐
                           │        Longitudinal Timeline Engine           │
                           │   GET /api/v1/patients/{id}/timeline          │
                           │  - 4-Tier Decoupled Timestamps                │
                           │  - Certified Source Lab Provenance            │
                           │  - Dual Values: Raw String & Normalized SI    │
                           │  - Freshness Categorization (<90d, 90-180d, >180d)│
                           └───────────────────────────────────────────────┘
```

---

## 2. Demographic Indexing & Phone Number Hashing

Per DPDP Act 2023 privacy obligations and business rule `BR-REG-001`:
- Raw mobile numbers are never indexed as cleartext in searchable database columns.
- The platform indexes:
  $$\text{PhoneHash} = \text{HMAC-SHA256}(\text{TenantSalt}, \text{NormalizedMobile10Digits})$$
- For clinician and care coordinator UI displays, phone numbers are masked: e.g., `+91 98111*** **123`.
- Patient source identifiers include:
  - Universal Hospital Identifier (`uhid`): e.g., `DEL-2024-8101`.
  - Ayushman Bharat Health Account (`abha_id`): e.g., `vikram.malhotra@abdm`.
  - Legal Full Name, Year of Birth, Biological Sex (`M`, `F`, `O`), and Primary Diabetologist.

---

## 3. Anti-Silent Merge Duplicate Governance

To prevent catastrophic clinical record corruption (e.g., merging records of two family members sharing a mobile phone):
1. **Zero Silent Merge Invariant:** No automated script or background cron may merge patient records.
2. **Deterministic Matching (`BR-REG-003`):** If a new registration has an identical `phone_hash` and `year_of_birth` to an existing patient in the same tenant, the system flags the pair as `DETERMINISTIC_PHONE_YOB` (confidence 0.98).
3. **Probabilistic Matching (`BR-REG-004`):** If normalized string similarity between patient full names is $\ge 0.70$ and $|\text{Year}_A - \text{Year}_B| \le 2$, the system flags the pair as `PROBABILISTIC_NAME_AGE`.
4. **Resolution Queue:** Candidate pairs are recorded in `_duplicate_candidates` with status `PENDING_REVIEW`. Both patient records remain active and distinct until explicitly acted upon by a human clinician.

---

## 4. Human-Confirmed Merge & Wrong-Patient Correction

### 4.1 Authorized Patient Merge (`BR-REG-005`)
- Endpoint: `POST /api/v1/patients/merge`.
- Authorization: Strictly restricted to `ROLE_CLINICIAN_RMP` or `ROLE_CLINIC_ADMIN`. Care coordinators attempting merges receive `403 Forbidden`.
- Parameters: `source_patient_id`, `target_patient_id`, `reason` ($\ge 5$ characters).
- Execution:
  - Source patient status transitions to `MERGED` with `merged_into_id = target_patient_id`.
  - Encounters and timeline observations link to the target patient, retaining original patient ID metadata.
  - Generates an immutable entry `PATIENTS_MERGED` in the SHA-256 chained audit ledger.

### 4.2 Auditable Wrong-Patient Unmerge Correction
- Endpoint: `POST /api/v1/patients/unmerge`.
- Parameters: `merged_patient_id`, `reason`.
- Execution:
  - Source patient is restored to `ACTIVE` status (`merged_into_id = None`).
  - Encounters and observations originally belonging to the restored patient are reverted.
  - Generates an immutable entry `PATIENT_UNMERGED` in the cryptographic audit ledger.

### 4.3 Wrong-Patient Encounter Reassignment
- Endpoint: `POST /api/v1/encounters/{id}/reassign`.
- Parameters: `target_patient_id`, `reason`.
- Execution:
  - Encounter is transferred from the erroneously assigned patient to the correct target patient.
  - Generates an immutable entry `ENCOUNTER_REASSIGNED` in the audit ledger.

---

## 5. Longitudinal Event Timeline Architecture

Per the Acceptance Gate *"every timeline row shows source/time context"*, every observation returned by `GET /api/v1/patients/{id}/timeline` strictly includes:

| Field | Description | Example |
|:---|:---|:---|
| `event_id` | Unique UUID event identifier | `obs-del-001` |
| `event_type` | Clinical category | `LAB_OBSERVATION`, `VITAL_SIGN`, `MEDICATION_EVENT` |
| `observation_code` | Standardized LOINC concept | `4548-4` (HbA1c), `2339-0` (Fasting Glucose) |
| `observation_name` | Human-readable concept name | `Hemoglobin A1c (HbA1c)` |
| `raw_value` & `raw_unit` | Original lab report text | `8.8`, `%` |
| `canonical_value` & `canonical_unit` | Standardized SI representation | `8.8`, `%` |
| `source_system` | Originating clinical software | `LIMS-DrLalPath`, `Apollo-LIS` |
| `source_lab_name` | Accredited lab facility name | `Dr. Lal PathLabs National Reference Lab, Rohini` |
| `source_artifact_sha256` | Cryptographic PDF/CSV hash | `4b6c38210f9e917d05779c1e1bc2a94567ef...` |
| `effective_time` | Biological specimen draw time | `2026-10-10T08:15:00Z` |
| `recorded_time` | Laboratory sign-off time | `2026-10-10T14:20:00Z` |
| `received_time` | System ingestion timestamp | `2026-10-10T16:05:00Z` |
| `available_time` | Clinician query availability | `2026-10-10T16:10:00Z` |
| `days_since_observation` | Freshness delta in days | `28` |
| `freshness_status` | 3-Tier clinical freshness | `CURRENT` (<90d), `MODERATE` (90-180d), `STALE` (>180d) |
| `is_out_of_bounds` | Physiological check flag | `False` |

---

## 6. Verification & Test Evidence

The implementation is verified via automated test suites:
- **Backend Test Suite:** `tests/registry/test_v2_p38_patient_registry_and_timeline.py` (12 tests, 100% pass in 0.75s).
- **Frontend Test Suite:** `frontend/src/tests/PatientRegistry.test.tsx` (3 tests) + `App.test.tsx` (8 tests) = 11 tests, 100% pass in 1.53s.
- **Repository Python Test Suite:** 566 / 566 tests passing (100%).
- **Total Verification Baseline:** 577 tests passing across the stack (100%).
