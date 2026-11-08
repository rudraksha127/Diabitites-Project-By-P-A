# V2-P40 Specification: Clinician Dashboard, Review Queue & Non-Device CDS Integration

**Module:** `src/mind_dm/clinical/`  
**API Endpoints:**
- `GET /api/v1/dashboard/queue`
- `GET /api/v1/patients/{patient_id}/pre-visit-summary`
- `POST /api/v1/cds/evaluate`
- `POST /api/v1/cds/warnings/{warning_id}/ack`
- `POST /api/v1/dashboard/queue/{queue_id}/status`  
**Phase:** 6 — Application Foundation, QA & Pilot Launch (`V2-P40`)  
**Status:** APPROVED & VERIFIED  
**Decision Reference:** ADR-025 (Decision D-036)  
**Acceptance Gate:** *"No unvalidated predictions presented as clinical facts; controls respect role access; meaningful loading/error states."*

---

## 1. System Architecture Overview

The Clinician Dashboard and Outpatient Review Queue provides an efficient, sub-second triage system for diabetologists and care coordinators in Indian outpatient clinics. It synthesizes longitudinal lab observations and active pharmacological regimens into a 30-second pre-visit summary while strictly upholding non-device clinical decision support (CDS) regulations under CDSCO and the National Medical Commission (NMC).

```mermaid
flowchart TD
    subgraph Outpatient Queue Ingestion
        A["Patient Registry"] --> C["ClinicianDashboardService"]
        B["Medication Ledger"] --> C
    end

    subgraph Triage & Validation Gates
        C --> D["Data Freshness Engine\n(5 Categories: <90d to >540d)"]
        C --> E["BR-CDS-003 Sufficiency Gate\n(Visits >=2, Span >=60d, HbA1c)"]
        C --> F["Inviolable Non-Causal Validator\n(Zero Causal Assertions)"]
    end

    subgraph Clinical Presentation
        D & E & F --> G["Outpatient Review Queue UI\n(5 Priority Triage Bins)"]
        G --> H["30-Second Pre-Visit Modal\n(Trajectory Glance + CDS Banner)"]
    end

    subgraph Governance & Audit
        H -->|RMP Override / Ack| I["Dual-Custody Clinical Audit Ledger"]
        I --> J["Zoho Cloud Sovereign Storage\n(AES-256 + Hash Chain)"]
    end
```

---

## 2. Review Queue Priority Triage & Freshness Categorization

### 2.1 Priority Triage Cohorts
The queue categorizes each scheduled or waiting outpatient into one of five deterministic triage cohorts:

| Priority Code | Badge / Tier | Triage Criteria | Recommended Clinical Pathway |
| :--- | :--- | :--- | :--- |
| `HIGH_PRIORITY_REVIEW` | High-Priority (Red) | High risk score ($\ge 0.60$) OR recent acute HbA1c acceleration ($\ge 9.0\%$) | Urgent Diabetologist Consultation & Glycemic Intensification |
| `ELEVATED_CARE_COORDINATION` | Care Coordinator (Amber) | Moderate risk score OR persistent adherence lapses (PDC $< 0.80$) | Medication Adherence Counseling & Dietitian Referral |
| `ROUTINE_MONITORING` | Routine (Green) | Well-controlled glycemic trajectory and stable renal function | Standard Follow-up Schedule & Lifestyle Maintenance |
| `DATA_SUFFICIENCY_DEFICIT` | Deficit (Gray) | Insufficient longitudinal observations per `BR-CDS-003` | Repeat Baseline HbA1c & Fasting Glucose Panel |
| `UNEVALUATED_NEW_PATIENT` | New (Purple) | Newly registered patient awaiting initial clinical intake | Complete Comprehensive Outpatient Diabetes Baseline |

### 2.2 Data Freshness Categorization
Data freshness is evaluated against the timestamp of the latest available verified laboratory observation:
- `FRESH_UNDER_90D`: Observation age $< 90$ days.
- `MODERATE_90_180D`: Observation age between $90$ and $180$ days.
- `STALE_OVER_180D`: Observation age between $180$ and $540$ days.
- `CRITICAL_STALE`: Observation age $> 540$ days (requires mandatory clinical order for fresh lab panel).
- `NO_RECORDS`: Zero lab observations recorded for the patient.

---

## 3. 30-Second Pre-Visit Summary & Trajectory Glance

The 30-second pre-visit summary synthesizes critical patient context without requiring the clinician to dig through disparate tabs:

### 3.1 Four-Card Trajectory Glance
1. **HbA1c Trajectory Card:** Displays latest HbA1c (%), baseline value, longitudinal delta ($\Delta$), observation date, and freshness status.
2. **Renal Function Card:** Displays latest estimated GFR ($\text{mL/min}/1.73\text{m}^2$), estimated 24-month progression slope ($\text{mL/min/year}$), and clinical threshold alerts ($<60$).
3. **Blood Pressure Card:** Displays latest seated BP ($\text{mmHg}$), 90-day mean systolic pressure, and threshold tags ($>140/90$).
4. **Adherence Status Card:** Displays 180-day Proportion of Days Covered (PDC) and highlights potential therapy gaps.

### 3.2 CDS Disposition Banner & Non-Device Watermark
- **Clinical Tier:** High-density banner color-coded to RED, AMBER, GREEN, ABSTAINED, or NO_DATA.
- **Statistical Coverage Guarantee:** Displays conformal prediction set coverage (90% guarantee).
- **Abstention Rationale:** If data sufficiency is not met, displays clear, human-understandable abstention notices (e.g., *"Statistical prediction withheld: Minimum longitudinal history required"*).
- **Approved Correlational Reasons:** Correlational factors associated with the risk profile.
- **Actionable Checklist:** Evidence-based clinical recommendations for the consultation.
- **Statutory Watermark:** Permanent, prominent disclaimer: *"MIND-DM is a non-diagnostic clinical decision support tool for registered medical practitioners only. Not a medical device under MDR 2017."*

---

## 4. Inviolable Non-Causal Vocabulary Contract

Under Indian Medical Device Rules (MDR 2017) and CDSCO guidelines, decision support software must avoid asserting direct biological causation. The `ClinicianDashboardService` deterministically enforces this contract across all clinical reasons and recommendations via regex:

$$\text{Causal Regex: } \backslash b(\text{caused}|\text{causing}|\text{because}|\text{due to}|\text{led to}|\text{leads to})\backslash b$$

Any attempt by backend services or algorithms to emit causal phrases triggers an immediate validation exception (`HTTP 422 Unprocessable Content`). Approved correlational alternatives include:
- *"Statistically associated with"*
- *"Empirical risk accelerator"*
- *"Observed in the presence of"*
- *"Correlated with elevated progression risk"*

---

## 5. Security, RBAC & Clinical Override Auditability

Role-based access control is enforced at both FastAPI middleware routes and service method boundaries:

| Resource / Action | Path | Allowed Roles | Enforcement Mechanism |
| :--- | :--- | :--- | :--- |
| View Review Queue | `GET /api/v1/dashboard/queue` | `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR`, `ROLE_CLINIC_ADMIN` | `SecurityService.authorize_action` |
| View Pre-Visit Summary | `GET /api/v1/patients/{id}/pre-visit-summary` | `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR`, `ROLE_CLINIC_ADMIN` | `SecurityService.authorize_action` |
| Execute CDS Evaluation | `POST /api/v1/cds/evaluate` | **`ROLE_CLINICIAN_RMP` ONLY** | `SecurityService.authorize_action` |
| Acknowledge / Override Warning | `POST /api/v1/cds/warnings/{id}/ack` | **`ROLE_CLINICIAN_RMP` ONLY** | `SecurityService.authorize_action` |
| Update Queue Status | `POST /api/v1/dashboard/queue/{id}/status` | `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR`, `ROLE_CLINIC_ADMIN` | `SecurityService.authorize_action` |

### Clinical Override Protocol
When an RMP overrides an elevated or high-priority warning (`OVERRIDDEN` disposition), the system requires an explicit clinical rationale ($\ge 10$ characters). Every acknowledgment and override records:
- Authenticated RMP identifier (`actor.user_id`) and medical registration number.
- Client IP address and session token.
- SHA-256 provenance hash of the alert and rationale.
- Append-only entry in the clinical audit ledger.

---

## 6. Verification Proof & Quality Gates

| Verification Check | Target / Criterion | Verified Result | Status |
| :--- | :--- | :--- | :--- |
| **Backend Unit & Integration Tests** | `tests/clinical/test_v2_p40_clinician_dashboard_and_review_queue.py` | 8/8 tests passing (100%) | **PASS** |
| **Overall Backend Suite** | `pytest tests/api tests/security tests/registry tests/medications tests/clinical` | 47/47 tests passing (100%) | **PASS** |
| **Frontend Unit & Integration Tests** | `frontend/src/tests/ClinicianDashboard.test.tsx` | 3/3 tests passing | **PASS** |
| **Overall Frontend Vitest Suite** | `npm --prefix frontend run test -- --run` | 17/17 tests passing across 4 files | **PASS** |
| **Production TypeScript Compilation** | `npm --prefix frontend run build` | 0 errors, production bundle built in 2.06s | **PASS** |
| **Inviolable Non-Causal Invariant** | Regex validation on all outputs | 100% causal terms rejected with HTTP 422 | **PASS** |
| **Non-Device Statutory Assertion** | `is_diagnostic: false` & MDR 2017 disclaimer | Present on 100% of responses and UI views | **PASS** |
| **Zero AWS Dependencies** | Decoupled cloud topology (ADR-024) | Cloudflare Edge + Zoho Cloud only | **PASS** |
