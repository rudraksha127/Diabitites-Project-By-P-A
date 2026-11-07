# MIND-DM — Open Decision Register & Strategic Alignment

**Document Identifier:** `V2-P04-DEC-01`  
**Phase:** Specification Freeze  
**Date:** 2026-11-07  
**Governance:** Gated by the Master Engineering Constitution. Any change requires a dated ADR.

---

## 1. Executive Decision Status & Evidence Alignment

| Decision ID | Topic | Decision / Current Position | Status | Evidence Source & ADR Reference |
|:---|:---|:---|:---:|:---|
| **D-001** | Product Name | **MIND-DM** (Medication-Aware Longitudinal Diabetes Management System) | **CLOSED** | Retained as authoritative working product name; trademark search scheduled. |
| **D-002** | Target Population | **Adult Outpatient Type 2 Diabetes Mellitus (T2DM)** (Age $\ge 18$) | **CLOSED** | Master PRD v2.0 Section 2; `V2-P03_INTENDED_USE_STATEMENT_V1.md`. |
| **D-003** | Primary Geography | **India-first (B2B)** | **CLOSED** | ICMR-INDIAB epidemiological data; DPDP Act 2023 compliance. |
| **D-004** | Buyer Persona | **Private Diabetology Clinics & Hospital Outpatient Departments** | **CLOSED** | `V2-P02_BUYER_USER_MAP_AND_DECISION_MATRIX.md`. |
| **D-005** | Initial Wedge | **Longitudinal Timeline + 5-Tier Medication Ledger + Provenance Modals** | **CLOSED** | `V2-P02_CLINICAL_WORKFLOW_MAP.md`; Master PRD v2.0 Section 1. |
| **D-006** | Predictive AI Stance | **Research / Shadow-Mode Only Initially** | **CLOSED** | `docs/adr/ADR-002_CLINICAL_RELEASE_BOUNDARIES_AND_NON_DEVICE_CDS.md`. |
| **D-007** | Deterioration Outcome | **Future Clinically Meaningful Glycemic Deterioration** (HbA1c escalation $\ge 0.5\%$ over 90–180 days) | **IN PROGRESS** | Gated by clinical partner validation (`V2-P22`). |
| **D-008** | Prediction Horizon | **Aligned to Clinical Cadence (90 to 180 days for Track B Outpatient)** | **CLOSED** | Rejects arbitrary 24–72h inpatient horizons; matches quarterly outpatient visit cadence. |
| **D-009** | Track Segregation | **Strict Separation of Track A (CGM) and Track B (Longitudinal EHR)** | **CLOSED** | Architectural invariant enforced in PRD and canonical schemas. |
| **D-010** | Application Stack | **FastAPI + Polars / PyTorch (Backend) & React / TypeScript (Frontend)** | **CLOSED** | `docs/adr/ADR-001_APPLICATION_STACK_AND_DATA_PLATFORM.md`. |
| **D-011** | Patient Portal | **Optional Phase 2 Extension; Not an MVP Blocker** | **CLOSED** | Master PRD v2.0 Section 6; excluded from MVP. |
| **D-012** | Multi-Clinic Isolation | **Tenant-Isolated Logical & Physical Boundaries (Postgres RLS)** | **CLOSED** | `REQ-F-001`; `docs/adr/ADR-001_APPLICATION_STACK_AND_DATA_PLATFORM.md`. |
| **D-013** | Pricing Model | **Tiered Subscription (₹3,499 – ₹4,999 / doctor / month)** | **OPEN** | Falsifiable hypothesis H-08 pending 25-interview discovery campaign. |
| **D-014** | Regulatory Stance | **Non-Device Clinical Decision Support (CDS)** under US FDA 520(o) & CDSCO Rules 2017 | **CLOSED** | `docs/regulatory/V2-P03_INTENDED_USE_STATEMENT_V1.md`; `ADR-002`. |
| **D-015** | Algorithmic Novelty | **Integration & Clinical-Engineering Novelty** (5-tier semantics, conformal prediction, irregular time native modeling) | **CLOSED** | `docs/research/V2-P01_NOVELTY_REGISTER.md` (12 verified novelty claims). |
| **D-016** | Clinical Data Partner | **Unconfirmed / In Negotiation** | **OPEN (BLOCKING FOR REAL OUTPATIENT MODEL TRAINING)** | Tracked as Blocker B-001; mitigated via synthetic cohort generation and public research datasets. |
| **D-017** | Legacy Code Disposition | **338 Passing Tests Preserved at tag `v1.0-legacy-p20-baseline`** | **CLOSED** | `V2-P00_REPOSITORY_AUDIT_REPORT.md`; `LEGACY_MIGRATION_MANIFEST.csv`. |
| **D-018** | Cloud Hosting | **India Sovereign Cloud (AWS Mumbai ap-south-1 / Azure Central India)** | **CLOSED** | Mandatory under DPDP Act 2023; `REQ-NF-002`. |
| **D-019** | Medication Model | **5-Tier Hierarchy (Prescription $\neq$ Dispensing $\neq$ Ingestion)** | **CLOSED** | `REQ-F-010`; Novelty claim N-B2. |
| **D-020** | Explainability Mandate | **Non-parametric Conformal Prediction Intervals + One-Click Provenance** | **CLOSED** | `REQ-F-015`; `REQ-F-021`; `ADR-002`. |

---

## 2. Open Decision Action Plan

1. **D-013 (Pricing Validation):** To be finalized following the completion of the 25-clinician discovery campaign using the Van Westendorp Price Sensitivity Meter.
2. **D-016 (Clinical Data Partner):** Active negotiations with regional hospital partners for data sharing and IEC review. In the interim, engineering proceeds using high-fidelity synthetic cohort fixtures conforming to canonical FHIR/DISHA schemas.
