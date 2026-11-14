# MIND-DM Clinical Data Privacy, Governance & Sovereign Security

This document outlines the statutory privacy compliance, de-identification protocols, tenant isolation, and audit logging enforced across all dataset handling in MIND-DM.

---

## 1. Statutory Compliance Framework

MIND-DM adheres strictly to sovereign healthcare data regulations:

1. **Digital Personal Data Protection (DPDP) Act 2023 (India):**
   * Clear, informed consent management with purpose limitation.
   * Right to erasure, correction, and unmerge.
   * Data sovereignty: Primary health data storage and processing remain within sovereign Indian infrastructure.
2. **HIPAA Safe Harbor Method (45 CFR § 164.514(b)(2)):**
   * Removal of all 18 specified direct and indirect patient identifiers.
   * Dates shifted or truncated to year/month; ages above 89 aggregated.
3. **Non-Device Clinical Decision Support (CDS):**
   * Meets US FDA 21 U.S.C. 360j(o)(1)(E) and CDSCO Medical Device Rules 2017.
   * Fixed `is_diagnostic: false` with permanent non-diagnostic watermarks on all responses.
   * Treating Registered Medical Practitioners (RMPs) retain complete clinical judgment.

---

## 2. Inviolable Governance Policy: ZERO PATIENT DATA IN SOURCE CONTROL

> [!CAUTION]
> **STRICT SECURITY INVARIANT: NO PROTECTED HEALTH INFORMATION (PHI) IN GIT**
> Under no circumstances may raw identified clinical files, real patient names, actual ABHA numbers, or unmasked contact details be committed to version control.

* The `data/` volume is strictly isolated from frontend (Vercel) and backend (Render) deployment bundles.
* Source git repositories contain only pseudonymized, de-identified canonical parquets or synthetic fixtures.
* Automated CI pre-commit hooks scan for potential PII/PHI patterns (Aadhaar, Indian mobile numbers, email addresses, credit cards).

---

## 3. De-Identification & Pseudonymization Pipeline

Before ingestion into `data/canonical/`, all source clinical datasets undergo automated de-identification via `mind_dm.data.ingestion.pii_scrubber`:

* **Identifier Hashing:** Direct hospital MRNs and patient names are replaced with deterministic SHA-256 hashed patient keys (`MIND-PAT-SHA-...`, `MIND-PAT-UCI-...`).
* **Phone Number Masking & Salted Hashing:**
  * Masked display: `+91-XXXXX-1234`
  * Hash: `HMAC-SHA256(phone_e164, tenant_secret_salt)`
* **ABHA Address Pseudonymization:** `ABHA-IND-XXXX-XXXX`
* **Address & Free-Text Redaction:** Scrubbing of demographic narrative notes and geographic indicators down to state/district level.

---

## 4. Multi-Tenant Cryptographic Isolation

MIND-DM is designed for multi-tenant hospital deployment (e.g., Apollo Hospitals Delhi, Max Healthcare Gurgaon):

* **Tenant Keying:** Every patient, encounter, observation, and prediction record is strictly keyed by `tenant_id`.
* **Zero Cross-Tenant Leakage:** Server-side authorization dependencies (`assert_tenant_isolation`) cryptographically verify that an authenticated clinician cannot read or query patient records belonging to a different tenant organization (preventing BOLA/IDOR vulnerabilities).

---

## 5. Tamper-Evident Audit Ledger

Every access, search, update, patient merge, or wrong-patient unmerge correction is cryptographically sealed in an append-only audit ledger (`mind_dm.security.audit.audit_ledger`):

* **Cryptographic Event Hash:**
  $$\text{Hash}_i = \text{SHA256}(\text{Hash}_{i-1} \parallel \text{Timestamp} \parallel \text{ActorID} \parallel \text{Action} \parallel \text{ResourceID})$$
* **Immutable Audit Trail:** Any retroactive modification to past clinical review records breaks the hash chain, enabling immediate tampering detection.
