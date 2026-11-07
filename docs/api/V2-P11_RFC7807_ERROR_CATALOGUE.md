# MIND-DM — RFC 7807 Error Response & Problem Details Catalog

**Document Identifier:** `V2-P11-ERR-01`  
**Version:** 1.0 (Authoritative API Error Standard)  
**Standard Compliance:** IETF RFC 7807 (Problem Details for HTTP APIs), RFC 9110  
**Status:** Approved for Implementation  

---

## 1. RFC 7807 Envelope Specification

All non-2xx error responses from the MIND-DM API conform strictly to the RFC 7807 Problem Details standard with `Content-Type: application/problem+json`.

```json
{
  "type": "https://mind-dm.org/errors/ERR_<code>",
  "title": "<Short Human-Readable Summary>",
  "status": 422,
  "detail": "<Specific Context-Rich Explanation Without Sensitive PHI>",
  "instance": "<Request URI Path>",
  "code": "ERR_<DOMAIN>_<SEQ>",
  "correlation_id": "req_<timestamp>_<uuid8>",
  "invalid_params": []
}
```

### Mandatory Invariants
1. **Zero Cleartext PHI in Error Messages:** Error details must never reflect back unencrypted patient names, unhashed phone numbers, or doctor clinical notes.
2. **Deterministic Error Codes:** Error codes remain stable across API versions; client UI logic branches on `code` rather than HTTP status code alone.
3. **Correlation ID:** Every error includes a unique tracing correlation ID logged in both application telemetry and audit sinks.

---

## 2. Comprehensive API Error Code Taxonomy

### Category 1: Authentication & Multi-Tenant Authorization (AUTH / TENANT)

| Error Code | HTTP Status | Title | Trigger Condition | Frontend Recovery Action |
|:---|:---:|:---|:---|:---|
| `ERR_AUTH_001` | 401 | Invalid Credentials | Email and password do not match any active user. | Display "Invalid email or password." |
| `ERR_AUTH_002` | 401 | Token Expired | JWT access token elapsed $>15\text{ minutes}$. | Client triggers refresh token flow. |
| `ERR_AUTH_003` | 403 | MFA Challenge Required | User authenticated but TOTP verification pending. | Redirect user to `/auth/mfa-verify`. |
| `ERR_AUTH_004` | 403 | Insufficient Permissions | User role lacks required ABAC policy. | Display "Action restricted to clinical practitioners." |
| `ERR_TENANT_001` | 403 | Cross-Tenant Access Denied | Query attempted on entity outside caller's tenant. | Display "Access Denied." Emit critical security audit event. |

---

### Category 2: Patient Matching & Identity (PAT)

| Error Code | HTTP Status | Title | Trigger Condition | Frontend Recovery Action |
|:---|:---|:---:|:---|:---|
| `ERR_PAT_001` | 409 | Duplicate Patient Detected | Deterministic match on phone hash + year of birth. | Open Duplicate Resolution Modal with candidate comparison. |
| `ERR_PAT_002` | 422 | Invalid Phone Format | Mobile number does not conform to Indian 10-digit format (`^[6-9]\d{9}$`). | Highlight mobile field: "Enter a valid 10-digit Indian phone number." |
| `ERR_PAT_003` | 422 | Missing Clinical Consent | Intake submitted without mandatory Purpose A consent. | Highlight checkbox: "Clinical care consent is required to register." |
| `ERR_PAT_004` | 404 | Patient Not Found | Patient UUID does not exist within active tenant. | Display "Patient record not found or has been merged." |
| `ERR_PAT_005` | 409 | Patient Already Merged | Attempted write on patient with status `MERGED`. | Redirect client to surviving primary `patient_id`. |

---

### Category 3: Clinical Observations & Physiological Bounds (OBS)

| Error Code | HTTP Status | Title | Trigger Condition | Frontend Recovery Action |
|:---|:---|:---:|:---|:---|
| `ERR_OBS_001` | 422 | Physiological Bound Outlier | HbA1c $<3\%$ or $>25\%$; Glucose $<10$ or $>1500\text{ mg/dL}$. | Highlight input in red: "Entered value is outside physiological human limits." |
| `ERR_OBS_002` | 422 | Blood Pressure Inversion | Systolic BP $\le$ Diastolic BP. | Inline error: "Systolic BP must exceed Diastolic BP by at least 10 mmHg." |
| `ERR_OBS_003` | 422 | Chronological Inversion | Specimen collection time is in the future. | Inline error: "Collection time cannot be in the future." |
| `ERR_OBS_004` | 404 | Observation Provenance Missing | Raw lab document artifact missing or purged. | Display "Source lab PDF unavailable. Manual transcription record." |

---

### Category 4: 5-Tier Medication Intelligence (MED)

| Error Code | HTTP Status | Title | Trigger Condition | Frontend Recovery Action |
|:---|:---|:---:|:---|:---|
| `ERR_MED_001` | 422 | Invalid Medication Tier | Event tier omitted or not in range 1 to 5. | Force tier selection dropdown. |
| `ERR_MED_002` | 422 | Missing Dispensing Days Supply | Tier 2 (`DISPENSING`) event submitted without `days_of_supply`. | Highlight field: "Days of supply is required for pharmacy dispensing records." |
| `ERR_MED_003` | 400 | PDC Calculation Inapplicable | Attempted PDC calculation on patient with zero Tier 2 records. | Return `status: DATA_UNAVAILABLE`. Do not impute 0% or 100%. |

---

### Category 5: Batch Ingestion & Rollback (ING)

| Error Code | HTTP Status | Title | Trigger Condition | Frontend Recovery Action |
|:---|:---|:---:|:---|:---|
| `ERR_ING_001` | 400 | Unreadable Batch File | File corrupted, password-protected, or $>25\text{MB}$. | Display "File unreadable. Please check file format and size." |
| `ERR_ING_002` | 422 | Mandatory Columns Missing | CSV missing 'Test Name' or 'Result' headers. | Display "Missing required columns: Test Name, Result." |
| `ERR_ING_003` | 400 | Rollback Window Expired | User attempts rollback $>24\text{ hours}$ after commit. | Display "Rollback window has expired. Records must be amended individually." |
| `ERR_ING_004` | 409 | Batch Already Reverted | Attempted rollback on batch already in `REVERTED` state. | Disable rollback button; display "Batch has already been reverted." |

---

### Category 6: Clinical Decision Support & Prediction (CDS)

| Error Code | HTTP Status | Title | Trigger Condition | Frontend Recovery Action |
|:---|:---|:---:|:---|:---|
| `ERR_CDS_001` | 200 | Prediction Abstained | Historical observations insufficient for conformal guarantee. | Note: Returns HTTP 200 with `status: ABSTAINED_SPARSE_DATA`. |
| `ERR_CDS_002` | 503 | Calibration Service Unavailable | Conformal coverage monitor detects model drift. | Display neutral trajectory; suppress decision support card. |
| `ERR_CDS_003` | 403 | Shadow Mode Leak Prevention | Shadow model attempted direct push to UI. | API gateway suppresses payload; returns empty warnings array. |
