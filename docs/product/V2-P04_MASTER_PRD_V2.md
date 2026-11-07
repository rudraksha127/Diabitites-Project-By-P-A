# MIND-DM — Master Product Requirements Document (PRD v2.0)

**Document Identifier:** `V2-P04-PRD-01`  
**Version:** 2.0 (Authoritative Product Specification)  
**Date:** 2026-11-07  
**Product Name:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Status:** Approved for Engineering Implementation  

---

## 1. Product Summary & Strategic Thesis

### 1.1 Product Summary
MIND-DM is an India-first, clinician-facing longitudinal intelligence and decision-support platform designed for outpatient diabetology and endocrinology practices. The platform aggregates, standardizes, and visualizes multi-year laboratory trajectories, pharmacy refill/dispensing events, and clinical encounters into a unified, high-density timeline. It pairs objective medication adherence analytics (Proportion of Days Covered) with non-device, conformal prediction risk indicators, enabling treating physicians to rapidly identify true glycemic deterioration versus adherence gaps in 6–10 minute consultations.

### 1.2 Core Strategic Thesis
In outpatient chronic disease management, **clinical inertia is driven primarily by cognitive fatigue and fragmented longitudinal records**. Clinicians faced with paper folders and disparate lab PDFs cannot easily determine whether elevated HbA1c is physiological therapy failure or non-adherence. By delivering an automated, source-traceable timeline and a 5-tier medication ledger in **under 30 seconds**, MIND-DM eliminates administrative search burdens, prevents inappropriate drug escalation, and proactively flags patients at risk of microvascular deterioration.

---

## 2. Target Market & User Personas

### 2.1 First Commercial Buyer (Economic Buyer)
- **Profile:** Private Diabetology Specialty Clinics (Solo & Group practices) and Tertiary Hospital Outpatient Endocrinology Departments in Indian Metros (Tier 1 & Tier 2).
- **Economic Value Proposition:** Increases clinic consultation efficiency, reduces patient attrition between 3-month follow-up cycles, and eliminates manual lab transcription overhead.

### 2.2 Primary User Personas
1. **Primary End User (Clinical Champion):** Consultant Endocrinologists & Diabetologists (MD/DM/DNB). Requires rapid, glanceable longitudinal synthesis and zero alert noise. Retains 100% prescribing authority.
2. **Operational End User:** Diabetes Educators, Clinic Nurses & Front-Desk Care Coordinators. Ingests patient lab printouts, measures vitals, and tracks overdue follow-ups.
3. **Administrative User:** Clinic Practice Managers & Hospital IT Administrators. Manages user provisioning, role-based access, and compliance audits.

---

## 3. Product Boundaries & Non-Goals

### 3.1 Non-Goals (Explicit Exclusions)
- **NO Autonomous Diagnosis:** Does not diagnose diabetes or diabetes complications autonomously.
- **NO Prescribing or Dose Recommendations:** Never outputs commands such as "Prescribe Metformin 1000mg" or titrates insulin units.
- **NO Emergency / Acute Care Triage:** Contraindicated for acute ketoacidosis (DKA), hyperosmolar states (HHS), or severe acute hypoglycemia resuscitation.
- **NO Inpatient Telemetry:** Excluded from real-time ICU or inpatient hospital bedside infusion monitoring.
- **NO Direct-to-Consumer Diagnosis (MVP):** MVP is exclusively clinician-facing; patient web portals in MVP are restricted to read-only appointment/history access or optional survey logging.

---

## 4. Functional Requirements Specification

### Module 1: Identity, Organization & Multi-Tenancy (ID-ORG)
- **REQ-F-001 (Multi-Tenant Isolation):** The system shall enforce strict logical and physical data isolation between independent clinics/tenants using PostgreSQL Row-Level Security (RLS) and cryptographic tenant keys.
- **REQ-F-002 (Role-Based Access Control):** Server-side enforcement of 5 distinct roles: Clinic Admin, Consultant Physician, Care Coordinator, Research Steward, and Platform Operator. Client-side role selection is strictly prohibited.
- **REQ-F-003 (Session & Token Security):** Stateless JWT authentication with short-lived access tokens (15 mins), rotating refresh tokens (7 days), and mandatory server-side session revocation.

### Module 2: Patient Registry & Master Identity Management (PAT-REG)
- **REQ-F-004 (Minimum Necessary Intake):** Capture patient master records adhering to data minimization (Internal UUID, Name, Year of Birth/Age, Sex, Phone Hash, ABHA ID if provided).
- **REQ-F-005 (Duplicate Detection & Resolution):** Automated duplicate candidate detection combining phone number hash, name phonetics (Metaphone), and year of birth. Merge actions require explicit clinician or admin confirmation.
- **REQ-F-006 (Consent & Retention Metadata):** Store explicit consent metadata (purpose, grant timestamp, expiry timestamp, revoking status) conforming to DPDP Act 2023.

### Module 3: Clinical Observations & Measurement Engine (OBS-ENG)
- **REQ-F-007 (Dual Representation of Values):** Every laboratory observation (HbA1c, Fasting Glucose, Postprandial Glucose, Serum Creatinine, eGFR, Urine ACR, Systolic/Diastolic BP, Weight, BMI) must store both the **original value + original unit + source laboratory** and the **normalized canonical value + standard SI unit**.
- **REQ-F-008 (Time Semantics Preservation):** Ingestion pipelines must strictly differentiate:
  - `specimen_collection_time` (clinical event time).
  - `lab_result_reported_time` (diagnostic availability time).
  - `system_ingested_time` (platform audit time).
- **REQ-F-009 (Range Gating & Sanity Checks):** Ingestion must reject or quarantine physiologically impossible values (e.g., Blood Glucose $<10\text{ mg/dL}$ or $>1500\text{ mg/dL}$; HbA1c $<3.0\%$ or $>25.0\%$).

### Module 4: 5-Tier Medication Intelligence & Semantics Ledger (MED-LED)
- **REQ-F-010 (Medication Event Hierarchy):** The system shall model medication events into 5 distinct, un-conflated tiers:
  1. *Prescription / Order* (what doctor advised).
  2. *Dispensing / Pharmacy Refill* (what pharmacy supplied, quantity, days of supply).
  3. *Administration* (supervised clinical dose given).
  4. *Patient Self-Report* (what patient claims to take).
  5. *Verified Ingestion* (sensor or digital adherence confirmed).
- **REQ-F-011 (Brand-to-Generic Harmonization):** Normalization engine mapping proprietary Indian commercial brand names (e.g., Galvus Met, Janumet, Jalra, Glycomet) to standardized RxNorm concepts, active chemical molecules, and pharmacological drug classes.
- **REQ-F-012 (Adherence & Refill Gap Metrics):** Calculate objective Proportion of Days Covered (PDC) and continuous refill gap deltas over 90, 180, and 365-day rolling windows. Never infer adherence when dispensing data is missing.

### Module 5: Clinical Timeline & Review Workspace (TIME-UI)
- **REQ-F-013 (Longitudinal Graphical Canvas):** Responsive interactive visualization plotting multi-year HbA1c, eGFR, and BP trends alongside the active medication timeline.
- **REQ-F-014 (30-Second Glanceable Summary):** High-density summary card displaying: current HbA1c vs baseline, 24-month eGFR trajectory, active medication list, and adherence stability badge.
- **REQ-F-015 (One-Click Provenance Audit):** Clicking any data point on the timeline displays a popover modal showing the raw source document, laboratory name, reporting physician, and original un-transformed value.
- **REQ-F-016 (Consultation Review Documentation):** Clinician review workspace allowing one-click logging of clinical encounter notes, ordered follow-ups, and review timestamp.

### Module 6: Ingestion & Reconciliation Engine (ING-REC)
- **REQ-F-017 (Multi-Format Structured Ingestion):** Ingestion pipelines supporting CSV, JSON, HL7 v2.x, FHIR R4 Resources, and standardized laboratory PDF formats.
- **REQ-F-018 (Atomic Batch Ingestion & Rollback):** All batch imports execute within database transactions. If an import fails midway or contains corrupt rows, the entire batch can be reverted with zero orphaned records.
- **REQ-F-019 (Quarantine Engine):** Records failing schema validation, unit recognition, or range bounds are isolated into a quarantined staging table with actionable error logs for manual operator review.

### Module 7: Calibrated Decision Support & Risk Engine (CDS-RSK)
- **REQ-F-020 (Research & Shadow-Mode Isolation):** All machine learning models operate in Tier 1 (Shadow-Mode) by default. Inferences are logged for evaluation but hidden from clinical UI until formal promotion gates pass.
- **REQ-F-021 (Conformal Prediction Uncertainty):** Assistive CDS warnings must include valid, non-parametric conformal prediction intervals ($\ge 90\%$ marginal coverage) and state data sufficiency status.
- **REQ-F-022 (Non-Device Statutory Watermarking):** Every decision support card displays the mandatory notice: *"Informational Decision Support Only. Treat the Patient, Not the Prediction."*

### Module 8: Audit, Provenance & Privacy Infrastructure (AUD-SEC)
- **REQ-F-023 (Append-Only Audit Ledger):** Cryptographically chained, append-only audit trail logging every patient view, data export, record edit, and model inference with user ID, tenant ID, and IP address.
- **REQ-F-024 (Data Subject Rights API):** Automated programmatic APIs executing Patient Right to Access, Right to Correction, and Right to Erasure within 72 hours per DPDP Act 2023.

---

## 5. Non-Functional Requirements (NFRs)

| NFR ID | Domain | Requirement Statement | Verification Metric |
|:---|:---|:---|:---|
| **REQ-NF-001** | Security | End-to-end encryption in transit (TLS 1.3) and at rest (AES-256). All database credentials managed via KMS / Vault. | Automated SSL Labs A+ check; automated secret scanner in CI. |
| **REQ-NF-002** | Data Residency | 100% of primary databases, backups, caches, and compute nodes must reside within the Republic of India (AWS ap-south-1 Mumbai / Azure Central India). | Cloud IaC configuration assertion. |
| **REQ-NF-003** | Performance | Longitudinal Timeline UI must achieve Initial Meaningful Paint in $<1.5\text{ seconds}$ and full interactive rendering in $<2.5\text{ seconds}$ on standard 4G broadband connections. | Lighthouse performance score $\ge 90$; Playwright performance trace. |
| **REQ-NF-004** | API Latency | 95th percentile ($p95$) latency for patient timeline API (`GET /api/v1/patients/{id}/timeline`) must be $<250\text{ ms}$ under 50 concurrent requests. | Locust load test suite. |
| **REQ-NF-005** | Reliability | 99.9% uptime for core clinical viewing services (excluding scheduled maintenance windows). Database point-in-time recovery with RPO $<15\text{ minutes}$ and RTO $<2\text{ hours}$. | Automated disaster recovery restore drills in staging. |
| **REQ-NF-006** | Usability & A11y | Interface must conform to WCAG 2.2 Level AA accessibility standards. Critical risk badges must never rely solely on color (must include icons and text labels). | Automated Axe accessibility audit; zero critical accessibility violations. |
| **REQ-NF-007** | Maintainability | Minimum 85% automated test coverage across core data engineering and business logic modules. 100% passing tests gating CI merges. | Pytest + Coverage.py reports. |
| **REQ-NF-008** | Interoperability | Native compatibility with Ayushman Bharat Digital Mission (ABDM) Milestone 1 (ABHA creation/linking) and Milestone 2 (HIP/HIU health data exchange). | ABDM Sandbox test certification. |

---

## 6. MVP Release Scope vs Future Roadmap

```
+---------------------------------------------------------------------------------------+
| MVP SCOPE (Release v1.0)                                                              |
| - Tenant-isolated Clinic Admin & Doctor Portal                                        |
| - Patient Registry with Duplicate Candidate Flagging                                  |
| - Longitudinal Laboratory Timeline (HbA1c, eGFR, Glucose, BP)                         |
| - 5-Tier Medication Intelligence Ledger & Refill Gap Calculator (PDC)                 |
| - Structured Lab PDF/CSV Batch Ingestion with Atomic Rollback                        |
| - One-Click Provenance Audit Links                                                    |
| - Non-Device Statutory Disclaimers & Audit Logging                                    |
| - Research Platform: Statistical & Boosted Tree Baselines in Shadow-Mode              |
+---------------------------------------------------------------------------------------+
| PHASE 2 ROADMAP (Post-MVP)                                                            |
| - Patient Contribution PWA (Remote Vitals & Adherence Self-Reporting)                 |
| - Direct ABDM Gateway Integration (Government Health Record Ingestion)                |
| - Electronic Medical Record (EMR) Browser Extension (Practo/HealthPlix Overlay)       |
| - Calibrated Conformal Deterioration CDS Cards (Promoted from Shadow Mode)           |
+---------------------------------------------------------------------------------------+
| FUTURE GATED RESEARCH (Phase 3+)                                                      |
| - Track A CGM Continuous Waveform Processing & PISA Detection                         |
| - Deep Sequence Recurrent / Neural CDE Longitudinal Ensembles                         |
| - Multi-Center External Transportability Trials                                       |
+---------------------------------------------------------------------------------------+
```
