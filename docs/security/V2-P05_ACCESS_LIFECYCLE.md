# MIND-DM — Identity & Access Lifecycle Management

**Document Identifier:** `V2-P05-LIFE-01`  
**Security Standard:** NIST SP 800-63B (Digital Identity Guidelines - Authentication & Lifecycle)  
**Governance:** Zero Trust Identity & Complete Server-Side Verification  

---

## 1. Identity Lifecycle Workflow

```mermaid
stateDiagram-v2
    [*] --> Invited: Clinic Admin issues invitation
    Invited --> Verified: User accepts & completes MFA setup
    Verified --> Active: Server validates RMP license / role
    Active --> Active: Routine session renewal & JWT rotation
    Active --> Suspended: Inactivity / Security alert / Admin lock
    Suspended --> Active: Administrative re-verification
    Active --> Offboarded: Departure / Membership revocation
    Suspended --> Offboarded: Permanent deletion
    Offboarded --> [*]: Audit records retained in WORM storage
```

---

## 2. Granular Lifecycle Stages

### 2.1 Stage 1: Invitation & Onboarding
1. **Initiation:** Only a verified `CLINIC_ADMIN` can trigger a staff invitation via `POST /api/v1/admin/invitations`.
2. **Cryptographic Token:** System generates a high-entropy, single-use invitation token valid for **48 hours**.
3. **Medical Credentialing Gate for Clinicians:** When inviting a `CLINICIAN_RMP`, the registration form mandates entry of:
   - State Medical Council Registration Number (e.g., KMC, DMC, MMC).
   - Medical Council Registration Year.
   - Primary Medical Specialty (Internal Medicine, Endocrinology, Diabetology).
   - The system validates registration format before activation.

### 2.2 Stage 2: Authentication & Multi-Factor Authentication (MFA)
1. **Password Policy:** Minimum 12 characters, requiring uppercase, lowercase, numeric, and special symbols; checked against known compromised password databases (HaveIBeenPwned API hash check).
2. **Mandatory MFA:** Multi-Factor Authentication via Time-based One-Time Password (TOTP RFC 6238; Google Authenticator, Microsoft Authenticator) or WebAuthn hardware security keys is **MANDATORY for all administrative and clinical accounts**. SMS-based OTP is permitted only as a fallback for patient viewer roles.
3. **Session Tokens:**
   - **Access Token:** Short-lived JWT (15-minute validity) signed using asymmetric Ed25519 or RSA-4096 private key.
   - **Refresh Token:** Cryptographically random 256-bit opaque string stored hashed in Redis with absolute 7-day expiration and rotation on every refresh.

### 2.3 Stage 3: Active Credential Rotation & Session Revocation
1. **JWT Key Rotation:** Asymmetric signing keys rotate every 90 days with a 24-hour overlapping verification grace period.
2. **Instant Session Revocation:** Upon password reset, role modification, or suspension, all active refresh tokens for the user are immediately blacklisted in Redis with a Time-To-Live matching token expiry. Subsequent API requests fail immediately.
3. **Inactivity Timeout:** Web application sessions automatically terminate after **15 minutes of user inactivity** on consultation cabin workstations.

### 2.4 Stage 4: Offboarding & Departure Protocol
1. **Trigger:** Employee termination, resignation, or clinic contract expiration.
2. **Immediate Revocation (SLA $<5$ minutes):**
   - Clinic Admin revokes membership (`DELETE /api/v1/admin/memberships/{id}`).
   - All active JWTs and refresh tokens invalidated across all devices.
   - User removed from clinic PostgreSQL tenant boundary; zero ongoing access.
3. **Record Immutability:** Historical audit records, previously signed encounter notes, and diagnostic reviews authored by the departing physician **remain intact and permanently attributed to their historical user ID**; accounts are marked `OFFBOARDED`, never physically deleted from audit ledgers.
