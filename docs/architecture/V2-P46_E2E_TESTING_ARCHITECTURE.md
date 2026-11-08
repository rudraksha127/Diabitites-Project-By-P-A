# V2-P46 — End-to-End Browser Testing Architecture Specification

**Document ID:** `MIND-DM-ARCH-V2-P46-001`  
**Execution Stage:** Stage 47 of 49 (Prompt V2-P46)  
**Execution Date:** 2026-11-08  
**Topology:** Playwright Test Runner + Local Google Chrome + Vite Preview Proxy + FastAPI Sovereign Backend  

---

## 1. System Context & Overview

The MIND-DM End-to-End Testing Architecture validates complete clinical workflows across the presentation and application tiers in an authentic browser rendering context. It guarantees that clinical safety invariants, non-causal language policies, patient duplicate management, and FHIR interoperability gateways operate correctly under real user interactions.

```mermaid
flowchart TD
    subgraph Playwright_Engine ["Playwright Automation Engine (Node.js)"]
        Runner["Test Runner (playwright test)"]
        Chrome["Local Google Chrome (channel: 'chrome')"]
        Trace["Trace & Screenshot Collector"]
    end

    subgraph Frontend_Server ["Frontend Preview Server (:4173)"]
        Vite["Vite Preview Server"]
        Proxy["Reverse Proxy (/api -> :8000)"]
        PWA["React 18 SPA / PWA Assets"]
    end

    subgraph Backend_Server ["FastAPI Backend Server (:8000)"]
        Uvicorn["Uvicorn Server (--app-dir src)"]
        AuthMiddleware["JWT Authentication Middleware"]
        ClinicalAPI["Clinician Dashboard & Triage API"]
        ModelAPI["Model Gateway & Shadow Inferences"]
        InteropAPI["NRCeS FHIR R4 & ABDM Bridges"]
    end

    Runner -->|Launches| Chrome
    Chrome -->|HTTP GET /| Vite
    Vite -->|Serves| PWA
    PWA -->|Fetch /api/v1/*| Proxy
    Proxy -->|Forward| Uvicorn
    Uvicorn --> AuthMiddleware
    AuthMiddleware --> ClinicalAPI
    AuthMiddleware --> ModelAPI
    AuthMiddleware --> InteropAPI
    Chrome -->|DOM Snapshots & Traces| Trace
```

---

## 2. Server Orchestration & Lifecycle

Playwright's `webServer` block coordinates dual-process startup and shutdown:

1. **Backend Server (`port: 8000`):**
   - Command: `py -3.12 -m uvicorn mind_dm.api.app:app --app-dir src --host 127.0.0.1 --port 8000`
   - Healthcheck: Polls `http://127.0.0.1:8000/health` until HTTP 200 is received.
2. **Frontend Server (`port: 4173`):**
   - Command: `npm run preview -- --port 4173 --host 127.0.0.1`
   - Proxy: Configured in `vite.config.ts` to route `/api` and `/health` requests to `http://localhost:8000`.

---

## 3. Test Suite Taxonomy & Coverage

The test suite is organized into 8 modular specifications in `frontend/e2e/`:

| Spec File | Area Under Test | Key Assertions & Invariants |
|:---|:---|:---|
| `01_shell_navigation.spec.ts` | Global Shell | Header branding, role badge, statutory disclaimer banner, 8 navigation tabs |
| `02_clinician_consultation_flow.spec.ts` | Triage & Consultation | Queue triage, 30s summary modal, non-causal language check, clinical override justification, forensic audit logging |
| `03_patient_registry_and_duplicates.spec.ts` | Patient Registry | Debounced search filter, duplicate candidate modal, mandatory justification validation, merge execution |
| `04_longitudinal_timeline_and_provenance.spec.ts` | Timeline & Provenance | Standardized vs raw lab values, certified laboratory provenance (Dr. Lal PathLabs), 4-tier decoupled timestamps |
| `05_medication_ledger_and_quarantine.spec.ts` | Medication Ledger | Evidence taxonomy tiers (1-5), statutory non-ingestion assertion, controlled import wizard modal |
| `06_patient_portal_pwa.spec.ts` | Patient Companion PWA | Mobile responsive layout, SMBG capillary glucose logging, non-causal symptom validation, DPDP consent toggles |
| `07_model_api_shadow_dashboard.spec.ts` | ML Model Gateway | Pinned champion specification card, temperature scaling, conformal prediction bounds, live inference simulator, zero-PHI shadow ledger |
| `08_fhir_abdm_interop_console.spec.ts` | Interoperability Console | Statutory non-certification gate notice, NRCeS FHIR R4 DocumentBundle export & validation, M1 ABHA KYC, M2 HIP discovery |

---

## 4. Invariants & Statutory Compliance Verification

1. **Non-Device CDS Disclaimer Permanence:** Tested and verified present on every desktop and mobile screen.
2. **Non-Causal Language Enforcement:** Both clinician consultation notes and patient PWA symptom inputs reject causal phrases (`caused`, `due to`, `because`) and disable submission until correlational language is used.
3. **5-Tier Medication Semantics:** Tested that the system never derives or infers physiological drug ingestion from prescription orders or dispensing records.
4. **NRCeS / ABDM Non-Certification Assertion:** Conformance to ABDM Milestone 1-3 schemas is validated while maintaining the mandatory statutory assertion that official certification requires NHA Sandbox approval.
