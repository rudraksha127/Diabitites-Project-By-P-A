# MIND-DM Sovereign Cloud Operations & Incident Runbook

**Document Identifier:** `RUN-OPS-01`  
**Version:** 2.0  
**Effective Date:** 2026-11-08  
**Applicability:** Production Engineering, SRE, and On-Call Clinician Operations  
**Sovereign Topology:** Cloudflare Edge + Zoho Sovereign Cloud (Chennai & Mumbai Data Centers)

---

## Runbook 1: Primary Data Center Interruption & Sovereign Failover (Chennai $\to$ Mumbai)

### Symptoms:
- Prometheus Alert: `HighHttpErrorRate` triggers on Chennai endpoint.
- Health checks return HTTP 502 / 504 on `https://api.minddm.in/health/ready`.
- Synthetic probes report timeout $> 5,000\text{ ms}$.

### Execution Steps:
1. **Verify Outage Scope:**
   ```powershell
   curl -I -v https://api.minddm.in/health/ready
   # Check Zoho Cloud status dashboard for Chennai data center
   ```
2. **Promote Mumbai Hot-Standby Database:**
   - In Zoho Cloud Console / CLI, verify Mumbai streaming replication lag:
     $$\text{Replication Lag} < 100\text{ ms}$$
   - Trigger promotion of Mumbai read replica to read-write master.
3. **Switch Cloudflare Edge DNS / Origin Route:**
   - Update Cloudflare API Gateway origin pool from `origin-chennai.minddm.in` to `origin-mumbai.minddm.in`.
   - Purge Cloudflare Edge cache for `/api/v1/system/*`.
4. **Verify Health on Mumbai Origin:**
   ```powershell
   curl -f https://api.minddm.in/health/ready
   curl -f https://api.minddm.in/api/v1/system/info
   ```
5. **Post-Failover Audit:**
   - Record disaster recovery failover event in the chained audit ledger.
   - Assert RTO was $< 15\text{ minutes}$ and RPO was $< 5\text{ minutes}$.

---

## Runbook 2: Failed Deployment & Automated Canary Rollback

### Trigger:
- Canary synthetic health checks fail during `deploy-production.yml`.
- P95 latency breaches $100\text{ ms}$ or error rate $> 1\%$.

### Execution Steps:
1. **Trigger Automated Rollback CLI:**
   ```powershell
   python scripts/ops/rollback_drill.py --execute-restore --tag "emergency-canary-revert"
   ```
2. **Rollback Database Migration (If Schema Mutated):**
   ```powershell
   python scripts/ops/run_migrations.py --rollback
   ```
3. **Revert Frontend Cloudflare Pages Deployment:**
   - In Cloudflare Pages dashboard or via CLI:
     ```powershell
     # Rollback to previous verified deployment ID
     wrangler pages deployment rollback <previous-deployment-id>
     ```
4. **Revert Zoho Catalyst AppSail Container Image:**
   - Pin traffic back to previous stable container revision in Zoho Catalyst.
5. **Verify Restored Application State:**
   ```powershell
   python scripts/ops/restore_snapshot.py --backup-id <pre-deploy-backup-id>
   ```

---

## Runbook 3: Medication Import Quarantine Queue Spike

### Symptoms:
- Alert: `QuarantineBacklogSpike` fires (quarantine records $> 50$).
- Clinic care coordinators report CSV import items pending resolution.

### Execution Steps:
1. **Inspect Quarantined Rows:**
   ```powershell
   curl -H "Authorization: Bearer <TOKEN>" https://api.minddm.in/api/v1/medications/quarantine
   ```
2. **Analyze Common Rejection Codes:**
   - `ERR_UNKNOWN_DRUG_NAME`: Brand name missing from RxNorm master catalog.
   - `ERR_MISSING_DOSE`: Dose amount or frequency omitted in clinic slip.
   - `ERR_MALFORMED_DATE`: Unparseable date format in source lab sheet.
3. **Execute Re-mapping or Controlled Reconciliation:**
   - Clinician RMP or Clinic Admin uses the **Controlled Import Reconciliation Wizard** in the UI.
   - Enter mandatory $\ge 10$-character clinical justification.
   - Submitting reconciliation moves records to `ACTIVE` medication state with SHA-256 audit entry.

---

## Runbook 4: Security Incident & CERT-In Mandatory 6-Hour Reporting Protocol

### Regulatory Mandate:
Under the Indian Computer Emergency Response Team (CERT-In) Cyber Security Directions (2022), all cybersecurity incidents (unauthorized access, DDoS, ransomware, data leaks) must be reported to CERT-In within **6 hours** of detection.

### Immediate Containment Steps:
1. **Isolate Affected Tenant or Network Route:**
   - Apply Cloudflare WAF block rule for offending IP subnets.
   - Revoke compromised JWT tokens and trigger session invalidation:
     ```powershell
     python -c "from mind_dm.security.service import auth_service; auth_service.invalidate_all_sessions('compromised-user-id')"
     ```
2. **Execute Inviolable PHI Scrubbing Audit:**
   - Confirm zero-PHI assertion across recent logs:
     ```powershell
     python -c "from mind_dm.security.phi_sanitizer import assert_zero_phi_leak; assert_zero_phi_leak(open('logs/app.log').read())"
     ```
3. **Capture Cryptographic Evidence:**
   - Extract chained audit ledger entries with SHA-256 integrity digest for forensics.
4. **Dispatch CERT-In Incident Notification (< 6 Hours):**
   - Submit formal notification to `incident@cert-in.org.in` with:
     - Incident type and observed timestamp (IST).
     - Systems and sovereign data centers involved.
     - Containment actions executed.
     - Confirmation of zero cleartext PHI leakage under DPDP Act 2023.

---

## Runbook 5: DPDP Act 2023 Two-Phase Cryptographic Dissociation Drill

### Purpose:
Verify that a patient erasure request is executed deterministically without violating NMC 3-year medical record retention requirements.

### Execution Steps:
1. **Submit Dissociation Request:**
   ```powershell
   curl -X POST https://api.minddm.in/api/v1/security/retention/dissociate \
     -H "Authorization: Bearer <ADMIN_TOKEN>" \
     -H "Content-Type: application/json" \
     -d '{"patient_id": "pat-test-01", "rationale": "Patient exercised DPDP Sec 12 erasure right", "two_phase_confirm": true}'
   ```
2. **Verify Phase 1 Demographics Shredding:**
   - Demographics shredded: `full_name` $\to$ `[DISSOCIATED_DATA_PRINCIPAL]`, `phone` $\to$ `+91 000*** **000`.
   - Phone hash expunged from search index.
3. **Verify Phase 2 Statutory Clinical Retention Lock:**
   - Longitudinal clinical timeline remains locked for $1095\text{ days}$ (3 years).
   - Hard physical purge is denied by software policy until expiry date.
4. **Inspect Immutable Dissociation Receipt:**
   - Verify SHA-256 digest in receipt matches chained audit ledger entry.
