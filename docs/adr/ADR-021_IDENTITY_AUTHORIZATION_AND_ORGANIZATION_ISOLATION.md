# ADR-021: Identity, Multi-Tenant Organization Isolation, and Granular Authorization

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Lead Security Engineer & Principal Systems Architect
- **Related prompt/requirement:** V2-P37, REQ-SEC-001, REQ-SEC-002, D-032
- **Reviewers:** Chief Medical Officer, Lead Security Engineer, Regulatory Affairs Lead

---

## 1. Context & Business Drivers

In clinical healthcare systems managing sensitive patient data (under the Indian Digital Personal Data Protection Act, 2023 [DPDP Act 2023] and NMC Registered Medical Practitioner Regulations 2023), identity and authorization controls must adhere to zero-trust principles.

Multi-tenant clinic deployments present unique threat models:
1. **Broken Object Level Authorization (BOLA / IDOR):** Malicious or compromised clinic tenants attempting to enumerate or read patient records from competing clinics.
2. **Privilege Escalation:** Client-side header tampering (e.g. injecting `X-User-Role: ROLE_CLINICIAN_RMP` or `X-Tenant-ID: clinic-456`) to access unauthorized resources.
3. **Medical Signing Invariants:** Clinical sign-off on encounters and medication plans carries statutory medical liability; only verified Registered Medical Practitioners (`ROLE_CLINICIAN_RMP`) may execute sign-off.
4. **Emergency Situations ("Break-Glass"):** Critical medical emergencies requiring off-shift or cross-coverage clinicians to access restricted patient data without compromising accountability or allowing unilateral rogue access.
5. **Regulatory Auditability:** NMC regulations require tamper-evident retention of audit events for a minimum of 3 years, necessitating cryptographic integrity checks on security-relevant actions.

---

## 2. Options Considered

### Authentication & Token Strategy
- **Option A: Stateful Session Cookies in Redis / DB**  
  *Pros:* Instant revocation per-session.  
  *Cons:* Distributed session lookups introduce latency on every high-throughput CDS endpoint; violates stateless REST architecture; increases infrastructure costs.
- **Option B: Cryptographically Signed JWTs with Server-Side Identity Derivation and In-Memory/Redis JTI Deny-List**  
  *Pros:* Stateless verification of claims (`sub`, `tenant_id`, `roles`, `permissions`); sub-millisecond local cryptographic validation; instant JTI revocation for logout and compromised tokens.  
  *Outcome:* **ACCEPTED**.

### Authorization Stance
- **Option A: Permissive by Default with Route Annotations**  
  *Pros:* Faster initial prototyping.  
  *Cons:* Critical security hazard; omission of an annotation exposes patient PHI. Rejected.
- **Option B: Deny by Default with Explicit Dependency Gates**  
  *Pros:* Unauthenticated requests are rejected immediately; explicit role and permission guards enforced at route entry points; tenant context strictly server-derived.  
  *Outcome:* **ACCEPTED**.

---

## 3. Decision (D-032)

We formally establish the MIND-DM Identity, Authorization, and Isolation Architecture:

1. **Deny-by-Default Security Stance:**
   - All protected routes require a cryptographically valid `Authorization: Bearer <JWT>` header.
   - Client headers such as `X-User-Role`, `X-Tenant-ID`, or query parameters are discarded and never used for authorization decisions.
   - All tenant and identity contexts are strictly derived from verified token payloads (`TokenPayload`).

2. **Role-Based and Permission-Based Access Control (RBAC):**
   - 6 discrete roles: `ROLE_SUPER_ADMIN`, `ROLE_CLINIC_ADMIN`, `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR`, `ROLE_PATIENT`, `ROLE_AUDITOR`.
   - 16 atomic permissions covering patient read/write, encounter sign, clinical plan modification, CDS generation, audit log view, and break-glass execution.
   - Strict medical signing constraint: `POST /api/v1/encounters/{id}/sign` strictly requires `ROLE_CLINICIAN_RMP` and `PERMISSION_ENCOUNTER_SIGN`.

3. **Anti-IDOR / Anti-BOLA Cross-Tenant Boundary Guard:**
   - Every resource retrieval verifies `resource.tenant_id == user.tenant_id`.
   - Any cross-tenant access attempt raises `403 Forbidden` (`DENY-03`) and logs a `CROSS_TENANT_ACCESS_DENIED` security alert to the audit ledger.

4. **Dual-Custody Emergency Break-Glass Access:**
   - Emergency elevation requires two distinct entities: a requesting clinician and an approving supervisor (`requesting_user_id != approving_supervisor_id`).
   - Self-approval is rejected (`422 Unprocessable Content`).
   - Ephemeral access grants expire automatically after 60 minutes.
   - All break-glass events are recorded in the audit ledger with reason and patient scope.

5. **Tamper-Evident Cryptographic Audit Ledger:**
   - Every security event (login, logout, cross-tenant denial, encounter sign, break-glass) is hashed via SHA-256 and chained to the previous event (`prev_hash`).
   - Automated regex scrubbing prevents PHI (names, emails, phones, Aadhaar numbers) from entering audit records.
   - `verify_integrity()` enables continuous mathematical verification of audit ledger immutability.

---

## 4. Consequences & Invariants

- **Security Gate Guarantee:** No route or controller may trust client-supplied identity metadata.
- **Statutory Audit Integrity:** Tampering with audit logs is mathematically detectable via cryptographic chain validation.
- **NMC Compliance:** Care coordinators or administrators can never forge or execute clinical encounter sign-offs.
- **Verification Proof:** Verified via automated pytest test suite `tests/security/test_v2_p37_authorization_and_isolation.py` (10 tests passing).
