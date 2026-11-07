# MIND-DM — API Contract Testing Specification

**Document Identifier:** `V2-P11-TST-01`  
**Test Level:** API Contract & Schema Conformance  
**Target Specification:** `V2-P11_OPENAPI_SPECIFICATION.yaml` (OpenAPI 3.1.0)  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Overview & Objectives

Contract testing guarantees that the backend API implementation strictly adheres to the published OpenAPI 3.1.0 specification and fulfills consumer expectations from the frontend web SPA and background data pipelines without drift.

### Core Testing Goals
1. **Schema Adherence:** Ensure all endpoint requests and responses match their defined JSON schemas, including strict typing, required fields, and boundary constraints.
2. **Security & Authorization Invariants:** Verify that tenant isolation, RBAC role boundaries, and token scopes cannot be bypassed.
3. **Error Contract Uniformity:** Confirm that all error conditions return RFC 7807 `application/problem+json` envelopes with standard error codes.
4. **Clinical Safety & Semantic Guarantees:** Ensure all CDS endpoints include statutory non-diagnostic disclaimers and that medication records enforce the 5-tier semantic hierarchy.

---

## 2. Test Architecture & Tooling

```
+-----------------------------------------------------------------------------+
|                         API Contract Test Harness                           |
|                                                                             |
|   +--------------------------+          +-------------------------------+   |
|   |   OpenAPI 3.1.0 Spec     |          |       Test Data Fixtures      |   |
|   |  (Single Source of Truth)|          |   (Synthetic, Zero Real PHI)  |   |
|   +------------+-------------+          +---------------+---------------+   |
|                |                                        |                   |
|                v                                        v                   |
|   +---------------------------------------------------------------------+   |
|   |                      Schemathesis / Pytest Runner                   |   |
|   |  - Property-based fuzzing against OpenAPI schema                     |   |
|   |  - Boundary value testing (min/max bounds)                           |   |
|   |  - Response status code & header verification                       |   |
|   +----------------------------------+----------------------------------+   |
|                                      |                                      |
|                                      v                                      |
|   +---------------------------------------------------------------------+   |
|   |                   Mock / Staging Backend API Server                 |   |
|   |  - SQLite / Postgres In-Memory with RLS & Triggers                  |   |
|   |  - JWT Auth Mock with configurable roles                            |   |
|   +---------------------------------------------------------------------+   |
+-----------------------------------------------------------------------------+
```

### Primary Toolchain
- **Validator:** `openapi-spec-validator` (validates YAML syntax and OpenAPI 3.1 schema correctness).
- **Property-based Contract Testing:** `schemathesis` (generates negative/positive test payloads based on OpenAPI definitions).
- **Unit/Integration Runner:** `pytest` with `pytest-mock` and `httpx`.

---

## 3. Mandatory Contract Test Suites

### Suite 1: Schema Conformance & Syntax
- **Test ID:** `CT-SCH-01`
- **Scope:** Parse `V2-P11_OPENAPI_SPECIFICATION.yaml` using `openapi-spec-validator`.
- **Assertion:** Zero schema errors, unresolved `$ref` pointers, or undeclared components.

### Suite 2: Authentication & RBAC Boundary Enforcement
| Test ID | Route | Auth Header | Expected Status | Contract Assertion |
|:---|:---|:---|:---:|:---|
| `CT-AUT-01` | `GET /patients` | Missing / Empty | `401 Unauthorized` | RFC 7807 error `AUTH_UNAUTHORIZED` |
| `CT-AUT-02` | `POST /cds/evaluate` | Care Coordinator JWT | `403 Forbidden` | RFC 7807 error `AUTH_FORBIDDEN` (Only `ROLE_CLINICIAN_RMP` permitted) |
| `CT-AUT-03` | `POST /encounters/{id}/sign` | Clinic Admin JWT | `403 Forbidden` | RFC 7807 error `AUTH_FORBIDDEN` (Administrative roles cannot sign clinical encounters) |
| `CT-AUT-04` | `POST /privacy/requests` | Clinician JWT | `403 Forbidden` | RFC 7807 error `AUTH_FORBIDDEN` (Only `ROLE_CLINIC_ADMIN` permitted) |

### Suite 3: Idempotency Contract
- **Test ID:** `CT-IDM-01`
- **Scope:** `POST /patients/{id}/vitals` with header `Idempotency-Key: 7b819e62-cbf5-4bf7-bb37-cfa29a1b802a`.
- **Execution:** Dispatch identical request payload twice sequentially.
- **Assertion:**
  - Request 1: Returns `201 Created` with newly created record ID.
  - Request 2: Returns `201 Created` with identical record ID and payload.
  - Database verification: Exactly 1 record created in `clinical_observations` table.

### Suite 4: Biological Boundary & Validation Rejection
| Test ID | Field Under Test | Injected Value | Expected Status | Problem Details Code |
|:---|:---|:---|:---:|:---|
| `CT-VAL-01` | `hba1c_percent` | `2.5` (Below plausibility) | `422 Unprocessable` | `VALIDATION_BIOLOGICAL_OUT_OF_BOUNDS` |
| `CT-VAL-02` | `hba1c_percent` | `22.0` (Above plausibility)| `422 Unprocessable` | `VALIDATION_BIOLOGICAL_OUT_OF_BOUNDS` |
| `CT-VAL-03` | `fasting_plasma_glucose_mg_dl` | `-5` (Negative glucose) | `422 Unprocessable` | `VALIDATION_BIOLOGICAL_OUT_OF_BOUNDS` |
| `CT-VAL-04` | `semantic_tier` (Medication) | `INVALID_TIER` | `422 Unprocessable` | `SCHEMA_VALIDATION_ERROR` |

### Suite 5: Clinical Safety & Disclaimer Watermark Contract
- **Test ID:** `CT-SAF-01`
- **Scope:** `POST /cds/evaluate` and `GET /patients/{id}/timeline`.
- **Assertion:**
  - Response payload root MUST contain:
    - `"statutory_disclaimer"`: Non-empty string stating clinical decision support non-diagnostic status.
    - `"is_diagnostic"`: Explicit boolean `false`.
    - `"intended_user"`: String matching `"Registered Medical Practitioner (RMP)"`.
  - Failure to include these fields fails the build.

### Suite 6: RFC 7807 Error Envelope Standard
- **Test ID:** `CT-ERR-01`
- **Scope:** All endpoints producing status `>= 400`.
- **Assertion:**
  - Header `Content-Type` equals `application/problem+json`.
  - JSON body contains non-null keys: `type`, `title`, `status`, `detail`, `instance`, `error_code`, `timestamp`.

---

## 4. Execution Plan in CI/CD Pipeline

```bash
# 1. Validate OpenAPI specification file syntax
py -3.12 -m openapi_spec_validator docs/api/V2-P11_OPENAPI_SPECIFICATION.yaml

# 2. Run schemathesis property-based contract tests against mock ASGI app
py -3.12 -m schemathesis run docs/api/V2-P11_OPENAPI_SPECIFICATION.yaml \
    --app=mind_dm.api.main:app \
    --checks=all \
    --validate-schema=true \
    --hypothesis-max-examples=50

# 3. Run explicit pytest contract test suite
py -3.12 -m pytest tests/contract/ -v
```

---

## 5. Definition of Done for Contract Tests
- [x] OpenAPI 3.1.0 specification fully defined and valid.
- [x] Endpoint matrix covers all 20 primary routes with roles, rate limits, and idempotency.
- [x] All error cases map directly to the RFC 7807 error catalog.
- [x] Zero real patient PHI used in test fixtures or contract documentation.
- [x] Statutory non-device disclaimer contractually asserted on all CDS payloads.
