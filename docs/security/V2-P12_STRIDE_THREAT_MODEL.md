# MIND-DM — STRIDE Threat Model & Risk Analysis

**Document Identifier:** `V2-P12-STR-01`  
**Classification:** Internal Technical Architecture  
**Methodology:** Microsoft STRIDE + DREAD Quantitative Scoring  
**Target System:** MIND-DM Modular Monolith (AWS Mumbai / On-Premise Staging)  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Scope, Methodology & Objectives

This threat model identifies, assesses, and mitigates security and safety risks across the complete attack surface of the MIND-DM system. As a clinical intelligence platform handling sensitive patient health information (PII/PHI) and providing Clinical Decision Support (CDS) to Registered Medical Practitioners (RMPs), threat modeling must guarantee both data confidentiality and clinical patient safety.

### 1.1 Methodology
- **STRIDE Categorization:**
  - **S**poofing (Identity compromise)
  - **T**ampering (Data corruption or malicious modification)
  - **R**epudiation (Denial of clinical action or audit deletion)
  - **I**nformation Disclosure (Breach of PHI or model IP)
  - **D**enial of Service (Disruption of acute clinic operations)
  - **E**levation of Privilege (Bypassing RBAC or cross-tenant isolation)
- **DREAD Quantitative Scoring:**  
  Risk Score = $(D + R + E + A + D) / 5$, where each factor is rated from 1 (Low) to 10 (Critical):
  - **D**amage Potential (Harm to clinical care, financial, or privacy)
  - **R**eproducibility (Ease of replicating the exploit)
  - **E**xploitability (Technical skill/resources required)
  - **A**ffected Users (Percentage of tenants or patients impacted)
  - **D**iscoverability (Ease of discovering the vulnerability)
  - **Severity Bands:** Critical ($\ge 8.0$), High ($6.0 - 7.9$), Medium ($4.0 - 5.9$), Low ($< 4.0$).

---

## 2. Exhaustive STRIDE Threat Analysis across 10 Domains

### Surface 1: Identity & Authentication Bypass
| Threat ID | STRIDE | Threat Description & Attack Vector | DREAD (D/R/E/A/D) | Severity | Technical Countermeasure | Owner | Verification Test |
|:---|:---:|:---|:---:|:---:|:---|:---|:---|
| **TH-ID-01** | Spoofing | Brute-force or credential stuffing of clinician accounts; session hijacking via stolen JWT. | 8/8/6/8/7 (7.4) | **High** | Mandatory TOTP MFA; bcrypt cost 12; Redis-backed JWT revocation list; 15-minute short token expiry; rate limit 10 attempts/min/IP. | Auth Lead | `CT-AUT-01`, Auth integration fuzzing |
| **TH-ID-02** | Elevation | Clinic Coordinator claims RMP privileges by tampering with JWT payload claim `roles`. | 9/9/4/5/5 (6.4) | **High** | Asymmetric Ed25519 token signatures verified on every API call; database-level role verification on critical clinical endpoints (`/cds/evaluate`, `/encounters/{id}/sign`). | Backend Sec | JWT tamper test suite |

### Surface 2: Patient Misidentification & Collision
| Threat ID | STRIDE | Threat Description & Attack Vector | DREAD (D/R/E/A/D) | Severity | Technical Countermeasure | Owner | Verification Test |
|:---|:---:|:---|:---:|:---:|:---|:---|:---|
| **TH-PT-01** | Tampering | Concurrent creation of patients with identical national ID (ABHA) or phone leads to overwriting records. | 9/7/5/4/6 (6.2) | **High** | Unique partial indexes per tenant; deterministic HMAC-SHA256 phone search token; atomic transaction isolation `SERIALIZABLE` during patient merge. | Data Eng | `CT-PAT-03` Concurrent merge fixture |
| **TH-PT-02** | Spoofing | Malicious actor supplies mismatched patient ID during lab upload, injecting one patient's HbA1c into another's chart. | 9/8/5/4/6 (6.4) | **High** | Two-factor patient matching (Internal MRN + Date of Birth + Gender); quarantine staging for any discrepancy $> 0$ confidence. | Clinical Modeler | `CT-ING-04` Mismatch quarantine test |

### Surface 3: Organization & Tenant Isolation (Multi-Tenancy)
| Threat ID | STRIDE | Threat Description & Attack Vector | DREAD (D/R/E/A/D) | Severity | Technical Countermeasure | Owner | Verification Test |
|:---|:---:|:---|:---:|:---:|:---|:---|:---|
| **TH-TN-01** | Info Disclosure / Elevation | Clinician from Tenant A injects Tenant B UUID into URL parameter `/patients/{id}` (IDOR). | 10/9/8/9/8 (8.8) | **CRITICAL** | PostgreSQL Row-Level Security (`app.current_tenant_id`) enforced at DB session level; FastAPI dependency injects tenant from validated JWT. | Sec Arch | `CT-TEN-01` IDOR cross-tenant automated suite |
| **TH-TN-02** | Tampering | Tenant A runs SQL injection to drop RLS policies or query underlying raw tables. | 10/6/4/10/5 (7.0) | **High** | SQLAlchemy ORM parameterized queries; non-superuser DB role (`mind_app_user`) lacks `BYPASSRLS` and `ALTER TABLE` privileges. | DBA | SAST SQLi scan + privilege audit |

### Surface 4: Malicious File Ingestion & Uploads
| Threat ID | STRIDE | Threat Description & Attack Vector | DREAD (D/R/E/A/D) | Severity | Technical Countermeasure | Owner | Verification Test |
|:---|:---:|:---|:---:|:---:|:---|:---|:---|
| **TH-UP-01** | DoS / Tampering | Attacker uploads 500MB decompressed Zip Bomb or Excel formula injection (`=cmd|' /C...'`). | 8/9/7/7/7 (7.6) | **High** | Max upload cap 25MB enforced at Nginx/Gateway; safe CSV stream parsing without formula execution; ClamAV virus scan on S3 landing bucket. | DevOps | `CT-ING-01` Malformed payload rejection |
| **TH-UP-02** | Tampering | Corrupted CSV with invalid units (`mmol/L` without unit label) corrupts patient HbA1c trajectory. | 9/8/6/5/6 (6.8) | **High** | Dual representation schema (`raw_value` + `canonical_value`); strict Pydantic range validation; human quarantine review queue. | Data Eng | Ingestion boundary test suite |

### Surface 5: Report Exports & Data Exfiltration
| Threat ID | STRIDE | Threat Description & Attack Vector | DREAD (D/R/E/A/D) | Severity | Technical Countermeasure | Owner | Verification Test |
|:---|:---:|:---|:---:|:---:|:---|:---|:---|
| **TH-EX-01** | Info Disclosure | Rogue employee mass-exports all patient clinical records to local CSV. | 10/8/6/9/7 (8.0) | **CRITICAL** | Strict rate limits (10 exports/day/clinic); dual authorization (`ROLE_CLINIC_ADMIN` + 2FA challenge); immutable audit logging to CloudWatch/WORM. | Compliance Lead | Export rate limiter test |
| **TH-EX-02** | Info Disclosure | Statutory non-device disclaimer is stripped from exported PDF summaries, causing off-label diagnostic reliance. | 8/8/5/6/7 (6.8) | **High** | Embedded, un-editable SVG/PDF watermark stamped directly into the layout engine during PDF generation; digital signature on PDF exports. | Frontend Lead | PDF generator visual regression |

### Surface 6: REST APIs & Network Perimeter
| Threat ID | STRIDE | Threat Description & Attack Vector | DREAD (D/R/E/A/D) | Severity | Technical Countermeasure | Owner | Verification Test |
|:---|:---:|:---|:---:|:---:|:---|:---|:---|
| **TH-AP-01** | DoS | Distributed Denial of Service floods `/cds/evaluate` with synthetic requests, crashing clinic consultations. | 8/8/7/8/8 (7.8) | **High** | AWS WAF rate-limiting rules (100 req/5min/IP); Redis token-bucket per-tenant throttling; connection timeout 10s. | SRE Lead | Locust load testing suite |
| **TH-AP-02** | Repudiation | Clinician modifies prescription history and denies doing so during medical liability dispute. | 9/7/5/4/5 (6.0) | **High** | Immutable append-only `medication_events` ledger; PostgreSQL triggers reject `UPDATE` and `DELETE`; full SHA-256 audit entry recorded. | Backend Lead | `CT-AUD-01` Trigger immutability test |

### Surface 7: Storage & Key Management
| Threat ID | STRIDE | Threat Description & Attack Vector | DREAD (D/R/E/A/D) | Severity | Technical Countermeasure | Owner | Verification Test |
|:---|:---:|:---|:---:|:---:|:---|:---|:---|
| **TH-ST-01** | Info Disclosure | Compromise of physical database volume or unencrypted database snapshot by cloud insider. | 10/6/3/10/4 (6.6) | **High** | AWS RDS AES-256 KMS customer-managed key encryption; column-level AES-256-GCM encryption for national IDs and phone numbers. | Sec Arch | AWS KMS configuration audit |
| **TH-ST-02** | Tampering | Malicious modification of raw uploaded lab PDF artifacts in S3 storage bucket. | 9/6/4/6/5 (6.0) | **High** | S3 Object Lock (Compliance mode WORM); database stores SHA-256 checksum of original file; verification on retrieval. | Sec Arch | S3 Object Lock verification |

### Surface 8: In-Process Machine Learning Model Serving
| Threat ID | STRIDE | Threat Description & Attack Vector | DREAD (D/R/E/A/D) | Severity | Technical Countermeasure | Owner | Verification Test |
|:---|:---:|:---|:---:|:---:|:---|:---|:---|
| **TH-ML-01** | Tampering | Adversarial clinical inputs engineered to trick model into suppressing severe hypoglycemia alerts. | 9/6/4/5/5 (5.8) | **Medium** | Clinician Rule Invariant: Deterministic clinical rule overrides model output if actual blood glucose $< 70\text{ mg/dL}$; conformal abstention flags. | ML Lead | `tests/test_baselines/` override tests |
| **TH-ML-02** | Info Disclosure | Membership inference attack on model weights to determine if a specific patient was in the training set. | 7/5/3/4/4 (4.6) | **Medium** | Research models trained solely on public de-identified datasets (Shanghai, MIMIC); differential privacy $\epsilon$ budget tracked; no direct weight download API. | ML Lead | Model governance review |

### Surface 9: Research De-Identification & Secondary Use
| Threat ID | STRIDE | Threat Description & Attack Vector | DREAD (D/R/E/A/D) | Severity | Technical Countermeasure | Owner | Verification Test |
|:---|:---:|:---|:---:|:---:|:---|:---|:---|
| **TH-RS-01** | Info Disclosure | Re-identification of outpatient records via quasi-identifiers (Date of Birth + PIN code + Event Date). | 9/6/5/7/5 (6.4) | **High** | Safe Harbor de-identification: Ages $>89$ grouped; 3-digit PIN codes only; timestamp jittering ($\pm 14$ days per patient); random surrogate IDs. | Privacy Officer | `tests/test_contracts/` de-id audit |

### Surface 10: Backups & Disaster Recovery
| Threat ID | STRIDE | Threat Description & Attack Vector | DREAD (D/R/E/A/D) | Severity | Technical Countermeasure | Owner | Verification Test |
|:---|:---:|:---|:---:|:---:|:---|:---|:---|
| **TH-BK-01** | Tampering / DoS | Ransomware encrypts production RDS database and primary backups. | 10/7/4/10/5 (7.2) | **High** | Cross-region (Mumbai to Hyderabad) air-gapped immutable backup vault; AWS Backup Vault Lock; RPO 15 min, RTO 2 hours. | SRE Lead | Disaster recovery drill script |

---

## 3. High & Critical Threat Summary & Verification Accountability

| Threat ID | Description | Severity | Countermeasure Summary | Owner | Automated Verification |
|:---|:---|:---:|:---|:---|:---|
| **TH-TN-01** | Multi-Tenant IDOR Breach | **CRITICAL** | PostgreSQL RLS + JWT Tenant Session Injection | Sec Arch | `pytest tests/test_security/test_rls_isolation.py` |
| **TH-EX-01** | Mass Clinical Data Exfiltration | **CRITICAL** | Export rate limits, 2FA re-auth, WORM audit logging | Compliance | `pytest tests/test_security/test_export_limits.py` |
| **TH-AP-01** | CDS Evaluation API DDoS | **High** | AWS WAF token bucket rate limiting (100/5m) | SRE Lead | `locust -f tests/load/locustfile.py` |
| **TH-UP-01** | Malicious File Upload (Zip/Formula) | **High** | 25MB gateway cap, ClamAV, safe CSV parsing | DevOps | `pytest tests/test_security/test_file_uploads.py` |
| **TH-ID-01** | Clinician Account Takeover | **High** | TOTP MFA, bcrypt 12, Redis token revocation | Auth Lead | `pytest tests/test_security/test_mfa_auth.py` |
| **TH-BK-01** | Ransomware / Backup Destruction | **High** | AWS Backup Vault Lock with WORM compliance | SRE Lead | Terraform compliance check |
