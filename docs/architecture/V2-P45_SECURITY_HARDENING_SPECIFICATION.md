# V2-P45: Security, Privacy & Reliability Hardening Technical Specification

**Document ID:** MIND-DM-ARCH-P45-001  
**Execution Phase:** Phase 6 — Application Foundation, QA & Pilot Launch (Stage 46 of 49)  
**Status:** APPROVED FOR STAGING & PILOT  
**Architect:** Systems Architecture Reviewer & Lead Security Engineer  

---

## 1. System Architecture Overview

The Security, Privacy & Reliability Hardening subsystem provides defensive security controls, statutory privacy enforcement, malware inspection, and multi-region sovereign disaster recovery:

```
                            [ Incoming HTTP Request ]
                                        │
                                        ▼
                   ┌──────────────────────────────────────────┐
                   │        RateLimitingMiddleware            │
                   │  • TIER_AUTH (10 req/min)                │
                   │  • TIER_WRITE (60 req/min)               │
                   │  • TIER_READ (300 req/min)               │
                   │  • 429 Retry-After on Over-Quota         │
                   └────────────────────┬─────────────────────┘
                                        │
                                        ▼
                   ┌──────────────────────────────────────────┐
                   │       SecurityHeadersMiddleware          │
                   │  • HSTS, CSP, X-Frame, nosniff           │
                   │  • X-CDS-Statutory-Disclaimer            │
                   │  • X-CDS-Diagnostic-Device: false        │
                   └────────────────────┬─────────────────────┘
                                        │
                                        ▼
                   ┌──────────────────────────────────────────┐
                   │        FastAPI Route Execution           │
                   │  ┌─────────────────────────────────────┐ │
                   │  │ UploadGuard: Magic Bytes & Anti-XSS │ │
                   │  ├─────────────────────────────────────┤ │
                   │  │ RetentionService: DPDP Dissociation │ │
                   │  ├─────────────────────────────────────┤ │
                   │  │ DisasterRecoveryService: Backups    │ │
                   │  ├─────────────────────────────────────┤ │
                   │  │ AccessReviewService: PoLP Audit     │ │
                   │  └─────────────────────────────────────┘ │
                   └────────────────────┬─────────────────────┘
                                        │
                                        ▼
                   ┌──────────────────────────────────────────┐
                   │           PhiSanitizerEngine             │
                   │  • Deep recursive dict/list scrubber     │
                   │  • Redact Phone, Aadhaar, PAN, ABHA, JWT │
                   │  • assert_zero_phi_leak validation       │
                   └────────────────────┬─────────────────────┘
                                        │
                                        ▼
                            [ Outgoing HTTP Response ]
```

---

## 2. Component Specifications

### 2.1 Sliding-Window Rate Limiter (`src/mind_dm/security/rate_limiter.py`)
- **Data Structure:** Thread-safe in-memory sliding window using `threading.RLock()`.
- **Window Eviction:** Drops timestamps older than the sliding window (`time.time() - tier.window_seconds`).
- **Quota Tiers:**
  - `TIER_AUTH`: 10 requests / 60 seconds (Auth endpoints: `/api/v1/auth/*`).
  - `TIER_WRITE`: 60 requests / 60 seconds (Mutating methods: `POST`, `PUT`, `DELETE`, `PATCH`).
  - `TIER_READ`: 300 requests / 60 seconds (Read-only methods: `GET`, `OPTIONS`, `HEAD`).
- **Anti-Brute-Force Account Lockout:**
  - Tracks consecutive failed logins per identity (username/email).
  - Triggers lockout when `failures >= 5` within 15 minutes (`900s`).
  - Account automatically unlocks after lockout expiration or upon verified password reset.

### 2.2 Deep Recursive PHI Redaction Engine (`src/mind_dm/security/phi_sanitizer.py`)
- **Authoritative Regex Scrubber:**
  - ABHA ID: `\b\d{2}[\-]\d{4}[\-]\d{4}[\-]\d{4}\b` $\to$ `[REDACTED_ABHA]`
  - Aadhaar: `(?<![\d\-])\b\d{4}[\s\-]\d{4}[\s\-]\d{4}\b` $\to$ `[REDACTED_AADHAAR]`
  - Indian Phone: `(?<!\d)(?:\+91[\-\s]?|0)?[6-9]\d{4}[\-\s]?\d{5}\b` $\to$ `[REDACTED_PHONE]`
  - Income Tax PAN: `\b[A-Z]{5}[0-9]{4}[A-Z]\b` $\to$ `[REDACTED_PAN]`
  - Email: `\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b` $\to$ `[REDACTED_EMAIL]`
  - Bearer JWT: `Bearer\s+[A-Za-z0-9\-_=]+\.[A-Za-z0-9\-_=]+...` $\to$ `Bearer [REDACTED_JWT]`
- **Recursive Dict Scrubber:**
  - Traverses nested dictionaries, lists, sets, and primitive values.
  - Masks sensitive field keys (`password`, `phone_e164`, `aadhaar`, `pan`, `token`, etc.) with `[REDACTED]`.
- **Zero-PHI Assertion:**
  - `assert_zero_phi_leak(payload)` scans strings for unmasked Aadhaar or phone patterns, raising `ValueError` on any violation.

### 2.3 Two-Phase Cryptographic Dissociation Service (`src/mind_dm/security/retention.py`)
- **Phase 1 (Immediate Shredding):**
  - Requires `ROLE_CLINIC_ADMIN` or `ROLE_PLATFORM_OPERATOR`.
  - Requires confirmation phrase: `"CONFIRM_PERMANENT_DISSOCIATION"`.
  - Atomically shreds identifiable demographics in `patient_registry_service._patients`.
  - Replaces `full_name` with `[DISSOCIATED_DATA_PRINCIPAL]`.
  - Masks `phone_masked` to `+91 000*** **000`.
  - Replaces `phone_hash` with random shredded UUID hash to prevent query matching.
  - Updates status to `PatientStatus.DISSOCIATED_CLINICAL_ARCHIVE`.
  - Issues immutable `DissociationReceipt` with SHA-256 audit digest.
- **Phase 2 (Statutory Retention Lock):**
  - Fixes retention window to 1095 days (3 years) per NMC rules.
  - Sets `eligible_for_hard_purge: false` until statutory expiration.

### 2.4 Secure Upload Guard (`src/mind_dm/security/upload_guard.py`)
- **Inspection Pipeline:**
  1. File size check: $1\text{ byte} \le \text{size} \le 10\text{ MB}$.
  2. Filename traversal inspection: blocks `../`, `..\\`, control chars.
  3. Magic-byte signature detection:
     - PDF: starts with `b"%PDF-"`
     - PNG: starts with `b"\x89PNG\r\n\x1a\n"`
     - JPEG: starts with `b"\xff\xd8\xff"`
  4. Executable header detection:
     - Windows PE: starts with `b"MZ"`
     - Linux ELF: starts with `b"\x7fELF"`
     - Java Bytecode: starts with `b"\xca\xfe\xba\xbe"`
  5. Script payload detection: scans for `b"<script"`, `b"javascript:"`, `b"onload="`.
- **Output:** Returns `FileInspectionResult` with `is_safe: bool`, `detected_mime: str`, and `threats_detected: List[str]`.

### 2.5 Sovereign Multi-Region Disaster Recovery (`src/mind_dm/security/disaster_recovery.py`)
- **Backup Snapshot:**
  - Atomically copies patient registry, medication ledger, and chained audit ledger.
  - Serializes canonical JSON and computes SHA-256 checksum.
  - Envelope-encrypts with simulated AES-256-GCM.
  - Returns `BackupManifest` containing backup ID, checksum, record counts, and region (`Zoho Sovereign Cloud - Chennai Primary`).
- **Automated Restore Drill:**
  - Validates checksum identity against manifest.
  - Deserializes state and asserts complete record fidelity.
  - Benchmarks RTO against SLA (< 15 min) and RPO (< 5 min).
  - Returns `DrRestoreDrillReport` with status `RESTORE_VERIFIED_SUCCESS`.

---

## 3. REST API Routes (`src/mind_dm/api/routes/security_ops.py`)

| Method | Path | Required Role | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/security/retention/dissociate` | `ROLE_CLINIC_ADMIN`, `ROLE_PLATFORM_OPERATOR` | Execute DPDP Act 2023 Two-Phase Cryptographic Dissociation |
| `GET` | `/api/v1/security/retention/{patient_id}` | `ROLE_CLINIC_ADMIN`, `ROLE_CLINICIAN_RMP` | Inspect statutory retention policy & dissociation standing |
| `POST` | `/api/v1/security/dr/backup` | `ROLE_PLATFORM_OPERATOR`, `ROLE_CLINIC_ADMIN` | Create AES-256-GCM encrypted sovereign backup snapshot |
| `POST` | `/api/v1/security/dr/restore-drill/{backup_id}` | `ROLE_PLATFORM_OPERATOR`, `ROLE_CLINIC_ADMIN` | Execute automated disaster recovery restore drill |
| `GET` | `/api/v1/security/dr/backups` | `ROLE_PLATFORM_OPERATOR`, `ROLE_CLINIC_ADMIN` | List sovereign backup manifests |
| `GET` | `/api/v1/security/access-review` | `ROLE_CLINIC_ADMIN`, `ROLE_PLATFORM_OPERATOR` | Generate quarterly least-privilege access review audit |
| `POST` | `/api/v1/security/rate-limit/reset` | `ROLE_PLATFORM_OPERATOR`, `ROLE_CLINIC_ADMIN` | Reset sliding-window rate limit counters for testing |
