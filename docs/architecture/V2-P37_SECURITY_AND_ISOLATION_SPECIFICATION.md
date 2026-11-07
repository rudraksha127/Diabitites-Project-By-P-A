# MIND-DM Security, Identity, and Multi-Tenant Isolation Specification

**Document Identifier:** `V2-P37-SPEC-01`  
**Phase:** Phase 6 (Application Foundation, QA & Pilot)  
**Standard Compliance:** RFC 7519 (JWT), RFC 7807 (Problem Details), OWASP Top 10 API Security 2023 (API1: BOLA, API2: Broken Auth, API5: BFLA), DPDP Act 2023, NMC RMP Regs 2023  
**Status:** Approved for Implementation & Verified via Test Suite  

---

## 1. Architectural Overview

MIND-DM enforces a zero-trust, deny-by-default security model across all API endpoints and internal components. Identity, role context, and tenant membership are strictly server-derived from cryptographically verified Bearer JWT tokens. No client-supplied headers (e.g., `X-User-Role`, `X-Tenant-ID`) or query parameters are ever trusted for authorization decisions.

```
                           ┌───────────────────────────────────────────────┐
                           │          Inbound HTTP Request                 │
                           │  Authorization: Bearer <JWT>                  │
                           └──────────────────────┬────────────────────────┘
                                                  │
                                                  ▼
                           ┌───────────────────────────────────────────────┐
                           │     FastAPI Authentication Dependency         │
                           │          get_current_user()                   │
                           │  - Verify JWT signature & expiration          │
                           │  - Verify JTI not in Revocation Registry      │
                           │  - Construct UserSecurityContext              │
                           └──────────────────────┬────────────────────────┘
                                                  │
                                                  ▼
                           ┌───────────────────────────────────────────────┐
                           │      RBAC & Step-Up MFA Authorization         │
                           │    require_roles() / require_mfa()            │
                           │  - Enforce role & permission assignment       │
                           │  - Enforce step-up MFA for Admin / Break-Glass│
                           └──────────────────────┬────────────────────────┘
                                                  │
                                                  ▼
                           ┌───────────────────────────────────────────────┐
                           │     Anti-IDOR / Anti-BOLA Boundary Guard      │
                           │          assert_tenant_isolation()           │
                           │  - user.tenant_id == resource.tenant_id       │
                           │  - Deny foreign tenant access (403 Forbidden) │
                           │  - Log CROSS_TENANT_ACCESS_DENIED audit alert │
                           └──────────────────────┬────────────────────────┘
                                                  │
                                                  ▼
                           ┌───────────────────────────────────────────────┐
                           │    Domain Operation & Tamper-Evident Audit    │
                           │  - Immutable Encounter Signing (RMP only)     │
                           │  - Dual-Custody Break-Glass Elevation         │
                           │  - Cryptographically Chained Audit Ledger     │
                           └───────────────────────────────────────────────┘
```

---

## 2. Role-Based Access Control (RBAC) Taxonomy

### 2.1 User Roles
1. `ROLE_SUPER_ADMIN`: Global platform administrator; cross-tenant governance and emergency break-glass authority.
2. `ROLE_CLINIC_ADMIN`: Practice administrator; user management, clinic settings, and step-up MFA audit log inspection.
3. `ROLE_CLINICIAN_RMP`: Registered Medical Practitioner; clinical evaluation, CDS recommendations, prescription issuance, and statutory encounter signing.
4. `ROLE_CARE_COORDINATOR`: Clinical assistant/nurse; patient intake, vitals entry, duplicate merging. Forbidden from clinical signing.
5. `ROLE_PATIENT`: End user; access restricted to own medical records and consent preferences.
6. `ROLE_AUDITOR`: Read-only compliance officer; access restricted to tamper-evident audit ledgers and DPDP compliance records.

### 2.2 Permissions Matrix (16 Atomic Permissions)

| Role | Patient Read/Write | Encounter Sign | CDS Suggest | Audit View | Break-Glass | Admin Settings |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| `ROLE_SUPER_ADMIN` | Read/Write | No | No | Yes | Yes (Dual-Custody) | Yes |
| `ROLE_CLINIC_ADMIN` | Read/Write | No | No | Yes (MFA) | No | Yes |
| `ROLE_CLINICIAN_RMP` | Read/Write | **Yes** | Yes | No | Yes (Dual-Custody) | No |
| `ROLE_CARE_COORDINATOR`| Read/Write | **No** | No | No | No | No |
| `ROLE_PATIENT` | Own Read | No | No | No | No | No |
| `ROLE_AUDITOR` | No | No | No | Yes | No | No |

---

## 3. Cryptographic Token & Session Management

- **Password Hashing:** PBKDF2-HMAC-SHA256 with 100,000 iterations and 16-byte random salt (`src/mind_dm/security/tokens.py`).
- **Token Format:** Signed JSON Web Tokens (JWT) using HMAC-SHA256 (`HS256`).
- **Claims Payload:**
  - `sub`: Unique user ID.
  - `tenant_id`: Unique tenant/clinic organization ID.
  - `roles`: List of assigned roles.
  - `permissions`: List of calculated atomic permissions.
  - `mfa_verified`: Boolean flag indicating step-up MFA completion.
  - `exp`: Expiration timestamp (default 60 minutes).
  - `jti`: Unique UUID v4 token identifier.
- **Revocation Registry:** Thread-safe JTI deny-list (`TokenRevocationRegistry`) with automatic expired-entry pruning. Immediate revocation on `/logout`.

---

## 4. Anti-IDOR / Anti-BOLA Multi-Tenant Boundary Guard

To prevent Broken Object Level Authorization (OWASP API Top 10 API1), every protected resource endpoint executes `assert_tenant_isolation(resource.tenant_id, user)`:
- If `user.tenant_id != resource.tenant_id`, the request is immediately rejected with `403 Forbidden` (`DENY-03`).
- A security alert is appended to the tamper-evident audit ledger (`CROSS_TENANT_ACCESS_DENIED`), recording the requesting user, source tenant, attempted target tenant, and timestamp.
- Super administrators bypass tenant isolation only when executing emergency authorized maintenance.

---

## 5. Clinical Encounter Signing & Immutability Invariant

Per the Indian NMC Registered Medical Practitioner Regulations 2023:
- Clinical encounter sign-off (`POST /api/v1/encounters/{id}/sign`) is strictly reserved for `ROLE_CLINICIAN_RMP`.
- Care coordinators, administrators, and patients attempting to sign encounter records receive `403 Forbidden` (`DENY-02`).
- **Record Immutability Guard:** Once an encounter is finalized and signed (`signed_at is not None`), any subsequent attempt to mutate or re-sign throws `409 Conflict` (`ERR-CLN-SIGNED-IMMUTABLE`), preventing retroactive tampering with clinical records.

---

## 6. Dual-Custody Emergency Break-Glass Architecture

In life-critical clinical emergencies, off-shift or cross-coverage clinicians require emergency access to patient records:
- **Two-Person Integrity (Dual Custody):** The emergency request requires two distinct entities: a requesting clinician and an approving supervisor.
- **Self-Approval Guard:** `requesting_user_id == approving_supervisor_id` is unconditionally rejected (`422 Unprocessable Content`).
- **Ephemeral Access:** Break-glass tokens grant access for a strictly bounded window of 60 minutes.
- **Mandatory Justification & Audit:** Every break-glass invocation requires a clinical emergency rationale, records both user IDs, and emits a cryptographically chained audit event.

---

## 7. Tamper-Evident Chained Cryptographic Audit Ledger

- **Hash-Chaining:** Each audit entry calculates `entry_hash = SHA256(prev_hash + timestamp + event_type + actor_id + tenant_id + payload)`.
- **Integrity Verification:** `AuditLedger.verify_integrity()` computes and verifies the complete hash chain from genesis to tail. Any unauthorized database modification breaks chain integrity.
- **Automated PHI Scrubbing:** All audit payloads and details are passed through regex scrubbers to guarantee zero cleartext patient identifiers (names, Aadhaar, phone numbers, auth credentials) enter the audit logs.

---

## 8. Verification & Acceptance Evidence

The implementation is verified via the automated test suite `tests/security/test_v2_p37_authorization_and_isolation.py`:
1. `test_login_successful_and_me_endpoint`: Verifies token issuance and server-derived identity.
2. `test_login_invalid_credentials`: Verifies denial on invalid password.
3. `test_deny_by_default_unauthenticated`: Verifies 401 Unauthorized when Bearer token is omitted.
4. `test_token_revocation_logout`: Verifies JTI deny-list prevents reuse of revoked tokens.
5. `test_anti_idor_cross_tenant_isolation_denied`: Verifies 403 Forbidden and audit alert on cross-tenant access.
6. `test_same_tenant_patient_access_allowed`: Verifies authorized clinician access within tenant boundary.
7. `test_clinician_rmp_can_sign_encounter`: Verifies valid encounter signing by RMP.
8. `test_care_coordinator_forbidden_from_signing`: Verifies 403 Forbidden when care coordinator attempts signing.
9. `test_signed_encounter_is_immutable`: Verifies 409 Conflict when attempting to re-sign finalized encounter.
10. `test_break_glass_dual_custody_and_emergency_access`: Verifies dual-custody enforcement, rejection of self-approval, and valid 60-minute emergency token generation.
