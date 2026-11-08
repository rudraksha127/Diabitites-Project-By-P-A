# MIND-DM Sovereign Operations & Systems Engineering Handbook

**Document Identifier:** `OPS-HB-01`  
**Version:** 2.0 (Authoritative Sovereign Operations Protocol)  
**System Target:** Outpatient Type 2 Diabetes Mellitus Clinical Intelligence Platform  
**Hosting Architecture:** Cloudflare Pages & Global Edge Network + Zoho Sovereign Cloud (Chennai & Mumbai Data Centers)  
**Compliance Mandate:** Digital Personal Data Protection (DPDP) Act 2023 | NMC 3-Year Record Retention | CERT-In Cyber Security Directions  
**Statutory Classification:** Non-Device Clinical Decision Support (US FDA 520(o) | CDSCO Medical Device Rules 2017)

---

## 1. Hosting Architecture & Sovereign Infrastructure Topology

MIND-DM operates under a strictly decoupled, 100% sovereign hosting topology with zero AWS dependencies:

```
                            CLINIC CLIENT WORKSTATION / MOBILE PWA
                          [Clinician Dashboard / Patient Portal PWA]
                                              │
                                              │ HTTPS (TLS 1.3 / Edge Terminated)
                                              ▼
+-----------------------------------------------------------------------------------------+
|                  CLOUDFLARE EDGE NETWORK (INDIAN METRO POINTS OF PRESENCE)              |
|                                                                                         |
|   • Cloudflare WAF & Anti-DDoS Layer (Managed Ruleset, Rate Limiting Tier: 10/60/300)   |
|   • Cloudflare Pages (Frontend Single Page Application / PWA Static Bundle)             |
|   • Sub-20ms Edge Routing across Mumbai, Delhi, Bengaluru, Chennai, Hyderabad           |
|   • Edge Security Headers: HSTS (31536000s), strict CSP, X-Frame-Options: DENY        |
+---------------------------------------------+-------------------------------------------+
                                              │
                                              │ HTTPS Ingress (Signed Edge JWTs)
                                              ▼
+-----------------------------------------------------------------------------------------+
|              ZOHO SOVEREIGN CLOUD INFRASTRUCTURE (CHENNAI & MUMBAI DATA CENTERS)        |
|                                                                                         |
|   +---------------------------------------------------------------------------------+   |
|   |             PRIMARY REGION: CHENNAI (IN-SOUTH) — ZOHO CATALYST APPSAIL          |   |
|   |   • FastAPI Modular Monolith (Python 3.12, Gunicorn/Uvicorn, Non-Root UID 10001)|   |
|   |   • Auto-scaling: 2 to 10 container instances based on CPU / Request Concurrency|   |
|   |   • In-Process Machine Learning Champion (CatBoost Parsimonious v2.0)            |   |
|   |   • Prometheus Metrics (/api/v1/system/metrics) & Health (/health/ready)        |   |
|   +-----------------------------------------+---------------------------------------+   |
|                                             │                                           |
|                     +-----------------------+-----------------------+                   |
|                     │                                               │                   |
|                     ▼                                               ▼                   |
|   +-----------------------------------+   +-----------------------------------------+   |
|   |   ZOHO POSTGRESQL 16 (PRIMARY)    |   |     ZOHO SOVEREIGN OBJECT STORAGE       |   |
|   |   • Forced Multi-Tenant RLS       |   |   • AES-256-GCM Encrypted Snapshots     |   |
|   |   • 4-Tier Decoupled Timestamps   |   |   • Certified Laboratory Source PDFs    |   |
|   |   • Point-in-Time Recovery (35d)  |   |   • Quarantine CSV Reconciliation Files |   |
|   +-----------------+-----------------+   +--------------------+--------------------+   |
|                     │                                          │                        |
|                     │ Synchronous Streaming                    │ Asynchronous S3-compat |
|                     │ Replication                              │ Multi-Region Sync      |
|                     ▼                                          ▼                        |
|   +-----------------------------------+   +-----------------------------------------+   |
|   | HOT-STANDBY: MUMBAI (IN-WEST)     |   |   DISASTER RECOVERY VAULT: MUMBAI       |   |
|   | • RPO < 5 minutes                 |   |   • Bit-for-bit SHA-256 verified mirror |   |
|   | • RTO < 15 minutes (Automated)    |   |   • Immutable 7-Year CERT-In Retention  |   |
|   +-----------------------------------+   +-----------------------------------------+   |
+-----------------------------------------------------------------------------------------+
```

---

## 2. Environments & Separation of Concerns

| Environment | Purpose | URL / Endpoint | Infrastructure | Access Tier |
| :--- | :--- | :--- | :--- | :--- |
| **Development** | Local engineering & unit test harness | `http://localhost:8000` / `:4173` | Local venv / Vite dev / SQLite / Mock DB | All Engineers |
| **Staging** | Automated QA, E2E browser tests & smoke testing | `https://staging.minddm.in` / `https://staging-api.minddm.in` | Cloudflare Pages Preview + Zoho Catalyst Staging | Dev & QA Leads |
| **Production** | Live clinical outpatient operations | `https://app.minddm.in` / `https://api.minddm.in` | Cloudflare Pages Production + Zoho Catalyst Sovereign Tier (Chennai Primary, Mumbai Hot-Standby) | RMP Clinicians & Clinic Staff |

### Environment Isolation Invariants:
1. **Zero Real PHI in Non-Production:** Staging and development environments use 100% synthetic patient records generated by `SYNTH_INDIA_T2D` algorithms.
2. **Dedicated Encryption Keys:** Staging and Production utilize separate, isolated keys in Zoho KMS. Under no circumstances may a production key be configured in staging.
3. **Database Network Isolation:** Production PostgreSQL databases are hosted in isolated Zoho Private Virtual Networks accessible only by the production Catalyst container subnet.

---

## 3. Database Migration Procedures (Alembic Zero-Downtime)

Schema changes must follow the **Four-Phase Expand/Contract Lifecycle** (`V2-P10-MIG-01`):

### Command Reference:
```powershell
# 1. Inspect migration status and head revision
python scripts/ops/run_migrations.py --check-pending

# 2. Dry-run SQL generation (validates transactional DDL without applying)
python scripts/ops/run_migrations.py --dry-run

# 3. Apply schema upgrades to head
python scripts/ops/run_migrations.py --target head

# 4. Immediate rollback to previous revision
python scripts/ops/run_migrations.py --rollback
```

### Mandatory Migration Rules:
- **Never rename or drop a column in the same release as application updates.**
- **Always add new columns as nullable or with PostgreSQL 11+ fast constant defaults.**
- **Every migration revision script MUST provide both `upgrade()` and tested `downgrade()`.**

---

## 4. Backup, Disaster Recovery & Automated Drills

### RPO and RTO Service Level Targets:
- **Recovery Point Objective (RPO):** $< 5\text{ minutes}$ (continuous PostgreSQL WAL archiving + 5-minute snapshot snapshots).
- **Recovery Time Objective (RTO):** $< 15\text{ minutes}$ (automated failover to Mumbai hot-standby).

### Operations CLI Commands:
```powershell
# Create an encrypted snapshot manifest and archive
python scripts/ops/backup_snapshot.py --tenant-id tenant-apollo-mumbai --tag "scheduled-nightly"

# Restore and verify an encrypted backup snapshot
python scripts/ops/restore_snapshot.py --backup-id bak-xxxxxxxxxxxx

# Execute end-to-end automated canary rollback drill
python scripts/ops/rollback_drill.py --tag "canary-verification"
```

---

## 5. Observability, Metrics & Telemetry

### Prometheus Scraping Endpoint:
`GET /api/v1/system/metrics`
- Exposes standard OpenMetrics / Prometheus formatted text telemetry.
- **Zero-PHI Guarantee:** Strict regex sanitization ensures no patient names, phone hashes, Aadhaar numbers, or free-text clinical notes appear in Prometheus labels.

### Monitored Core Metrics:
1. `http_requests_total`: Request counters segmented by route, HTTP method, and status code.
2. `http_request_duration_seconds`: Quantile latency distributions ($p_{50}, p_{90}, p_{99}$).
3. `minddm_active_review_queue_count`: Active outpatient triage backlog per clinic tenant.
4. `minddm_quarantine_records_total`: Unverified medication import quarantine queue depth.
5. `minddm_conformal_coverage_empirical`: Empirical test coverage ratio of research champion model ($\ge 90\%$).
6. `minddm_conformal_abstention_rate`: Rate of algorithmic score abstention under `BR-CDS-003`.
7. `minddm_rate_limit_rejections_total`: Number of HTTP 429 rate limit events.
8. `minddm_two_phase_dissociations_total`: Total DPDP Act 2023 Sec 12 patient erasures executed.

---

## 6. Secret Management & Access Controls

1. **Storage of Production Secrets:** Secrets (`DATABASE_URL`, `JWT_SECRET_KEY`, `AES_BACKUP_KEY`, `ZOHO_CATALYST_AUTH_TOKEN`) are securely injected into containers at boot time via Zoho Catalyst Secret Store and GitHub Secrets.
2. **Container Security:** Containers execute under non-root system user `minddm` (UID: 10001, GID: 10001) with read-only root filesystems except for ephemeral `/tmp`.
3. **Emergency Break-Glass Procedure:** Privileged access (`ROLE_PLATFORM_OPERATOR`) requires dual-custody approval, generates a 60-minute expiring session ticket, and logs every invocation to the immutable chained audit ledger.
