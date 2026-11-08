# V2-P45: Sovereign Cloud Disaster Recovery & Incident Response Runbook

**Runbook ID:** RB-OPS-DR-001  
**Execution Phase:** Phase 6 — Application Foundation, QA & Pilot Launch (Stage 46 of 49)  
**Target Architecture:** Cloudflare Edge + Zoho Sovereign Cloud / Catalyst Data Centers (Primary: Chennai, Hot-Standby: Mumbai)  
**Zero-AWS Mandate:** 100% decoupled from AWS services. Sovereign Indian residency strictly maintained.  
**SLA Targets:** Recovery Time Objective (RTO) $\le 15\text{ minutes}$; Recovery Point Objective (RPO) $\le 5\text{ minutes}$.  
**Statutory Incident Mandate:** CERT-In 6-Hour Security Incident Reporting Compliance (Directions under Section 70B of IT Act 2000).  

---

## 1. Architecture & Disaster Recovery Topology

MIND-DM operates exclusively within sovereign Indian data infrastructure to comply with DISHA, DPDP Act 2023, and RBI/MeitY cloud localization directives:

```
                          ┌──────────────────────────┐
                          │   CLOUDFLARE EDGE CDN    │
                          │ • DDoS Mitigation (L3/L7)│
                          │ • Tiered Rate Limiting   │
                          │ • Anycast DNS Failover   │
                          └─────────────┬────────────┘
                                        │
                 ┌──────────────────────┴──────────────────────┐
                 ▼ (Primary Active)                            ▼ (Hot Standby)
┌──────────────────────────────────────┐      ┌──────────────────────────────────────┐
│  ZOHO SOVEREIGN CLOUD (CHENNAI)      │      │  ZOHO SOVEREIGN CLOUD (MUMBAI)       │
│ • Modular Monolith FastAPI Nodes     │◄────►│ • Mirror Monolith FastAPI Nodes      │
│ • Sovereign PostgreSQL (Primary)     │ async│ • Sovereign PostgreSQL (Read-Replica)│
│ • Patient Registry & Audit Ledger    │ repl │ • Encrypted Snapshot Vault           │
│ • AES-256-GCM Backup Archive Vault   │      │ • Immediate Promotion Target         │
└──────────────────────────────────────┘      └──────────────────────────────────────┘
```

---

## 2. Automated Sovereign Backup Procedure

### Overview
Automated backups capture a consistent snapshot of:
1. Patient Registry & Longitudinal Encounters (`_patients`)
2. Medication Event Ledger & Adherence Records (`_patient_ledgers`)
3. Chained Cryptographic Audit Ledger (`_entries`)

### Step-by-Step Execution
1. **API Trigger:** Execute authenticated `POST /api/v1/security/dr/backup` using Platform Operator or SRE credentials:
   ```bash
   curl -X POST https://api.minddm.in/api/v1/security/dr/backup \
     -H "Authorization: Bearer $PLATFORM_OPS_TOKEN" \
     -H "Content-Type: application/json"
   ```
2. **Envelope Encryption:** The payload is serialized into canonical JSON, signed with SHA-256 digest, and encrypted using AES-256-GCM envelope keys managed by Zoho Sovereign Key Management Service.
3. **Cross-Region Replication:** The encrypted backup archive (`bak-xxxxxxxxxxxx`) is synchronously streamed from the Chennai Primary vault to the Mumbai Disaster Recovery vault over private encrypted interconnects.
4. **Audit Trail Recording:** An immutable audit event `SOVEREIGN_BACKUP_CREATED` is appended to the audit ledger.

---

## 3. Automated Disaster Recovery Restore Drill Runbook

Automated restore drills verify snapshot restorability, data integrity, and SLA conformance without impacting live production traffic.

### Execution Procedure
1. **Trigger Restore Drill:**
   ```bash
   curl -X POST https://api.minddm.in/api/v1/security/dr/restore-drill/{backup_id} \
     -H "Authorization: Bearer $PLATFORM_OPS_TOKEN"
   ```
2. **Integrity Verification:**
   - The restore engine downloads the encrypted snapshot payload.
   - Computes SHA-256 checksum and compares against `BackupManifest.sha256_checksum`. If mismatch is detected, drill immediately aborts with `CHECKSUM_MISMATCH_ALERT`.
3. **Decryption & State Deserialization:**
   - Deserializes patient records, medication events, and audit chain.
   - Asserts record count identity ($\text{records}_{\text{restored}} == \text{records}_{\text{manifest}}$).
4. **SLA Evaluation:**
   - Measures elapsed duration: $\text{RTO} \le 900\text{ seconds}$ (15 minutes).
   - Confirms data freshness: $\text{RPO} \le 300\text{ seconds}$ (5 minutes).
5. **Report Generation:** Generates `DrRestoreDrillReport` with status `RESTORE_VERIFIED_SUCCESS` and records `DR_RESTORE_DRILL_COMPLETED` in the audit ledger.

---

## 4. Emergency Failover Procedure (Chennai $\to$ Mumbai)

In the event of a catastrophic regional datacenter outage affecting Chennai:

### Failover Checklist
- [ ] **Phase 1: Outage Confirmation (T + 2 min)**
  - Verify Cloudflare synthetic edge probe alerts on Chennai origin endpoints.
  - Confirm loss of database heartbeat from Chennai PostgreSQL cluster.
- [ ] **Phase 2: Database Promotion (T + 4 min)**
  - Issue promote command on Mumbai hot-standby PostgreSQL replica:
    ```bash
    zoho-catalyst db:promote --cluster minddm-db-mumbai-replica
    ```
- [ ] **Phase 3: Traffic Switch via Cloudflare Edge (T + 6 min)**
  - Update Cloudflare Load Balancing pool priority from Chennai origin (Weight: 0) to Mumbai origin (Weight: 100):
    ```bash
    curl -X PATCH "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/load_balancers/pools/$POOL_ID" \
      -H "Authorization: Bearer $CF_API_TOKEN" \
      -d '{"origins": [{"name": "mumbai-hotstandby", "address": "origin-mum.minddm.in", "weight": 1.0, "enabled": true}]}'
  ```
- [ ] **Phase 4: Health Verification (T + 8 min)**
  - Query health probe: `GET https://api.minddm.in/health`
  - Assert HTTP 200 with response header `X-Hosting-Region: in-west-1` (Mumbai).
- [ ] **Phase 5: Notification & Logging (T + 10 min)**
  - Notify On-Call Diabetology Clinical Liaison and Infrastructure Lead.
  - Log failover event in immutable audit log.

**Total Expected Recovery Time:** $\approx 8\text{ to }10\text{ minutes}$ (Well within 15-minute SLA).

---

## 5. CERT-In 6-Hour Security Incident Response Protocol

Under Indian IT Act 2000 Section 70B, cybersecurity incidents must be reported to the Indian Computer Emergency Response Team (CERT-In) within **6 hours** of confirmation:

```
[ Incident Detection (IDS / Guard / Fuzzing) ]
                      │
                      ▼ (T + 15 min)
┌──────────────────────────────────────────────┐
│ STEP 1: TRIAGE & THREAT CONTAINMENT          │
│ • Revoke suspect JWT tokens via JTI registry │
│ • Block malicious IP ranges at Cloudflare    │
│ • Lock targeted accounts                     │
└──────────────────────────────────────────────┘
                      │
                      ▼ (T + 60 min)
┌──────────────────────────────────────────────┐
│ STEP 2: PHI LEAK & SEVERITY ASSESSMENT       │
│ • Inspect sanitized access logs              │
│ • Verify zero Aadhaar / Phone cleartext leak │
│ • Assess classification (Critical / High)    │
└──────────────────────────────────────────────┘
                      │
                      ▼ (T + 180 min)
┌──────────────────────────────────────────────┐
│ STEP 3: STATUTORY CERT-In NOTIFICATION       │
│ • Draft Incident Report Annexure 1           │
│ • Email: incident@cert-in.org.in             │
│ • Fax / Portal Submission                    │
│ • MANDATORY WINDOW: Within 6 Hours of notice │
└──────────────────────────────────────────────┘
                      │
                      ▼ (T + 360 min)
┌──────────────────────────────────────────────┐
│ STEP 4: POST-INCIDENT REMEDIATION & ROOT CAUSE│
│ • Execute sovereign restore if data tainted   │
│ • Deploy patched container image             │
│ • Author formal post-mortem report           │
└──────────────────────────────────────────────┘
```

---

## 6. Runbook Maintenance & Drill Schedule

- **Automated Restore Drills:** Executed automatically weekly via cron runner.
- **Full Regional Failover Drills:** Executed bi-annually during off-peak clinical maintenance windows (Sunday 02:00 - 04:00 IST).
- **Runbook Review:** Reviewed and signed off quarterly by Chief Information Security Officer (CISO).
