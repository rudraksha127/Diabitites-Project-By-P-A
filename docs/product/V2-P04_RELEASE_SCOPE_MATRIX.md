# MIND-DM — Release Scope & Boundary Matrix

**Document Identifier:** `V2-P04-SCPE-01`  
**Purpose:** Precise demarcation of functional scope across product lifecycle releases (MVP vs Phase 2 vs Future Gated Research).  
**Governance:** Gated by the Master Engineering Constitution and ADR-002.

---

## 1. Feature Lifecycle & Scope Boundary Matrix

| Module ID | Feature Description | MVP Scope (v1.0) | Phase 2 Scope (v2.0) | Future Gated (v3.0+) | Rationale & Gating Prerequisite |
|:---|:---|:---:|:---:|:---:|:---|
| **AUTH-01** | Multi-tenant organization isolation & server-side RBAC | **IN MVP** | Enhanced | Enterprise SSO | Essential security foundation under DPDP Act 2023. |
| **PAT-01** | Patient master registry with duplicate detection & merge | **IN MVP** | Enhanced | National Master | Prevents clinical record duplication at intake. |
| **TIME-01** | Longitudinal Laboratory Timeline (HbA1c, Glucose, eGFR, BP) | **IN MVP** | Multi-trend | 3D Trajectory | Core clinical wedge; delivers immediate time savings. |
| **TIME-02** | One-Click Provenance Audit Modals | **IN MVP** | Enhanced | Cryptographic Proof | Necessary for non-device CDS compliance. |
| **MED-01** | 5-Tier Medication Semantic Ledger | **IN MVP** | Enhanced | Automated Refill Sync | Solves prescription $\neq$ ingestion ambiguity. |
| **MED-02** | Brand-to-Generic Indian Drug Normalization Engine | **IN MVP** | Continuous Update | Regional Names | Harmonizes >1,500 commercial Indian drug brands. |
| **MED-03** | Objective Proportion of Days Covered (PDC) Calculator | **IN MVP** | Predictive Adherence | Micro-refill Tracking | Quantifies compliance from dispensing gaps. |
| **ING-01** | Batch Ingestion of Structured Labs (CSV/JSON/PDF) | **IN MVP** | Optical AI Parser | Real-Time Sync | Ingests external lab reports from diagnostic chains. |
| **ING-02** | Atomic Database Batch Rollback & Quarantine Staging | **IN MVP** | Automated Fixes | Self-healing | Prevents corrupted rows from polluting production charts. |
| **CDS-01** | Research & Shadow-Mode ML Inference Engine | **IN MVP** | Production API | Edge Inference | Offline/shadow execution ensures safety before active UI. |
| **CDS-02** | Calibrated Conformal Glycemic Deterioration Risk Cards | **EXCLUDED** | **IN PHASE 2** | Dynamic Intervals | Gated by prospective shadow-mode clinical calibration. |
| **PORT-01** | Clinician Review Workspace & Note Documentation | **IN MVP** | Voice Notes | Auto-Summary | Allows physician to record care plan in 30 seconds. |
| **PORT-02** | Patient Contribution PWA (Remote Vitals & Adherence) | **EXCLUDED** | **IN PHASE 2** | Native iOS/Android | MVP focuses exclusively on clinician adoption. |
| **INT-01** | EMR Browser Extension Overlay (Practo/HealthPlix) | **EXCLUDED** | **IN PHASE 2** | Embedded SDK | Requires stable standalone core before extension packaging. |
| **INT-02** | Ayushman Bharat Digital Mission (ABDM) FHIR Connector | **EXCLUDED** | **IN PHASE 2** | Full M3 HIU/HIP | Gated by ABDM sandbox testing and institutional sign-off. |
| **RES-01** | Track A CGM Continuous Waveform Processing & PISA Detection | **EXCLUDED** | Research Lab | **IN PHASE 3** | Gated by clinical CGM cohort availability and hardware DUA. |
| **RES-02** | Deep Recurrent & Irregular Time-Series Sequence Models | **EXCLUDED** | Benchmark Paper | **IN PHASE 3** | Research asset only; conditional on large-scale cohort data. |
| **ACT-01** | Autonomous Medication Prescribing / Dose Titration | **PROHIBITED** | **PROHIBITED** | **PROHIBITED** | **PERMANENT CLINICAL INVARIANT:** Violates non-device boundary; physician retains 100% authority. |

---

## 2. Release Acceptance Criteria (Definition of Done by Release)

### 2.1 MVP Release Gate (Target: Release v1.0)
1. 100% passing automated test suite with zero high/critical security defects.
2. Verified multi-tenant isolation tests demonstrating zero data leakage across clinics.
3. Batch lab import pipeline demonstrates atomic rollback with zero orphaned database rows.
4. Clinician can complete pre-consultation timeline review in $<60\text{ seconds}$ on test fixtures.
5. All ML predictions strictly isolated to Tier 1 Shadow-Mode audit logs.
6. Statutory Non-Device CDS disclaimers permanently watermarked on all UI views.

### 2.2 Phase 2 Release Gate (Target: Release v2.0)
1. Prospective shadow-mode evaluation on $\ge 500$ clinical outpatient encounters.
2. Calibration audit confirms Expected Calibration Error (ECE) $<0.05$ across target populations.
3. Formal Institutional Ethics Committee (IEC) review completed for active CDS card display.
4. ABDM Milestone 1 & 2 sandbox compliance certified.
