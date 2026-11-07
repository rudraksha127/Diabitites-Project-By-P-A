# ADR-007: Object Storage & Encrypted Document Vault

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal Security Architect & Compliance Lead
- **Related prompt/requirement:** V2-P03, V2-P06, REQ-F-015, REQ-NF-001, REQ-NF-002
- **Reviewers:** CTO, Data Protection Officer

---

## 1. Context
Clinicians need one-click access to original diagnostic PDF reports and raw CSV files to inspect provenance. These files contain sensitive health information (PHI) and must be stored securely with cryptographic integrity guarantees.

---

## 2. Decision Drivers
- **Data Sovereignty:** Physical storage strictly within India (AWS Mumbai `ap-south-1` or Azure Central India).
- **Encryption & Key Management:** AES-256 server-side encryption with customer-managed keys (SSE-KMS).
- **Integrity & Provenance:** SHA-256 content hashing to prove document immutability.
- **Access Control:** Ephemeral pre-signed URLs (TTL: 15 minutes) rather than public buckets.

---

## 3. Options Considered
1. **Option A: Relational Database BLOB Storage:** Storing raw PDFs directly in PostgreSQL `bytea` columns.
   - *Rejected:* Bloats database size, degrades backup/restore performance, increases database RAM consumption.
2. **Option B: Local Disk File System:** Storing files on container host volume.
   - *Rejected:* Violates container immutability; files lost if container terminates or scales horizontally.
3. **Option C: S3-Compatible Encrypted Object Storage (AWS S3 / MinIO):**
   - *Accepted:* Dedicated object storage with SSE-KMS encryption, S3 Object Lock (WORM compliance), versioning, and pre-signed URL generation.

---

## 4. Decision
We select **Option C: AWS S3 (ap-south-1) with SSE-KMS**. All uploaded lab PDFs and CSVs are stored in private tenant-isolated prefixes (`/tenants/{tenant_id}/documents/{sha256}.pdf`). Provenance popover modals generate ephemeral pre-signed download URLs valid for exactly 15 minutes.

---

## 5. Consequences
- **Positive:** Infinite scalability; low cost ($\approx \$8/\text{mo}$ MVP); cryptographic tamper-evidence; compliant with DPDP Act.
- **Negative:** Requires KMS key management and AWS IAM role configuration.
- **Reversibility:** High. The storage client uses the standard S3 API, making it 100% compatible with MinIO, Cloudflare R2, or Azure Blob Storage.

---

## 6. Validation
File checksum calculation and integrity validation verified in `tests/test_datasets/test_integrity.py`.
