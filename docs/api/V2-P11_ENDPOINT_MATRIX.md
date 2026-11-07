# MIND-DM — API Endpoint Matrix & Security Specifications

**Document Identifier:** `V2-P11-MAT-01`  
**Version:** 1.0 (Authoritative Endpoint Registry)  
**Standard Compliance:** RESTful RFC 9110, RFC 7231, OAuth 2.0 Bearer JWT  
**Status:** Approved for Implementation  

---

## 1. Endpoint Registry Overview

All endpoints are served over TLS 1.3 at base path `/api/v1/`. Rate limiting is enforced at the Ingress Gateway, and Row-Level Security (RLS) is applied to all database sessions.

### Security Invariants Enforced
1. **Zero Cleartext PHI in Logs:** Application logging frameworks explicitly scrub authorization headers, patient names, unhashed phone numbers, and clinical note strings.
2. **Idempotency on Mutations:** All `POST` operations creating clinical events (`/vitals`, `/medications`, `/encounters`) support the standard `Idempotency-Key: <UUID>` header to prevent duplicate billing or duplicate lab entries from network retries.
3. **Statutory Watermarking:** All trajectory and CDS responses include the non-device disclaimer in the root response envelope.

---

## 2. Complete Endpoint Security & Operational Matrix

| HTTP Method | Route Path | Controller / Service | Required Role(s) | Policy ID | Rate Limit | Idempotency | Audit Event Triggered | Data Class |
|:---:|:---|:---|:---|:---|:---:|:---:|:---|:---:|
| `POST` | `/auth/login` | `api.auth.login` | Public (Unauthenticated) | None | 10 / min / IP | No | `USER_LOGIN_ATTEMPT` | Sensitive |
| `POST` | `/auth/mfa/challenge` | `api.auth.verify_mfa` | Authenticated (MFA Pending) | `POL-AUT-01` | 5 / min / user | No | `MFA_VERIFIED` | Sensitive |
| `POST` | `/auth/logout` | `api.auth.logout` | Authenticated Users | `POL-AUT-02` | 60 / min | No | `USER_LOGGED_OUT` | Telemetry |
| `GET` | `/patients` | `api.patients.list` | `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR` | `POL-PAT-01` | 120 / min | No | `PATIENT_ROSTER_QUERIED` | PII |
| `POST` | `/patients` | `api.patients.create` | `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR` | `POL-PAT-01` | 30 / min | Yes | `PATIENT_REGISTERED` | PII |
| `GET` | `/patients/{id}` | `api.patients.get` | Clinical Staff (Same Tenant) | `POL-PAT-02` | 120 / min | No | `PATIENT_ACCESSED` | PII / PHI |
| `GET` | `/patients/{id}/timeline` | `api.timeline.get` | `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR` | `POL-PAT-02` | 120 / min | No | `TIMELINE_VIEWED` | PHI |
| `POST` | `/patients/{id}/vitals` | `api.observations.vitals` | `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR` | `POL-OBS-01` | 60 / min | Yes | `VITALS_RECORDED` | PHI |
| `GET` | `/observations/{id}/provenance` | `api.observations.provenance`| Clinical Staff (Same Tenant) | `POL-OBS-02` | 120 / min | No | `PROVENANCE_INSPECTED` | PHI |
| `POST` | `/patients/{id}/medications`| `api.medications.log` | `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR` | `POL-MED-01` | 60 / min | Yes | `MEDICATION_EVENT_LOGGED` | PHI |
| `GET` | `/patients/{id}/medications`| `api.medications.list` | Clinical Staff (Same Tenant) | `POL-MED-02` | 120 / min | No | `MEDICATION_LEDGER_VIEWED`| PHI |
| `POST` | `/patients/merge` | `api.patients.merge` | `ROLE_CLINICIAN_RMP`, `ROLE_CLINIC_ADMIN` | `POL-MRG-01` | 10 / min | Yes | `PATIENTS_MERGED` | PII / PHI |
| `POST` | `/ingestion/batches` | `api.ingestion.upload` | `ROLE_CARE_COORDINATOR`, `ROLE_CLINIC_ADMIN` | `POL-ING-01` | 20 / min | Yes | `BATCH_UPLOADED` | PHI |
| `POST` | `/ingestion/batches/{id}/rollback`| `api.ingestion.rollback` | `ROLE_CARE_COORDINATOR`, `ROLE_CLINIC_ADMIN` | `POL-ING-02` | 10 / min | Yes | `BATCH_REVERTED` | Audit |
| `POST` | `/cds/evaluate` | `api.cds.evaluate` | `ROLE_CLINICIAN_RMP` Only | `POL-CDS-01` | 60 / min | No | `CDS_EVALUATED` | PHI |
| `POST` | `/cds/warnings/{id}/ack` | `api.cds.acknowledge` | `ROLE_CLINICIAN_RMP` Only | `POL-CDS-02` | 60 / min | Yes | `CDS_WARNING_ACKNOWLEDGED` | PHI |
| `POST` | `/encounters/{id}/sign` | `api.encounters.sign` | `ROLE_CLINICIAN_RMP` Only | `POL-CLN-01` | 30 / min | Yes | `ENCOUNTER_SIGNED` | PHI |
| `GET` | `/admin/audit-log` | `api.audit.list` | `ROLE_CLINIC_ADMIN` Only | `POL-AUD-01` | 30 / min | No | `AUDIT_LOG_EXPORTED` | Audit |
| `POST` | `/privacy/requests` | `api.privacy.create` | `ROLE_CLINIC_ADMIN` Only | `POL-DPO-01` | 10 / min | Yes | `DPDP_REQUEST_LOGGED` | PII |
| `POST` | `/privacy/requests/{id}/erase` | `api.privacy.execute_erase` | `ROLE_CLINIC_ADMIN` Only | `POL-DPO-02` | 5 / min | Yes | `DPDP_ERASURE_FULFILLED` | PII |
