# MIND-DM — Security & Privacy Control Matrix

**Document Identifier:** `V2-P12-CTL-01`  
**Classification:** Authoritative Technical Standard  
**Framework Alignment:** OWASP ASVS v4.0 (Level 2), NIST CSF 2.0, CIS PostgreSQL / AWS Foundations  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Overview & Control Architecture

The Security Control Matrix establishes verified technical mechanisms across seven operational domains to eliminate vulnerabilities identified in the STRIDE threat model. Every control is assigned a traceable Control ID, an industry benchmark reference, an enforcement mechanism, and an automated verification test.

---

## 2. Master Security Control Register

### Domain 1: Identity & Access Management (IAM)
| Control ID | Benchmark | Control Name | Technical Implementation Mechanism | Verification Procedure | Responsible Owner |
|:---|:---|:---|:---|:---|:---|
| **CTL-IAM-01** | ASVS 2.1 | Multi-Factor Authentication | Mandatory TOTP (RFC 6238) for all clinical and administrative roles. Un-verified sessions restricted to `/auth/mfa/challenge`. | `pytest tests/test_security/test_mfa.py` | Auth Lead |
| **CTL-IAM-02** | ASVS 2.4 | Password Hygiene & Hashing | bcrypt work factor 12 with per-user cryptographic salt. Passwords checked against HaveIBeenPwned breach dictionary. | Unit test hash cost and breach list rejection | Auth Lead |
| **CTL-IAM-03** | ASVS 3.2 | Session Lifecycle & Revocation | Access tokens expire in 15 minutes; Refresh tokens valid for 7 days with Redis jti revocation blacklisting on logout or role change. | `pytest tests/test_security/test_token_expiry.py` | Backend Lead |
| **CTL-IAM-04** | ASVS 4.1 | Granular Role-Based Access | 6 discrete roles (`ROLE_SUPER_ADMIN`, `ROLE_CLINIC_ADMIN`, `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR`, `ROLE_DATA_OFFICER`, `ROLE_PATIENT_USER`) enforced via FastAPI route dependencies. | Contract Suite `CT-AUT-01` to `CT-AUT-04` | Backend Sec |

### Domain 2: Tenant Isolation & Database Protection
| Control ID | Benchmark | Control Name | Technical Implementation Mechanism | Verification Procedure | Responsible Owner |
|:---|:---|:---|:---|:---|:---|
| **CTL-TEN-01** | ASVS 4.3 | Row-Level Security (RLS) | `ENABLE ROW LEVEL SECURITY` and `FORCE ROW LEVEL SECURITY` on all multi-tenant tables. Sessions bind `SET LOCAL app.current_tenant_id = :tenant_id`. | `pytest tests/test_security/test_rls.py` (Multi-tenant IDOR attacks) | DBA Lead |
| **CTL-TEN-02** | ASVS 5.3 | Least Privilege DB Connection | Application connects as `mind_app_user` with restricted DML privileges (`SELECT, INSERT, UPDATE`). Direct DDL, `DROP TABLE`, and `ALTER TABLE` denied. | Database privilege assertion script in CI | DBA Lead |
| **CTL-TEN-03** | ASVS 5.1 | SQL Parameterization | 100% of SQL queries executed via SQLAlchemy ORM or parameterized text statements with bound variables. Zero string interpolation. | Bandit SAST scan + AST parser check | Backend Lead |

### Domain 3: Cryptography & Sovereign Data Vault
| Control ID | Benchmark | Control Name | Technical Implementation Mechanism | Verification Procedure | Responsible Owner |
|:---|:---|:---|:---|:---|:---|
| **CTL-CRY-01** | ASVS 9.1 | In-Transit Encryption | TLS 1.3 mandatory with strong cipher suites (`TLS_AES_256_GCM_SHA384`, `TLS_CHACHA20_POLY1305_SHA256`). HSTS enabled with `max-age=31536000; includeSubDomains`. | SSL Labs A+ check via testSSL.sh | DevOps |
| **CTL-CRY-02** | ASVS 9.2 | Storage Encryption at Rest | AWS RDS PostgreSQL encrypted with Customer Managed Key (CMK) via AWS KMS. Column-level AES-256-GCM encryption for direct patient identifiers. | AWS KMS encryption verification probe | Sec Arch |
| **CTL-CRY-03** | CIS 2.1 | Sovereign Data Residence | All primary databases, backups, and compute resources strictly provisioned in AWS Mumbai (`ap-south-1`) or Azure Central India. Zero cross-border replication. | Terraform compliance check (`checkov`) | Sec Arch |

### Domain 4: Ingestion & Input Sanitization
| Control ID | Benchmark | Control Name | Technical Implementation Mechanism | Verification Procedure | Responsible Owner |
|:---|:---|:---|:---|:---|:---|
| **CTL-ING-01** | ASVS 12.1 | Payload Size & Rate Limiting | Gateway enforces max 25MB multipart upload size. Redis token bucket rate-limits batch uploads to 20/min/tenant. | Nginx config audit & upload flood test | SRE Lead |
| **CTL-ING-02** | ASVS 5.1 | Strict Schema Validation | Ingested CSV/XLSX parsed row-by-row with Pydantic v2 schemas. Missing required fields or invalid data types rejected before persistence. | `pytest tests/test_contracts/test_ingest.py` | Data Eng |
| **CTL-ING-03** | Clinical | Biological Boundary Guard | Laboratory observations outside plausible physiological bounds quarantined immediately; database check constraints reject out-of-range values. | Database boundary constraint tests | Clinical Modeler |

### Domain 5: Clinical Safety & Model Serving
| Control ID | Benchmark | Control Name | Technical Implementation Mechanism | Verification Procedure | Responsible Owner |
|:---|:---|:---|:---|:---|:---|
| **CTL-SAF-01** | FDA 520(o) | Non-Device Statutory Watermark | API and frontend envelopes contractually assert `is_diagnostic: false` and render permanent non-diagnostic warning banner on all CDS views. | Visual regression test + API Contract `CT-SAF-01` | Frontend Lead |
| **CTL-SAF-02** | Medical | Hard Deterministic Rule Override | Rule engine overrides machine learning predictions if acute clinical danger detected (e.g. blood glucose $< 70\text{ mg/dL}$ triggers immediate severe hypoglycemia alert). | `pytest tests/test_baselines/` | ML Lead |
| **CTL-SAF-03** | D-003/016 | Shadow-Mode Model Serving | Machine learning predictions remain in shadow evaluation mode until prospective clinical validation protocol is approved by Institutional Review Board (IRB). | Gate check assertion in CI pipeline | ML Lead |

### Domain 6: Logging, Forensics & Auditability
| Control ID | Benchmark | Control Name | Technical Implementation Mechanism | Verification Procedure | Responsible Owner |
|:---|:---|:---|:---|:---|:---|
| **CTL-AUD-01** | ASVS 8.1 | Immutable Clinical Event Ledger | PostgreSQL triggers deny `UPDATE` and `DELETE` on `clinical_observations` and `medication_events`. Audit log entries written to WORM CloudWatch stream. | `pytest tests/test_data_engineering/test_immutable.py` | DBA Lead |
| **CTL-AUD-02** | ASVS 8.3 | Zero Cleartext PHI in Logs | Application log formatters strip `Authorization` headers, patient names, phone numbers, and clinical note strings. | Log scrubber regex test suite | Backend Sec |
| **CTL-AUD-03** | CERT-In | Security Event Retention | Security, authentication, and administrative audit logs retained in immutable storage for 7 years in compliance with CERT-In directives. | S3 Lifecycle & Vault Lock audit | Compliance |

### Domain 7: Disaster Recovery & Continuity
| Control ID | Benchmark | Control Name | Technical Implementation Mechanism | Verification Procedure | Responsible Owner |
|:---|:---|:---|:---|:---|:---|
| **CTL-BCP-01** | CIS 3.1 | Automated Encrypted Backups | Daily automated RDS snapshots + continuous 5-minute transaction log archiving to an air-gapped backup vault. Target RPO: $\le 15$ min, RTO: $\le 2$ hours. | Disaster recovery restore drill | SRE Lead |
| **CTL-BCP-02** | NIST CP-9 | Immutable Backup Vault Lock | AWS Backup Vault Lock prevents accidental or malicious deletion of backup snapshots even by superuser credentials. | IAM Policy & Vault Lock policy check | Sec Arch |
