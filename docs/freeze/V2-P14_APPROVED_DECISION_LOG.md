# MIND-DM — Master Approved Decision Log & Architectural Registry

**Document Identifier:** `V2-P14-DEC-01`  
**Classification:** Program Governance & Architectural Registry  
**Baseline Version:** 1.0 Frozen  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Authoritative Decision Register (D-001 to D-016)

This register records all binding architectural, clinical, regulatory, and engineering decisions established during Phases 1–3. Every decision has been verified against program invariants and cannot be overturned without formal Change-Control approval.

| Decision ID | Decision Title | Status | Core Rationale | Architectural / Clinical Impact |
|:---|:---|:---:|:---|:---|
| **D-001** | India-First Outpatient T2DM Scope | **APPROVED** | India has 101M individuals with diabetes; highest clinical impact lies in outpatient follow-up and glycemic deterioration prevention. | Focuses features on longitudinal clinic consults, HbA1c trajectories, and medication adherence. |
| **D-002** | Modular Monolith Architecture (ADR-003) | **APPROVED** | Outpatient clinic loads (100–500 req/min) do not justify microservice network complexity or latency overhead. | Single FastAPI application organized by bounded domain modules; sub-100ms response times. |
| **D-003** | Zero Fabricated Field Validation | **APPROVED** | Inviolable scientific and ethical integrity rule. Synthetic interviews cannot substitute for real clinical trials. | Field validation marked pending until executed with prospective human RMP partners; shadow-mode gating. |
| **D-004** | Zero Real Patient PHI in Dev | **APPROVED** | DPDP Act 2023 compliance and patient privacy protection. | 100% synthetic test fixtures; research datasets de-identified with temporal jittering ($\pm 14\text{d}$). |
| **D-005** | Non-Device CDS Classification | **APPROVED** | US FDA Section 520(o)(1)(E) and CDSCO Medical Device Rules 2017 Decision Support guidelines. | System displays historical trends and calibrated risk; clinician retains final medical authority; permanent disclaimer. |
| **D-006** | 5-Tier Medication Semantic Hierarchy | **APPROVED** | Conflating prescription with actual ingestion causes severe machine learning bias. | Explicit relational modeling: `1_PRESCRIPTION`, `2_DISPENSING`, `3_ADMINISTRATION`, `4_SELF_REPORT`, `5_VERIFIED_INGESTION`. |
| **D-007** | 4-Tier Decoupled Timestamps | **APPROVED** | Lab collection times differ from reporting and server ingest times, distorting time-series models. | Mandatory separation of `effective_time`, `recorded_time`, `received_time`, and `available_time`. |
| **D-008** | PostgreSQL Row-Level Security (ADR-005) | **APPROVED** | Application-level tenant filtering is susceptible to developer IDOR bugs. | Database engine enforces `tenant_id` isolation on every query via `FORCE ROW LEVEL SECURITY`. |
| **D-009** | In-Process ML Serving (ADR-008) | **APPROVED** | Dedicated ML microservices (Triton/TorchServe) introduce network hops and infrastructure cost for tabular models. | Tree models (XGBoost/CatBoost) loaded directly in FastAPI worker memory; inference $<45$ms. |
| **D-010** | AWS Mumbai Sovereign Hosting (ADR-009) | **APPROVED** | DPDP Act 2023 cross-border data transfer restrictions and Indian regulatory compliance. | All primary databases, backups, and compute strictly provisioned in AWS `ap-south-1`. |
| **D-011** | S3 KMS & Object Lock WORM (ADR-007) | **APPROVED** | Medical record tampering prevention and forensic auditability. | Scanned lab PDFs locked in Compliance mode WORM; SHA-256 checksums verified upon retrieval. |
| **D-012** | Dual-Track QA Architecture | **APPROVED** | Software unit tests do not prove clinical diagnostic safety. | Deterministic software test suites decoupled from probabilistic prospective clinical trial gates. |
| **D-013** | React 19 Client Web SPA (ADR-004) | **APPROVED** | Outpatient doctors require desktop-first, sub-250ms interactive timeline visualization with SVG canvas. | Client-side rendered Single Page Application with offline-tolerant service worker and Tailwind v4. |
| **D-014** | Redis / Celery Task Queue (ADR-006) | **APPROVED** | Heavy CSV/PDF batch ingestion and report generation must not block interactive clinician requests. | Asynchronous Celery workers handle file parsing, quarantine routing, and adherence calculation. |
| **D-015** | DPDP & NMC Retention Reconciliation | **APPROVED** | Resolves conflict between DPDP Right to Erasure and NMC 3-year medical record retention rule. | Two-phase Cryptographic Dissociation: PII wiped immediately; clinical data pseudonymized for 3 years. |
| **D-016** | File-First Ingestion Sequencing (ADR-010)| **APPROVED** | Partner clinics currently operate on Excel spreadsheets, not active FHIR/ABDM APIs. | Phase 1 prioritizes CSV/XLSX batch import; Phase 2 partner webhooks; Phase 3 FHIR R4 & ABDM Gateway. |

---

## 2. ADR Mapping Matrix

All 8 Architectural Decision Records are active and binding:
- **ADR-003:** Modular Monolith Architecture (`docs/adr/ADR-003_MODULAR_MONOLITH_ARCHITECTURE.md`)
- **ADR-004:** Client Web SPA Framework (`docs/adr/ADR-004_CLIENT_WEB_SPA_FRAMEWORK.md`)
- **ADR-005:** PostgreSQL Row-Level Security (`docs/adr/ADR-005_POSTGRESQL_ROW_LEVEL_SECURITY.md`)
- **ADR-006:** Redis Task Queue & Caching (`docs/adr/ADR-006_REDIS_TASK_QUEUE_AND_CACHING.md`)
- **ADR-007:** S3 KMS Encrypted Artifact Vault (`docs/adr/ADR-007_S3_KMS_ENCRYPTED_ARTIFACT_VAULT.md`)
- **ADR-008:** In-Process ML Model Serving (`docs/adr/ADR-008_IN_PROCESS_ML_MODEL_SERVING.md`)
- **ADR-009:** AWS Mumbai Sovereign Hosting (`docs/adr/ADR-009_AWS_MUMBAI_SOVEREIGN_HOSTING.md`)
- **ADR-010:** Ingestion Sequencing & Interoperability (`docs/api/V2-P11_INTEGRATION_DECISION.md`)
