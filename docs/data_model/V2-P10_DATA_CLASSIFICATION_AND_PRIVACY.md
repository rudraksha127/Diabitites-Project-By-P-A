# MIND-DM — Data Classification, Privacy & Sensitivity Matrix

**Document Identifier:** `V2-P10-PRIV-01`  
**Version:** 1.0 (Authoritative Data Governance Standard)  
**Standard Compliance:** Digital Personal Data Protection (DPDP) Act 2023, ISO/IEC 27701  
**Status:** Approved for Implementation  

---

## 1. Data Classification Tiers & Governance Rules

In compliance with the Digital Personal Data Protection Act 2023 (DPDP Act) and the National Medical Commission (NMC) regulations, all data stored within MIND-DM is classified into **five distinct sensitivity tiers**.

```
+---------------------------------------------------------------------------------------+
| SENSITIVITY TIER 1: Highly Sensitive Authentication & Secret Data                     |
| Passwords, TOTP Secrets, KMS Master Keys, Tenant Salt Secrets                        |
+---------------------------------------------------------------------------------------+
| SENSITIVITY TIER 2: Protected Health Information (PHI)                                |
| Blood Glucose, HbA1c, eGFR, Prescriptions, Doctor Notes, Lab PDF Scans               |
+---------------------------------------------------------------------------------------+
| SENSITIVITY TIER 3: Personal Identifiable Information (PII)                          |
| Patient Legal Name, Mobile Phone, Email Address, ABHA ID                              |
+---------------------------------------------------------------------------------------+
| SENSITIVITY TIER 4: De-Identified Retrospective Research Data                         |
| Time-Jittered Observations, Masked Random IDs, Standardized RxNorm Concepts           |
+---------------------------------------------------------------------------------------+
| SENSITIVITY TIER 5: System Telemetry & Aggregated Operational Metadata                |
| Request Latencies (p95), Server Error Rates, Batch Upload Row Counts                 |
+---------------------------------------------------------------------------------------+
```

---

## 2. Table & Column Sensitivity Mapping

| Table Name | Column Name | Sensitivity Tier | Data Classification | Encryption & Masking Method | DPDP Legal Basis |
|:---|:---|:---:|:---|:---|:---|
| `users` | `password_hash` | **Tier 1** | Highly Sensitive | Argon2id with random 128-bit salt | Authentication |
| `users` | `mfa_secret_encrypted` | **Tier 1** | Highly Sensitive | AES-256-GCM with AWS KMS Envelope Key | Authentication |
| `patients` | `full_name` | **Tier 3** | PII | Cleartext in RLS DB; Masked on Research Extracts (`P-****402`) | Purpose A Consent |
| `patients` | `phone_hash` | **Tier 3** | Pseudonymized PII | HMAC-SHA256 with Tenant Salt Secret; Raw phone NEVER stored | Purpose A Consent |
| `patient_identifiers`| `id_value_encrypted` | **Tier 3** | PII (ABHA / Aadhaar) | AES-256-GCM Envelope Encryption (KMS Key) | Statutory Consent |
| `observations` | `raw_value`, `canonical_value` | **Tier 2** | PHI | AES-256 at rest (AWS Aurora KMS); RLS isolated | Purpose A Consent |
| `observations` | `source_lab_name` | **Tier 2** | PHI / Provenance | AES-256 at rest; Accessible to treating clinician | Purpose A Consent |
| `medication_events` | `dosage_instruction` | **Tier 2** | PHI | AES-256 at rest; Linked to 5-tier semantics | Purpose A Consent |
| `encounters` | `clinical_notes` | **Tier 2** | Sensitive PHI | Restricted to `ROLE_CLINICIAN_RMP` within tenant | Purpose A Consent |
| `source_artifacts` | `storage_uri_encrypted` | **Tier 2** | PHI File Link | Encrypted S3 URI; Ephemeral 15m Pre-signed URLs | Purpose A Consent |
| `audit_blocks` | `chained_events_payload` | **Tier 2** | Audit Trail / PHI | Append-only; HMAC chained; WORM locked | Statutory Obligation |

---

## 3. Cryptographic Pseudonymization & De-Identification Protocol

For research extraction (Purpose C Consent only) and model training:
1. **Direct Identifier Stripping:** Names, phone hashes, email addresses, and clinic names are permanently removed from research data marts.
2. **Surrogate Key Generation:** Patient IDs are replaced with ephemeral research keys:
   $$\text{ResearchID} = \text{HMAC-SHA256}(\text{ResearchSalt}_{\text{annual}}, \text{InternalPatientUUID})$$
3. **Temporal Jittering (De-Identification):** Observation timestamps are jittered by a uniform random offset between $-14\text{ and }+14\text{ days}$ per patient:
   $$t_{\text{research}} = t_{\text{actual}} + \Delta t_{\text{patient}}, \quad \Delta t_{\text{patient}} \sim \mathcal{U}(-14, 14)\text{ days}$$
   This preserves exact relative inter-visit intervals (e.g. 90-day HbA1c cycles) while mathematically preventing cross-referencing with external laboratory receipts.
4. **Age Clamping:** Patients aged $>89\text{ years}$ are clamped to a categorical bin `89+` to prevent outlier re-identification.

---

## 4. Statutory Data Retention & Erasure Safe Harbor

In compliance with the interplay between the DPDP Act 2023 and the National Medical Commission (NMC) Regulations 2002:

| Record Category | Governing Statute | Mandatory Retention Period | Post-Retention Action |
|:---|:---|:---:|:---|
| **Clinical Consultation Records** | NMC Regulations 2002 (Sec 1.3) | **3 Years** from encounter date | Pseudonymize PII upon patient erasure request; retain clinical data until 3-year statutory safe harbor elapses. |
| **Inpatient / Surgical Records** | NMC Regulations 2002 | **3 Years** | N/A (MIND-DM is outpatient only). |
| **Audit Ledger Blocks** | ISO 27001 / DPDP Act | **5 Years** | Permanent WORM retention for regulatory compliance. |
| **Non-Clinical Demographics** | DPDP Act 2023 (Sec 6 & 12) | **Until Consent Revoked** | Permanent cryptographic erasure within 72 hours of validated request. |
