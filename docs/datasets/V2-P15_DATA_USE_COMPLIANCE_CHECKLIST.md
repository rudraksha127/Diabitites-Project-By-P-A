# MIND-DM — Data Use Compliance & Operational Hygiene Checklist

**Document Identifier:** `V2-P15-CHK-01`  
**Classification:** Operational Engineering & Data Governance Checklist  
**Target Audience:** Data Engineers, ML Researchers, Backend Developers  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Objectives & Mandatory Standards

This operational checklist defines the mandatory compliance requirements for handling, transforming, storing, and exporting biomedical datasets within MIND-DM. Every engineer and machine learning researcher must adhere to these checks prior to running ingestion pipelines or training models.

---

## 2. Pre-Ingestion Compliance Checklist (10-Point Gate)

Before any raw dataset is staged or parsed by the data platform:

```
[ ] 1. LICENSE & TERMS VERIFICATION
       • License verified as CC BY 4.0, Apache 2.0, or approved open access.
       • Absence of active DUA/credentialing gates requiring human investigator signature.

[ ] 2. PROHIBITION ON REAL PATIENT PHI IN REPOSITORY
       • Verified that no raw CSV/Parquet file containing identifiable data is committed to Git.
       • .gitignore rules verified active for data/raw/, data/staging/, and *.csv.

[ ] 3. CRYPTOGRAPHIC CHECKSUM REGISTERED
       • SHA-256 fingerprint generated from the original downloaded archive.
       • Checksum recorded in data manifest and verified against publication source.

[ ] 4. SOVEREIGN STORAGE ENFORCEMENT
       • Dataset staged within AWS Mumbai (ap-south-1) sovereign boundary or local encrypted workstation.
       • Zero cross-border mirroring to non-compliant cloud zones.

[ ] 5. DIRECT IDENTIFIER STRIPPING
       • Direct PII (Name, Phone, Email, National ID, Clinic MRN) stripped or tokenized.
       • Replaced with random 128-bit surrogate UUIDs.

[ ] 6. TEMPORAL JITTERING APPLIED FOR RESEARCH USE
       • Patient timestamps shifted by a consistent random offset between -14 and +14 days.
       • Relative interval spacing between longitudinal visits mathematically preserved.

[ ] 7. QUASI-IDENTIFIER AGGREGATION
       • Patient ages > 89 years aggregated into category '90+'.
       • Indian postal PIN codes truncated to the first 3 digits.

[ ] 8. PROHIBITION ON RE-IDENTIFICATION
       • No attempt made to cross-reference dataset with electoral rolls, voter IDs, or social media.
       • Re-identification audit script executed on feature matrix prior to model export.

[ ] 9. MEDICATION SEMANTIC ANNOTATION
       • Medication columns annotated with exact semantic tiers (1 to 5).
       • Drug names crosswalked to RxNorm / Indian generic concepts.

[ ] 10. ACADEMIC & INSTITUTIONAL ATTRIBUTION
       • Required citation text and DOI metadata integrated into pipeline documentation.
```

---

## 3. Data Retention & Deletion Rules

| Data Classification Tier | Local Development Workstation | Staging / CI Environment | Production Sovereign AWS |
|:---|:---|:---|:---|
| **Raw Downloaded Archives** | Encrypted volume; deleted after canonical transformation. | Ephemeral runner; wiped on test completion. | S3 Object Lock Compliance WORM (7-year audit). |
| **Intermediate Transformed Tables** | Cache retention $\le 30$ days. | Transient cache $\le 24$ hours. | PostgreSQL encrypted tablespace (Active). |
| **Model Feature Matrices (NPZ/Parquet)** | Allowed with surrogate patient IDs only. | Stored in S3 artifacts bucket. | S3 versioned model registry. |
| **Synthetic Patient Fixtures** | Permitted indefinitely in `tests/fixtures/`. | Cached in CI test runner. | Test environment persistent storage. |

---

## 4. Breach & Non-Compliance Escalation

If an engineer or automated check discovers un-jittered PII, missing license verification, or Git-committed clinical records:
1. **Immediate Step:** Execute repository purge using `git-filter-repo` or BFG Repo-Cleaner; revoke affected commit hashes.
2. **Notification:** File incident ticket to the Data Protection Officer (DPO) within **1 hour**.
3. **Audit Log:** Log incident in `docs/execution/WORK_LOG.md` detailing root cause, containment actions, and preventive safeguards.
