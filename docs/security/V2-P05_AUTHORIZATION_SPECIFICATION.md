# MIND-DM — Server-Side Authorization Engine Specification

**Document Identifier:** `V2-P05-AUTH-01`  
**Target Package:** `src/mind_dm/api/security/`  
**Framework:** FastAPI, Starlette, Pydantic v2, PyJWT, SQLAlchemy / asyncpg  
**Security Invariant:** Server-Side Identity & Tenant Resolution (Zero Trust in Client-Sent Roles)  

---

## 1. Cryptographic Token Claims Schema

Every authenticated request to the MIND-DM API must present an HTTP Authorization header formatted as:  
`Authorization: Bearer <JWT_ACCESS_TOKEN>`

### 1.1 JWT Payload Structure

```json
{
  "sub": "u-89234812-4f1a-4bc8-8120-d92384102941",
  "email": "dr.ramanathan@endocrinecare.in",
  "name": "Dr. Arvind Ramanathan",
  "tenant_id": "t-11029481-9ab2-4912-9c12-384729103847",
  "roles": ["ROLE_CLINICIAN_RMP"],
  "permissions": [
    "patient:read",
    "observation:read",
    "observation:write",
    "medication:read",
    "medication:write",
    "encounter:read",
    "encounter:write",
    "encounter:sign"
  ],
  "mfa_verified": true,
  "iss": "https://auth.minddm.internal",
  "aud": "https://api.minddm.internal",
  "iat": 1794019200,
  "exp": 1794020100,
  "jti": "jwt-91823901-2948-4019-b192-384719283741"
}
```

---

## 2. Server-Side Middleware Architecture

```mermaid
flowchart TD
    Req["Incoming HTTP Request"] --> MW["TenantContextMiddleware"]
    MW --> Val["Validate Bearer Token (Signature + Expiry + Redis Revocation)"]
    Val -- "Token Invalid / Revoked" --> Err401["HTTP 401 Unauthorized"]
    Val -- "Token Valid" --> SetTenant["Extract tenant_id & Bind to ContextVar"]
    SetTenant --> SetDB["Set PostgreSQL Local Session: app.current_tenant_id"]
    SetDB --> Dep["FastAPI Security Dependency: require_permission(perm)"]
    Dep -- "Permission Missing / Role Mismatch" --> Err403["HTTP 403 Forbidden (Standardized Deny)"]
    Dep -- "Permission Verified" --> Handler["Route Handler Execution"]
```

### 2.1 Acceptance Gate Assertion Code Pattern

Under NO circumstances shall a route inspect an insecure header or form body to determine user role or tenant:

```python
# PROHIBITED (WILL FAIL SECURITY LINT AND AUDIT):
# role = request.headers.get("X-User-Role")  # VULNERABILITY!
# tenant_id = request.query_params.get("tenant_id")  # VULNERABILITY!

# MANDATORY SECURE PATTERN:
async def get_current_user_context(
    token: Annotated[str, Depends(oauth2_scheme)],
    db_session: AsyncSession = Depends(get_db)
) -> UserSecurityContext:
    # 1. Cryptographically decode and verify signature using public key
    payload = decode_and_verify_jwt(token)
    
    # 2. Check token revocation list in Redis cache
    if await is_token_revoked(payload["jti"]):
        raise HTTPException(status_code=401, detail="Token has been revoked.")
        
    # 3. Assert verified tenant membership
    return UserSecurityContext(
        user_id=UUID(payload["sub"]),
        tenant_id=UUID(payload["tenant_id"]),
        roles=payload["roles"],
        permissions=set(payload["permissions"]),
        mfa_verified=payload["mfa_verified"]
    )
```

---

## 3. Automated Authorization Test Suite Specification

The test suite in `tests/security/test_authorization_and_isolation.py` must verify all boundary conditions:

### 3.1 Test Case Matrix (7 Critical Deny Assertions)

| Test Function | Target Vulnerability | Simulated Attack Vector | Expected Outcome |
|:---|:---|:---|:---:|
| `test_deny_cross_tenant_access` | Multi-Tenant Data Leakage | Clinician from Tenant A attempts `GET /api/v1/patients/{id_in_tenant_b}` | **HTTP 404 / 403**; Zero rows returned |
| `test_deny_client_side_role_spoofing` | Privilege Escalation | Request injects header `X-User-Role: ROLE_CLINIC_ADMIN` with Coordinator token | **HTTP 403 Forbidden**; Header ignored |
| `test_deny_unverified_mfa_on_admin_routes` | Broken Authentication | Admin user without `mfa_verified=True` attempts user provisioning | **HTTP 403 (MFA Challenge Required)** |
| `test_deny_coordinator_clinical_signing` | Medical Authority Violation | Care coordinator attempts `POST /api/v1/encounters/{id}/sign` | **HTTP 403 Forbidden** (Role barred) |
| `test_deny_revoked_token_access` | Ineffective Session Revocation | Request uses access token after logout / revocation event | **HTTP 401 Unauthorized** |
| `test_deny_researcher_access_to_live_phi` | Data Privacy Breach | Research steward token attempts `GET /api/v1/patients/` in production tenant | **HTTP 403 Forbidden** |
| `test_deny_tampering_with_signed_encounters` | Medical Record Alteration | Clinician attempts `PUT /api/v1/encounters/{id}` on an already signed note | **HTTP 409 Conflict** (Immutable Record) |
