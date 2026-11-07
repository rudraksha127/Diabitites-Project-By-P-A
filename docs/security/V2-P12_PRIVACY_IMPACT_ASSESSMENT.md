# MIND-DM — Privacy Impact Assessment (PIA) & DPDP Act 2023 Compliance

**Document Identifier:** `V2-P12-PIA-01`  
**Regulatory Frameworks:** Digital Personal Data Protection Act (DPDP Act) 2023, National Medical Commission (NMC) Regulations 2023, DISHA / ISO 27701  
**Classification:** Confidential Governance Document  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Executive Summary & Legal Basis

The Digital Personal Data Protection Act, 2023 (DPDP Act 2023) establishes a modern regulatory regime governing the processing of digital personal data in India. In the context of MIND-DM:
- **Clinic Partner (Hospital / Polyclinic):** Acts as the **Data Fiduciary** determining the purpose and means of clinical processing.
- **MIND-DM Platform:** Acts as the **Data Processor** processing personal data exclusively on behalf of and under the documented instructions of the Data Fiduciary.
- **Patient:** The **Data Principal** whose personal health data is processed.

### Lawful Grounds for Processing
1. **Consent (DPDP Section 6):** Granular, free, specific, informed, unconditional, and unambiguous consent collected prior to processing non-emergency longitudinal records.
2. **Certain Legitimate Uses (DPDP Section 7(c) & 7(d)):** Processing necessary for responding to a medical emergency involving threat to life, or taking measures to provide medical treatment or health services during an epidemic or public health threat.

---

## 2. Data Lifecycle & Classification Matrix

| Data Classification Tier | Specific Data Elements | Storage Location & Encryption | Retention Period | Deletion / Erasure Rule |
|:---|:---|:---|:---|:---|
| **Tier 1: Direct Identifiers (PII)** | Patient Name, Phone Number, Email, Govt ABHA ID, Clinic MRN | PostgreSQL (Column-Level AES-256-GCM via KMS) | Active treatment duration + statutory window | Irreversible cryptographic erasure on consent withdrawal (subject to NMC Safe Harbor) |
| **Tier 2: Protected Health Info (PHI)** | HbA1c, FPG, PPG, Blood Pressure, 5-Tier Medication Events | PostgreSQL (Encrypted tablespaces, RLS protected) | 3 Years mandatory (NMC RMP Regulations 2023) | Retained in pseudonymized state for legal defense; dissociated from Direct Identifiers |
| **Tier 3: Raw Source Artifacts** | Scanned lab PDFs, uploaded CSV/XLSX workbooks | S3 Bucket (Object Lock WORM, KMS encrypted) | 3 Years mandatory | Vault retention locked; access restricted to compliance audits |
| **Tier 4: Derived & Model Features** | Longitudinal trajectories, PDC adherence scores, calibrated risk | Redis (Transient cache) & In-Memory ML serving | Session duration (15 min cache) | Automated TTL eviction |
| **Tier 5: Audit & Security Logs** | IP address, User Agent, User ID, Timestamp, Action code | CloudWatch Logs (Immutable WORM, Zero PHI) | 7 Years (CERT-In mandate) | Append-only; no deletion permitted |

---

## 3. Reconciliation: DPDP Erasure vs. NMC 3-Year Medical Record Mandate

A major compliance conflict exists between:
- **DPDP Act 2023 Section 12(3):** Data Principal has the right to erasure of personal data unless retention is necessary for compliance with any law.
- **NMC Regulations 2023 Section 27:** Registered Medical Practitioners (RMPs) are legally obligated to maintain inpatient and outpatient medical records for a minimum period of **3 years** from the date of commencement of treatment to defend against medical negligence proceedings before State Medical Councils or Consumer Courts.

### MIND-DM Compliance Resolution: Two-Phase "Cryptographic Dissociation"
When a Data Principal exercises their Right to Erasure:
1. **Immediate Step (Direct Identifiers):** Direct PII (Name, Phone Number, ABHA ID) is cryptographically erased from active tables. The cryptographic Data Encryption Key (DEK) used for that patient's column-level encryption is securely wiped.
2. **Statutory Step (Clinical Data):** Clinical observations (HbA1c, glucose, medications) are retained in an isolated, pseudonymized archive linked only to a random 128-bit hash. No clinician or user can view the patient by name or phone. The record is permanently purged upon expiration of the 3-year NMC window.

---

## 4. Data Principal Rights Fulfillment Workflows

### 4.1 Right to Access & Summary (Section 11)
- Data Principal may request a readable summary of processed data and identities of all doctors/care coordinators who accessed the record.
- **Workflow:** Clinic Admin verifies identity -> Triggers `/api/v1/privacy/requests/{id}/export` -> System generates a digitally signed PDF summary containing all observations, medication timeline, and access log within 72 hours.

### 4.2 Right to Correction & Completion (Section 12)
- Erroneous lab entries (e.g. inverted fasting vs postprandial glucose) can be corrected by the treating RMP.
- **Workflow:** RMP creates a correction entry -> System preserves the original erroneous row with status `SUPERSEDED` -> New entry is stamped with `recorded_time` and links to the superseded row ID -> Full provenance is maintained in the audit trail.

### 4.3 Right of Grievance Redressal (Section 13)
- MIND-DM provides a built-in Grievance Redressal mechanism for Data Principals.
- Dedicated email and web form routes tickets to the Data Protection Officer (DPO). Maximum SLA for response is **7 business days**.

---

## 5. De-Identification Standard for Secondary Research (D-004)

To prevent privacy leakage during academic or algorithm benchmarking research:
1. **Identifier Stripping:** Names, phone numbers, email addresses, MRNs, ABHA IDs, and clinic names are completely removed.
2. **Temporal Jittering:** All timestamps (`effective_time`, `recorded_time`) are shifted by a consistent pseudo-random offset between $-14$ days and $+14$ days per patient. Interval distances between successive visits remain mathematically preserved.
3. **Quasi-Identifier Truncation:**
   - Ages $> 89$ years are aggregated into a single category (`90+`).
   - Indian postal PIN codes are truncated to the first 3 digits (sorting district).
4. **Zero Re-Identification Invariant:** Datasets prepared for Track A / Track B research are run through an automated re-identification risk auditor prior to export.
