# MIND-DM — Security Incident Response Plan & Breach Containment

**Document Identifier:** `V2-P12-IRP-01`  
**Classification:** Operational Security Runbook  
**Statutory Compliance:** CERT-In Directions (6-Hour Breach Reporting), DPDP Act 2023 Section 8(6) (DPBI Notification)  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Statutory Mandates & Legal Obligations

In the event of a cybersecurity incident or personal data breach, MIND-DM must comply with statutory reporting timelines under Indian law:
1. **CERT-In 6-Hour Reporting Mandate:** Under Indian Computer Emergency Response Team (CERT-In) Cyber Security Directions, cyber security incidents of specified types (including unauthorized access to systems, data breaches, and ransomware) must be reported to `incident@cert-in.org.in` within **6 hours** of notice.
2. **DPDP Act 2023 Section 8(6) Mandate:** In the event of a personal data breach, the Data Fiduciary must notify the Data Protection Board of India (DPBI) and every affected Data Principal in the form and manner prescribed by Central Government rules.

---

## 2. Incident Classification & Severity Matrix

| Severity Tier | Definition & Clinical Impact | Initial Response SLA | CERT-In Escalation | DPBI Notification | Incident Lead |
|:---|:---|:---:|:---:|:---:|:---|
| **Tier 1 (Critical)** | Confirmed unauthorized exfiltration of patient PHI; ransomware encryption of clinical DB; RLS bypass exposing cross-tenant charts. | **Immediate (< 15 min)** | Mandatory within 6 hours | Mandatory (coordinated with clinic DPO) | Chief Technology Officer (CTO) |
| **Tier 2 (High)** | Prolonged clinic outage during outpatient hours ($>15$ min); credential theft of an RMP account without observed data exfiltration. | **< 30 min** | Mandatory if systems compromised | Assessed upon containment | Lead Security Engineer |
| **Tier 3 (Medium)** | Isolated DDoS mitigation triggering rate limits; quarantined malformed file upload containing potential exploit; single failed MFA burst. | **< 2 hours** | Internal logging; report if targeted attack | Not required | SRE Lead |
| **Tier 4 (Low)** | Automated internet scanner traffic blocked at AWS WAF; minor certificate warning in staging. | **< 1 business day** | No external reporting | Not required | Security Analyst |

---

## 3. Incident Response Workflow: 5 Operational Phases

```mermaid
flowchart TD
    D["1. Detection & Triaging\n(CloudWatch Alarm / GuardDuty / Clinic Alert)"]
    C["2. Containment & Isolation\n(Revoke JWTs / Session Blacklist / Network Quarantine)"]
    E["3. Eradication & Forensic Audit\n(Inspect Immutable WORM Logs / Patch Vulnerability)"]
    R["4. Point-in-Time Recovery\n(Restore from Air-Gapped KMS Vault / Verify Checksums)"]
    P["5. Post-Incident & Regulatory Reporting\n(CERT-In 6-Hr Notice / DPBI Filing / Blameless Post-Mortem)"]

    D --> C
    C --> E
    E --> R
    R --> P
```

### Phase 1: Detection & Triage
- **Trigger:** AWS GuardDuty alert, CloudWatch alarm (e.g. spike in 403 Forbidden or mass exports), or direct clinic report.
- **Action:** Incident Commander (IC) is declared; dedicated secure War Room channel established; severity tier assigned within 15 minutes.

### Phase 2: Containment & Isolation
- **Token Invalidation:** Flush active Redis session cache; revoke all refresh tokens for affected tenant or user account.
- **Perimeter Isolation:** AWS WAF IP block rule applied to attacker subnet; database connection pool paused if active data tampering is detected.
- **Evidence Preservation:** Memory dump and disk snapshot of affected container/instance preserved with cryptographic SHA-256 hash before container restart.

### Phase 3: Eradication & Forensics
- **Root Cause Analysis (RCA):** Inspect immutable CloudWatch WORM logs and PostgreSQL audit triggers to determine exact breach entry point.
- **Vulnerability Remediation:** Code hotfix authored, tested via automated test suite, and deployed via expedited CI/CD pipeline.

### Phase 4: Recovery & Clinical Verification
- **Point-in-Time Restore (PITR):** If database tampering occurred, restore PostgreSQL to the exact transaction prior to malicious injection using AWS RDS PITR.
- **Integrity Audit:** Re-compute SHA-256 checksums of stored artifacts and verify database check constraints. RMP confirms clinical chart accuracy before re-opening clinic access.

### Phase 5: Post-Incident & Statutory Reporting
- **CERT-In Notification:** Dispatch Form Incident Report within 6 hours containing incident type, affected systems, IP addresses, indicators of compromise (IoCs), and containment status.
- **DPBI & Patient Notice:** In coordination with the partner clinic's Data Protection Officer, notify affected Data Principals regarding the nature of the breach, measures taken, and grievance redressal helpline.
- **Blameless Post-Mortem:** Publish comprehensive Post-Mortem Report within 5 business days with permanent architectural preventions.

---

## 4. Emergency Contacts & Role Registry

| Incident Role | Responsibility | Contact Channel |
|:---|:---|:---|
| **Incident Commander (CTO)** | Overall incident authority, containment sign-off, external communications | Secure Phone / Signal |
| **Lead Security Engineer** | Technical forensics, log inspection, penetration counter-measures | War Room Voice |
| **SRE / DevOps Lead** | AWS VPC network isolation, RDS snapshot restoration, WAF rules | War Room Voice |
| **Data Protection Officer (DPO)** | Legal evaluation, DPDP Act compliance, DPBI & CERT-In notifications | dpo@mind-dm.internal |
| **Lead Clinician (RMP Advisor)**| Clinical impact assessment, patient safety advisories, chart validation | Clinical Line |
