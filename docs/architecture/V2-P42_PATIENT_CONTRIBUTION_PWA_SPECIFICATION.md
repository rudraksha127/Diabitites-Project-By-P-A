# V2-P42: Patient Contribution PWA & Data Governance Specification

**Document Identifier:** `V2-P42-SPEC-01`  
**Phase:** Phase 6 — Application Foundation, QA & Pilot Launch (`V2-P42`)  
**Status:** Approved for Implementation & Audit  
**Author:** MIND-DM Engineering & Clinical Governance  

---

## 1. System Scope & Architecture

The **Patient Contribution PWA** provides an optional, patient-facing digital companion enabling individuals with Type 2 Diabetes Mellitus to log home self-monitoring blood glucose (SMBG) readings, record blood pressure, track Tier 4 medication adherence, securely upload diagnostic lab slips, and control their DPDP Act 2023 privacy consent preferences.

```mermaid
flowchart TD
    subgraph PWA [Cloudflare Pages & Edge CDN]
        UI[Patient Mobile PWA]
        Manifest[Web App Manifest]
        Cache[Offline Local Cache]
    end

    subgraph Backend [Zoho Cloud / Zoho Catalyst - India Sovereign]
        API[FastAPI Gateway]
        Auth[ABAC & Token Guard]
        PortalSvc[PatientPortalService]
        RegSvc[PatientRegistryService]
        MedSvc[MedicationLedgerService]
        Audit[Chained Audit Ledger]
    end

    UI -->|JWT Bearer| API
    API --> Auth
    Auth -->|Assert ABAC self-id| PortalSvc
    PortalSvc -->|Tag PATIENT_REPORTED| RegSvc
    PortalSvc -->|Tier 4 Self-Report| MedSvc
    PortalSvc -->|SHA-256 Checksum| Audit
```

---

## 2. API Contract Inventory

| Method | Endpoint | Authorized Roles | Description | Response Model |
|:---|:---|:---:|:---|:---|
| `GET` | `/api/v1/portal/overview` | Patient Viewer, Clinician, Coordinator | Consolidated personal health dashboard | `PatientPortalOverviewResponse` |
| `POST` | `/api/v1/portal/vitals` | Patient Viewer, Care Coordinator | Submit self-reported SMBG, BP, weight | `PatientVitalsReadingResponse` |
| `GET` | `/api/v1/portal/vitals` | Patient Viewer, Clinician, Coordinator | List historical self-reported readings | `List[PatientVitalsReadingResponse]` |
| `POST` | `/api/v1/portal/medications/adherence` | Patient Viewer | Log Tier 4 medication adherence | `PatientAdherenceLogResponse` |
| `GET` | `/api/v1/portal/medications/adherence` | Patient Viewer, Clinician | List historical adherence events | `List[PatientAdherenceLogResponse]` |
| `POST` | `/api/v1/portal/documents/upload` | Patient Viewer, Care Coordinator | Secure lab PDF or scan upload ($\le 10\text{MB}$) | `PatientDocumentResponse` |
| `GET` | `/api/v1/portal/documents` | Patient Viewer, Clinician | List uploaded diagnostic files | `List[PatientDocumentResponse]` |
| `GET` | `/api/v1/portal/consent` | Patient Viewer, Clinic Admin | Retrieve DPDP Act 2023 consent state | `DpdpConsentPreferences` |
| `POST` | `/api/v1/portal/consent` | Patient Viewer | Update granular consent preferences | `DpdpConsentPreferences` |

---

## 3. Security & Non-Diagnostic Controls

1. **Anti-BOLA / IDOR Verification:**
   ```python
   if actor.has_role(UserRole.ROLE_PATIENT_VIEWER):
       if actor.user_id != patient_id and getattr(actor, "patient_id", None) != patient_id:
           raise PermissionError(f"ABAC Boundary Violation: Patient {actor.user_id} cannot access {patient_id}")
   ```
2. **Approved Non-Diagnostic Language Guard:**
   ```python
   _CAUSAL_REGEX = re.compile(r"\b(caused|causing|because|due to|led to|leads to)\b", re.IGNORECASE)
   ```
   Patient symptom notes and missed-dose rationales containing causal assertions are rejected at API and UI boundaries with HTTP 422 Problem Details.
3. **Prescription-as-Ingestion Rejection:**
   Every self-reported adherence log forces `is_inferred_ingestion = False`. Self-reports never simulate physiological ingestion.
4. **Sovereign Indian Cloud Isolation:**
   - 100% decoupled from AWS.
   - Hosted on Cloudflare Pages and Zoho Cloud / Zoho Catalyst (Chennai & Mumbai).

---

## 4. Acceptance Criteria & Test Matrix

- **AC-P42-01 (Source Provenance):** Self-reported readings must have `source="PATIENT_REPORTED"` and `is_certified_lab=False`.
- **AC-P42-02 (Tier 4 Adherence):** Adherence records must have `evidence_tier="4_SELF_REPORT"` and `is_inferred_ingestion=False`.
- **AC-P42-03 (Document Upload):** Base64 PDF upload must compute SHA-256 hash and reject unsupported extensions.
- **AC-P42-04 (Consent Management):** Granular consent toggles must support modification with audit trail.
- **AC-P42-05 (ABAC Boundary):** Cross-patient access by `ROLE_PATIENT_VIEWER` must return HTTP 403 Forbidden.
- **AC-P42-06 (Statutory Disclaimer):** Watermark must be permanently displayed on all views.

Verified via:
- `tests/portal/test_v2_p42_patient_portal_pwa.py` (9 tests passing)
- `frontend/src/tests/PatientPortal.test.tsx` (5 tests passing)
