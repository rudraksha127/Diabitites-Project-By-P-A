# MIND-DM — Security Test Plan & Verification Procedures

**Document Identifier:** `V2-P12-STP-01`  
**Classification:** Quality Assurance & Security Engineering  
**Scope:** Automated & Manual Security Verification  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Objectives & Quality Gates

The Security Test Plan defines the automated pipelines and manual testing protocols required to validate the security controls established in `V2-P12_SECURITY_CONTROL_MATRIX.md`. 

### Mandatory CI/CD Quality Gates
1. **Zero Critical or High Vulnerabilities:** Any unresolved Critical/High finding in SAST, DAST, or SCA immediately fails the build.
2. **Zero Cleartext Secrets in Repository:** Pre-commit hooks and GitHub Actions block any commit containing API keys, private keys, or passwords.
3. **100% Tenant Isolation Invariance:** Automated test suites verify that cross-tenant data requests yield HTTP 404 or 403 under all conditions.

---

## 2. Automated Security Testing Toolchain

| Testing Discipline | Primary Tool | Target Codebase / Artifact | CI Trigger Point | Failure Criteria |
|:---|:---|:---|:---|:---|
| **SAST (Python)** | Bandit & Semgrep | `src/`, `api/`, `models/` | Every PR & commit | Severity `>= HIGH` |
| **SAST (TypeScript)** | ESLint Security Plugin | `frontend/`, `components/` | Every PR & commit | Any security rule violation |
| **SCA (Dependencies)** | `pip-audit` & `npm audit` | `pyproject.toml`, `package.json` | Daily schedule + PR | Known CVE with CVSS $\ge 7.0$ |
| **Secrets Scanning** | Gitleaks / Trufflehog | Entire Git history & diff | Pre-commit hook & PR | Any entropy/pattern match |
| **API Contract & Fuzzing** | Schemathesis | `docs/api/V2-P11_OPENAPI_SPECIFICATION.yaml` | Nightly build | Unhandled 500 status or schema drift |
| **Container & IaC** | Checkov & Trivy | Dockerfiles, Terraform configs | PR & Deployment | CIS Benchmark failure |

---

## 3. High-Priority Abuse Case Test Scenarios

### Test Suite SEC-01: Multi-Tenant Infiltration & IDOR
- **Objective:** Verify PostgreSQL Row-Level Security prevents data leakage between clinics.
- **Procedure:**
  1. Authenticate as Clinician User in Tenant Alpha (`tenant_id = A`).
  2. Obtain valid JWT with Tenant Alpha claims.
  3. Attempt `GET /api/v1/patients/{patient_id_tenant_B}`.
  4. Attempt `POST /api/v1/patients/{patient_id_tenant_B}/vitals`.
  5. Attempt raw query bypass via manipulated query parameters: `?tenant_id=B`.
- **Expected Result:** API returns `404 Not Found` (to avoid confirming resource existence) or `403 Forbidden`. DB audit log records `UNAUTHORIZED_TENANT_ACCESS_ATTEMPT`.

### Test Suite SEC-02: Cryptographic Token & Privilege Escalation
- **Objective:** Verify asymmetric signature verification and role boundary enforcement.
- **Procedure:**
  1. Issue valid Care Coordinator token.
  2. Unpack JWT, modify payload `"roles": ["ROLE_CLINICIAN_RMP"]`, re-encode with `none` algorithm or wrong key.
  3. Dispatch `POST /api/v1/cds/evaluate`.
  4. Dispatch legitimate Care Coordinator token to `POST /api/v1/encounters/{id}/sign`.
- **Expected Result:** Step 2 fails with `401 Unauthorized` (`JWT_INVALID_SIGNATURE`). Step 4 fails with `403 Forbidden` (`AUTH_FORBIDDEN`).

### Test Suite SEC-03: Ingestion Formula & Malicious File Injection
- **Objective:** Prevent CSV formula execution and arbitrary code execution via file upload.
- **Procedure:**
  1. Construct CSV containing Excel formula payload: `=cmd|'/C calc'!A0` in patient name column.
  2. Construct 100MB gzipped file (zip bomb simulation).
  3. Construct CSV containing biological outlier values (HbA1c = 999.0%).
- **Expected Result:**
  - Formula string is sanitized/escaped upon parsing.
  - File upload $>25$MB is rejected at gateway with `413 Payload Too Large`.
  - Outlier row is routed to `quarantined_observations`; valid rows in batch persist cleanly.

### Test Suite SEC-04: Mass Clinical Record Exfiltration Throttling
- **Objective:** Prevent rogue actors from dumping clinic databases.
- **Procedure:**
  1. Authenticate as Clinic Admin.
  2. Script a burst of 50 requests to `/api/v1/patients?limit=500` within 10 seconds.
- **Expected Result:** Request 11 receives `429 Too Many Requests` (`RATE_LIMIT_EXCEEDED`). CloudWatch alarm alerts SecOps of abnormal bulk querying.

---

## 4. Execution Commands for Local & CI Verification

```powershell
# 1. Run Python static security audit
py -3.12 -m bandit -r src/ -ll -q

# 2. Audit Python dependencies for known CVEs
py -3.12 -m pip_audit

# 3. Scan for accidentally committed secrets
gitleaks detect --source . --verbose

# 4. Run dedicated security test suite in pytest
py -3.12 -m pytest tests/test_security/ -v
```
