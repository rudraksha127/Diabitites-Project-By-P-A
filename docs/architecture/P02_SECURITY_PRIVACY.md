# MIND-DM: Security, Privacy & Research Data Governance
## Document ID: `P02_SECURITY_PRIVACY.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 02 of 54 — System Architecture & Repository Design  
**Document Version:** 1.0.0  
**Status:** Approved Architectural Specification  
**Foundation References:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_DATASET_STRATEGY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DATASET_STRATEGY.md) | [P01_DECISION_LOG.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DECISION_LOG.md)  
**Companion Documents:** [P02_SYSTEM_ARCHITECTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SYSTEM_ARCHITECTURE.md) | [P02_REPOSITORY_STRUCTURE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_REPOSITORY_STRUCTURE.md) | [P02_TECH_STACK_DECISIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_TECH_STACK_DECISIONS.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md) | [P02_ARCHITECTURE_DECISION_RECORDS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_ARCHITECTURE_DECISION_RECORDS.md) | [P02_DEPENDENCY_MAP.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DEPENDENCY_MAP.md)

---

## 1. Compliance Framework & Clinical Data Protection

The MIND-DM research platform handles sensitive health telemetry and longitudinal clinical records. The platform's security and governance architecture is designed to comply with international standards:

1. **HIPAA Safe Harbor De-Identification (45 CFR § 164.514(b)(2)):** Removal of all 18 direct identifiers (names, geographic subdivisions smaller than state, all elements of dates directly related to an individual except year, telephone/fax numbers, email addresses, SSN, MRN, account numbers, device identifiers, biometric identifiers, full-face photos).
2. **GDPR Article 9 (Special Category Health Data):** Technical and organizational safeguards ensuring processing is lawful, proportionate, pseudonymous, and restricted to certified research objectives.
3. **Data Use Agreement (DUA) Integrity:** Strict adherence to data governance contracts governing clinical cohorts (e.g., PhysioNet Credentialed Access for MIMIC-IV, SIDIAP ethics board requirements).

---

## 2. Core Security Controls & Architecture

```
+----------------------------------------------------------------------------------------------------+
|                                    SECURITY ARCHITECTURE SKELETON                                  |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|   1. SOURCE INGESTION LAYER                                                                        |
|      * Direct Hospital MRN / Raw Source ID --> [HMAC-SHA256 + 256-bit Salt] --> PID-<hash>         |
|      * Master Salt stored in .env (GITIGNORED); never hardcoded or transmitted.                    |
|                                                                                                    |
|   2. VERSION CONTROL AIR-GAP                                                                       |
|      * Git repository enforces ZERO DATA IN GIT policy via comprehensive .gitignore.              |
|      * Pre-commit hooks scan for CSV, Parquet, PT checkpoints, and high-entropy API secrets.        |
|                                                                                                    |
|   3. LOCAL-FIRST MLOPS ISOLATION                                                                   |
|      * MLflow tracking runs in local file mode (artifacts/mlruns).                                 |
|      * Zero external cloud telemetry or unauthenticated outbound network calls during training.     |
|                                                                                                    |
|   4. ROLE-BASED ACCESS & DATA STORAGE TIERS                                                        |
|      * data/raw/       : Read-only, access-restricted filesystem permissions.                      |
|      * data/processed/ : Deterministic derived partitions, zero patient-identifiable text.         |
|      * data/manifests/ : Cryptographic SHA-256 integrity hashes & metadata only (Safe in Git).     |
|                                                                                                    |
+----------------------------------------------------------------------------------------------------+
```

---

## 3. Patient De-Identification & Pseudonymization Protocol

### 3.1 Cryptographic Salted Hashing
To prevent dictionary attacks and re-identification via rainbow tables, all patient identifiers are pseudonymized at ingestion using Keyed-Hash Message Authentication Code (HMAC) with SHA-256:

$$\text{PID} = \text{"PID-" } \Vert \text{HMAC-SHA256}(K_{\text{salt}}, \text{RawPatientID})[:16]$$

- **Salt Lifecycle:** The master cryptographic salt ($K_{\text{salt}}$) is a 64-character hexadecimal string generated from system entropy and maintained exclusively in the local `.env` file.
- **Irreversibility:** Without knowledge of $K_{\text{salt}}$, reversing the pseudonym is computationally infeasible ($2^{256}$ search space).
- **Date Shifting Policy:** If micro-level longitudinal dates must be masked to prevent linkage with external public records, an immutable, patient-specific random integer offset $\delta_i \in [-180, +180]\text{ days}$ is generated from the salted seed and added uniformly across all timestamps for patient $i$, preserving exact inter-event time differences $\Delta t$ while obscuring calendar dates.

---

## 4. Strict Prohibition & Prohibited Operations Ledger

To eliminate research misconduct and compliance breaches, the following operations are **strictly prohibited** without formal written Institutional Review Board (IRB) or clinical advisory sign-off:

```
[PROHIBITED OPERATIONS]
1. Committing Any Clinical Data to Git:
   Committing any raw or processed dataset files (.csv, .tsv, .parquet, .sqlite) to git.
   --> ENFORCEMENT: Enforced by .gitignore and automated pre-commit scanners.

2. Re-identification Linkage Attacks:
   Attempting to link pseudonymous research cohorts back to public voter registries,
   obituaries, or hospital records to identify individual patients.
   --> ENFORCEMENT: Severe ethical violation; grounds for immediate project revocation.

3. External Cloud Metric Leakage:
   Routing patient-level model inputs or training data through unapproved external LLM APIs
   or public cloud prediction services.
   --> ENFORCEMENT: Local-first architecture; all inference runs strictly on-premises.

4. Unlicensed Dataset Distribution:
   Sharing controlled datasets (e.g., MIMIC-IV, SIDIAP, DiaTrend) with unauthorized
   third parties without verified individual Data Use Agreements.
   --> ENFORCEMENT: Governed by individual PhysioNet and institutional certifications.

5. Cross-Dataset Synthetic Patient Stitching:
   Fabricating synthetic composite patients by merging records from unrelated cohorts.
   --> ENFORCEMENT: Violation of Scientific Decision SDR-001.
```

---

## 5. Audit Logging & Data Lineage

Every data ingestion and model training invocation automatically writes an immutable provenance record to `data/manifests/audit_log.jsonl`:
- Invocation timestamp (UTC).
- Executing user / system identity.
- Source dataset SHA-256 checksum and input path.
- Python environment hash and installed package lock.
- Transformation configuration hash.
- Target output directory and generated file checksums.
