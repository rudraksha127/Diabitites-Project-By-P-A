# V2-P41 Specification: Clinical Review, Followup and Audit Architecture

**Module:** `src/mind_dm/clinical/`  
**API Endpoints:**
- `POST /api/v1/clinical/reviews/disposition`
- `GET /api/v1/clinical/reviews/{review_id}`
- `GET /api/v1/patients/{patient_id}/clinical-reviews`
- `GET /api/v1/clinical/reviews/{review_id}/export`  
**Phase:** 6 — Application Foundation, QA & Pilot Launch (`V2-P41`)  
**Status:** APPROVED & VERIFIED  
**Decision Reference:** ADR-026 (Decision D-037)  
**Acceptance Gate:** *"Only authorized clinician role can perform clinical disposition; no automated treatment action."*

---

## 1. System Architecture Overview

The MIND-DM Clinical Review, Followup and Audit subsystem implements the core consultation workflow where human physicians interact with assistive machine learning decision support. It establishes an unbreachable separation between algorithmic predictions and human medical orders, enforcing the **NMC Code of Medical Ethics (2023)** and **CDSCO Medical Device Rules (MDR 2017)**.

```mermaid
flowchart TD
    subgraph Algorithmic Inference Layer
        A["Non-Device CDS Engine"] -->|Generate Snapshot| B["ModelOutputSnapshot\n(Tier, Risk, Conformal Set, Non-Causal Explanation)"]
    end

    subgraph Clinician Interaction & State Machine
        B --> C["ClinicalReviewDispositionModal\n(Treating RMP UI)"]
        C -->|Acknowledge| D["ACKNOWLEDGED -> COMPLETED"]
        C -->|Defer Action| E["DEFERRED -> DEFERRED_PENDING_LABS"]
        C -->|Dismiss Notice| F["DISMISSED (Requires >=10 chars rationale)"]
        C -->|Clinical Override| G["OVERRIDDEN (Requires >=10 chars rationale)"]
    end

    subgraph Governance & Audit Ledger
        D & E & F & G --> H["HumanClinicalAction\n(RMP Reg No, Notes, Recall Window, Action Items)"]
        B & H --> I["Dual-Record ClinicalReviewRecord"]
        I --> J["SHA-256 Provenance Chaining"]
        J --> K["Append-Only Clinical Audit Ledger\n(Zoho Cloud Sovereign Vault)"]
        I --> L["ClinicalReviewExportReport\n(Certified Statutory Signoff)"]
    end
```

---

## 2. Clinical Disposition State Machine

The review workflow transitions through four explicit disposition paths:

| Disposition Action | Target State | Outpatient Queue Impact | Mandatory Preconditions |
| :--- | :--- | :--- | :--- |
| `ACKNOWLEDGED` | `COMPLETED` | Queue status marked `COMPLETED` | Physician accepts assistive guidance and selects follow-up recall interval. |
| `DEFERRED` | `DEFERRED_PENDING_LABS` | Queue status updated to `IN_CONSULTATION` | Postpones therapeutic decision; requires selecting recall interval (e.g. 2 Weeks) and diagnostic orders (e.g. `ORDER_RENAL_PROFILE`). |
| `DISMISSED` | `DISMISSED` | Queue status marked `COMPLETED` | Alert deemed clinically non-applicable; **strictly requires clinical rationale $\ge 10$ characters**. |
| `OVERRIDDEN` | `OVERRIDDEN` | Queue status marked `COMPLETED` | Contrary clinical judgment overrides algorithm; **strictly requires clinical justification $\ge 10$ characters**. |

---

## 3. Model Output vs. Human Clinical Action Separation

To ensure absolute forensic integrity and legal compliance, model predictions and human actions are stored in strictly segregated sub-objects within each `ClinicalReviewRecord`:

### 3.1 `ModelOutputSnapshot`
- `evaluation_id`: UUID of the mathematical inference run.
- `model_version`: Immutable string identifying the model artifact (`v2.0-parsimonious-champion`).
- `clinical_tier`: Red, Amber, Green, or Abstained.
- `calibrated_risk_score`: Calibrated posterior probability (or `null` if abstained).
- `conformal_prediction_set`: Prediction set guarantee (e.g. `[1]` or `[0, 1]`).
- `conformal_confidence_level`: 90% statistical coverage.
- `data_sufficiency_status`: Deterministic status under `BR-CDS-003`.
- `approved_explanation`: Correlational text explaining risk factors.
- `recommended_pathway`: Evidence-based clinical guidelines.
- `is_diagnostic`: Permanently hardcoded to `False`.

### 3.2 `HumanClinicalAction`
- `disposition`: `ACKNOWLEDGED`, `DEFERRED`, `DISMISSED`, or `OVERRIDDEN`.
- `clinician_id`: Authenticated RMP unique identifier (`actor.user_id`).
- `clinician_name`: Treating physician's display name.
- `clinician_registration_no`: State Medical Council or National Medical Commission registration number.
- `clinical_rationale`: Justification provided for overrides or dismissals.
- `clinical_impression_notes`: Progress notes and consultation impressions.
- `followup_interval`: Recall window (`WEEKS_2`, `MONTH_1`, `MONTHS_3`, `MONTHS_6`, `ROUTINE_ANNUAL`, `AS_NEEDED_PRN`).
- `followup_actions`: Structured checklist of 9 evidence-based orders.
- `recorded_at`: ISO 8601 UTC timestamp.
- `client_ip`: Remote client IP address for non-repudiation.

---

## 4. Structured Follow-Up Action Catalog

Physicians select from 9 standardized evidence-based orders:
1. `ORDER_REPEAT_HBA1C`: Order repeat HbA1c panel.
2. `ORDER_RENAL_PROFILE`: Order renal function (eGFR, serum creatinine, urine ACR).
3. `ORDER_LIPID_PANEL`: Order fasting lipid profile.
4. `MEDICATION_ADHERENCE_COUNSELING`: Dedicated care coordinator adherence outreach.
5. `DIETITIAN_NUTRITION_REFERRAL`: Medical nutrition therapy consultation.
6. `OPHTHALMOLOGY_FUNDUS_EXAM`: Annual diabetic retinopathy screening.
7. `DIABETIC_FOOT_ASSESSMENT`: Comprehensive foot examination and monofilament testing.
8. `HOME_GLUCOSE_MONITORING_SMBG`: Structured self-monitoring blood glucose protocol.
9. `LIFESTYLE_EXERCISE_GUIDANCE`: Aerobic and resistance exercise prescription.

---

## 5. Security & Verification Proof Matrix

| Acceptance Check | Validator / Target | Observed Outcome | Status |
| :--- | :--- | :--- | :--- |
| **RMP-Only Disposition Access** | `tests/clinical/test_v2_p41_clinical_review_followup_and_audit.py` | Care Coordinator and Admin receive HTTP 403 Forbidden | **PASS** |
| **Override Rationale Enforcement** | `test_rmp_clinical_override_requires_rationale` | Empty or $<10$ chars rationale fails with HTTP 422 | **PASS** |
| **Dismissal Rationale Enforcement**| `test_rmp_clinical_dismissal_requires_rationale` | Empty or $<10$ chars rationale fails with HTTP 422 | **PASS** |
| **Non-Causal Language Enforcement**| `test_inviolable_non_causal_contract_enforced_on_notes` | Causal terms ('caused', 'due to') rejected with HTTP 422 | **PASS** |
| **Model vs. Human Duality** | `test_rmp_can_record_clinical_acknowledgment` | Model snapshot and human action stored separately | **PASS** |
| **Cryptographic Provenance Hash** | SHA-256 tamper-evident calculation | 64-char hexadecimal hash chained in audit log | **PASS** |
| **Official Consultation Export** | `test_export_clinical_review_consultation_report` | Export contains patient UHID, RMP signoff, and disclaimer | **PASS** |
| **Multi-Tenant Boundary Guard** | `test_cross_tenant_isolation_on_clinical_reviews` | Cross-tenant access denied with HTTP 404 | **PASS** |
| **Frontend Unit & Integration Tests**| `frontend/src/tests/ClinicalReviewDisposition.test.tsx` | 4/4 Vitest tests passing | **PASS** |
| **Production TypeScript Build** | `npm --prefix frontend run build` | 0 errors, bundle compiled in 2.10s | **PASS** |
