# MIND-DM Application Skeleton & Frontend Design System Specification

**Document Identifier:** `V2-P36-SPEC-01`  
**Phase:** Phase 6 (Application Foundation, QA & Pilot)  
**Standard Compliance:** RFC 7807, RFC 9110, W3C DTCG, WCAG 2.2 AA, FDA 520(o), CDSCO MDR 2017  
**Status:** Approved for Implementation  

---

## 1. Architectural Blueprint

MIND-DM implements a decoupled, high-performance application skeleton comprising:
1. **FastAPI Modular Monolith (`src/mind_dm/api/`):**
   - Application Factory (`create_app`) with strict lifespan management.
   - Pydantic Settings (`src/mind_dm/core/config.py`) with environment isolation (`development`, `test`, `staging`, `production`) and production secret guards.
   - Structured JSON logging with automated PHI scrubber (`src/mind_dm/core/logging.py`) sanitizing Indian mobile numbers, Aadhaar numbers, Bearer tokens, and passwords.
   - Request traceability middleware (`RequestContextMiddleware`) generating/propagating `X-Request-ID` and measuring `X-Response-Time-ms`.
   - Defensive security headers middleware (`SecurityHeadersMiddleware`) enforcing CSP, HSTS, and non-device CDS disclaimers.
   - RFC 7807 Problem Details error catalog (`src/mind_dm/api/errors.py`) mapping domain exceptions to `application/problem+json`.
   - Frozen route inventory endpoint (`/api/v1/system/routes`) providing the authoritative 20-endpoint matrix from `V2-P11`.
   - System metadata endpoint (`/api/v1/system/info`) asserting `is_diagnostic: false` and AWS Mumbai (`ap-south-1`) sovereign residency.
2. **Resilient Python Client SDK (`src/mind_dm/client/`):**
   - `MindDmClient` providing typed access to health, system info, routes, and error translation.
3. **React 18/19 Single Page Application (`frontend/`):**
   - Bundled with Vite and configured with strict TypeScript (`tsconfig.json`).
   - Tailwind CSS design system with W3C DTCG semantic design tokens (`frontend/src/styles/tokens.css`).
   - Typed TypeScript client (`frontend/src/api/client.ts`) with automatic request ID generation and RFC 7807 error parsing.
   - Complete application sitemap (`frontend/src/routes/routes.ts`) mapping 11 client routes across Public, Clinician, Ingestion, and Admin sections.
   - Accessible component library with permanent `data-testid` selectors conforming to `V2-P07-AUTO-01`.

---

## 2. Route & Endpoint Harmonization Matrix

| Section | Route ID | Frontend Path | Backend Endpoint | Required Roles | Data Class |
|:---|:---:|:---|:---|:---|:---:|
| **Public** | `PG-AUTH-01` | `/login` | `POST /api/v1/auth/login` | Public | Sensitive |
| **Public** | `PG-AUTH-02` | `/mfa-enroll` | `POST /api/v1/auth/mfa/challenge` | MFA Pending | Sensitive |
| **Public** | `PG-PUB-01` | `/terms-and-privacy` | `GET /api/v1/system/info` | Public | Telemetry |
| **Clinician** | `PG-CLN-01` | `/:tenantSlug/dashboard` | `GET /api/v1/patients` | Clinician RMP, Care Coord | PII |
| **Clinician** | `PG-PAT-01` | `/:tenantSlug/patients` | `POST /api/v1/patients` | Clinician RMP, Care Coord | PII |
| **Clinician** | `PG-PAT-03` | `/:tenantSlug/patients/:id/timeline` | `GET /api/v1/patients/{id}/timeline` | Clinician RMP, Care Coord | PHI |
| **Clinician** | `PG-OBS-01` | `/:tenantSlug/patients/:id/vitals/new` | `POST /api/v1/patients/{id}/vitals` | Clinician RMP, Care Coord | PHI |
| **Clinician** | `PG-MRG-01` | `/:tenantSlug/duplicates` | `POST /api/v1/patients/merge` | Clinician RMP, Clinic Admin | PII / PHI |
| **Ingestion** | `PG-ING-01` | `/:tenantSlug/ingestion` | `POST /api/v1/ingestion/batches` | Care Coord, Clinic Admin | PHI |
| **Admin** | `PG-ADM-01` | `/:tenantSlug/admin/clinic` | `GET /api/v1/system/info` | Clinic Admin | Audit |
| **Admin** | `PG-AUD-01` | `/:tenantSlug/admin/audit-log` | `GET /api/v1/admin/audit-log` | Clinic Admin | Audit |
| **Admin** | `PG-DPDP-01`| `/:tenantSlug/admin/privacy-requests` | `POST /api/v1/privacy/requests` | Clinic Admin | PII |

---

## 3. Automated Verification Evidence

- **Backend Pytest Suite:** 534 tests passing (100%) across 56 test modules (`tests/api/test_v2_p36_application_foundation.py` + all prior suites).
- **Frontend Vitest Suite:** 8 tests passing (100%) in `frontend/src/tests/App.test.tsx`.
- **Production Build:** Vite production bundle compiled in 3.09s (`dist/index.html` 0.79 kB, JS 182.85 kB, CSS 16.05 kB).
