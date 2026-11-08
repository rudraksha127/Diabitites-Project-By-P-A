# ADR-027: Optional Patient Contribution PWA, Data Governance & DPDP Consent Management

**Decision Identifier:** `D-038`  
**Status:** Approved  
**Date:** 2026-11-08  
**Context Phase:** Phase 6 — Application Foundation, QA & Pilot Launch (`V2-P42`)  
**Regulatory Standard:** US FDA Section 520(o)(1)(E), CDSCO Medical Device Rules 2017, Digital Personal Data Protection (DPDP) Act 2023, National Medical Commission (NMC) Regulations  
**Decoupled Infrastructure Mandate:** 100% Decoupled from AWS. Frontend on Cloudflare Pages & Edge CDN; Backend on Zoho Cloud / Zoho Catalyst (Chennai & Mumbai Sovereign Data Centers).

---

## 1. Context & Clinical Problem Statement

In chronic Type 2 Diabetes Mellitus (T2DM) outpatient management, patient self-monitoring blood glucose (SMBG), capillary blood pressure logs, and between-visit medication compliance represent invaluable contextual signals for treating physicians. However, traditional patient-facing health portals suffer from fatal clinical and architectural hazards:
1. **Unvalidated Algorithmic Advice & Self-Diagnosis:** Portals that display raw risk predictions or automated insulin titration advice to patients violate FDA 520(o) and CDSCO MDR 2017, triggering acute patient anxiety or hazardous unauthorized drug escalation.
2. **Conflation of Patient Reports with Certified Labs:** Ingesting patient self-reported SMBG directly into EHR lab tables without source provenance risks corrupting clinical decision-making.
3. **Prescription-as-Ingestion Fallacy:** Assuming an issued prescription equals biological consumption introduces false therapeutic failure assumptions.
4. **Data Sovereignty & Privacy Exposure:** Patient uploads of diagnostic slips without explicit DPDP Act 2023 consent tracking or hosted outside sovereign Indian territory violate Section 16 of the DPDP Act 2023.

---

## 2. Decision Formulation & Invariants

We institutionalize the **MIND-DM Patient Contribution PWA & Data Governance Architecture** under the following non-negotiable invariants:

### Invariant 1: Source Provenance Segregation (`PATIENT_REPORTED`)
All patient-contributed measurements (SMBG, BP, pulse, weight, symptoms) are permanently tagged:
$$\text{source} = \text{"PATIENT\_REPORTED"}, \quad \text{is\_certified\_lab} = \text{False}, \quad \text{review\_status} = \text{"PENDING\_CLINICAL\_REVIEW"}$$
Patient observations are stored in segregated queues and displayed on clinician timelines with distinct visual badges, preventing any conflation with accredited NABL/CAP laboratory reports.

### Invariant 2: Tier 4 Medication Semantics (`4_SELF_REPORT`)
Patient-reported adherence logs are strictly categorized under Tier 4 of the 5-Tier Semantic Hierarchy (`evidence_tier = "4_SELF_REPORT"`). In accordance with ADR-005 and ADR-023, self-reported intake strictly maintains:
$$\text{is\_inferred\_ingestion} = \text{False}$$
Self-report reflects patient recall, not verified physiological ingestion.

### Invariant 3: Zero Autonomous Advice & Permanent Non-Device Watermarking
Under no circumstances does the Patient PWA render predictive risk trajectories, diagnostic classifications, or automated titration recommendations. Every screen displays the mandatory statutory watermark:
> *"MIND-DM Patient Companion is an informational companion for personal tracking and communication with your doctor. It does NOT provide diagnosis, emergency triaging, or treatment changes. Always consult your Registered Medical Practitioner (RMP) before altering any medications."*

### Invariant 4: Secure Document Ingestion & SHA-256 Provenance
Patient-uploaded lab slips and scans are strictly screened:
- Maximum file size: $10\text{ MB}$ ($10,485,760\text{ bytes}$).
- Permitted MIME types: `application/pdf`, `image/jpeg`, `image/png`, `image/webp`.
- Deterministic 64-character SHA-256 provenance checksum computed upon ingestion.
- Stored exclusively in Zoho Cloud Sovereign Indian Vault (Chennai/Mumbai).

### Invariant 5: DPDP Act 2023 Granular Consent Management
Implements four discrete consent purposes:
- **Purpose A (Direct Clinical Care):** Mandatory for outpatient record keeping and RMP consultation under NMC guidelines.
- **Purpose B (Care Reminders):** Optional toggle for automated quarterly testing alerts and visit reminders via SMS/WhatsApp.
- **Purpose C (Anonymized Research):** Optional toggle for de-identified research cohort contribution.
- **Caregiver Access:** Designated family viewing permission with masked phone numbers.
- Withdrawable anytime with tamper-evident audit logging.

### Invariant 6: Strict ABAC Tenant & User Isolation
Users with role `ROLE_PATIENT_VIEWER` are cryptographically pinned to their own patient ID. Cross-patient reads or writes unconditionally fail with HTTP 403 Forbidden and generate an audit security log.

---

## 3. Sovereign Cloud Topology

- **Frontend:** Responsive Progressive Web App (PWA) with service worker and Web App Manifest (`manifest.webmanifest`) distributed via **Cloudflare Pages & Edge CDN** across Indian Points of Presence (Mumbai, Delhi, Chennai, Bengaluru, Kolkata, Hyderabad).
- **Backend & Database:** Modular monolith REST API running on **Zoho Cloud (Zoho Catalyst)** with PostgreSQL Row-Level Security (RLS) located within sovereign Indian data centers (Chennai & Mumbai).
- **Zero AWS Footprint:** No dependencies on AWS S3, Cognito, Lambda, or CloudWatch.

---

## 4. Consequences & Verification

- **Positive:**
  - Empowered patients can log SMBG and adherence directly between 3-month clinic visits.
  - Zero risk of regulatory non-compliance under FDA 520(o) / CDSCO MDR 2017.
  - Indian data privacy compliance guaranteed under DPDP Act 2023.
- **Negative / Trade-offs:**
  - Patient self-reports require explicit physician review before affecting CDS risk assessments.
- **Verification Evidence:**
  - 9 Python pytest tests in `tests/portal/test_v2_p42_patient_portal_pwa.py` passing (100%).
  - 5 Vitest tests in `frontend/src/tests/PatientPortal.test.tsx` passing (100%).
  - Total automated suite: 616 tests passing repository-wide.
