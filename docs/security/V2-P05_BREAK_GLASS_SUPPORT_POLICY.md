# MIND-DM — Break-Glass Emergency Support & Access Policy

**Document Identifier:** `V2-P05-BG-01`  
**Security Standard:** NIST SP 800-53 Rev. 5 (AC-2(2) Automated Temporary and Emergency Accounts)  
**Classification:** Critical Security & Clinical Governance Protocol  

---

## 1. Objective & Guiding Principles

In standard operations, platform engineers, cloud operators, and technical support teams have **zero access to production databases containing un-redacted patient clinical records or PHI**.

However, in extraordinary technical emergencies (e.g., severe database index corruption halting an active clinic, zero-day security incident, catastrophic data synchronization deadlock), support personnel may require temporary elevated privileges to diagnose and restore service. This document defines the **Break-Glass Emergency Protocol**.

---

## 2. Permissible Triggers for Break-Glass Invocation

Break-glass access may **ONLY** be requested under the following conditions:
1. **Critical Service Outage (Sev-1):** Production clinic database or API is down or unresponsive, directly blocking active clinical consultations in an outpatient clinic.
2. **Imminent Data Corruption:** A critical bug in a migration or background worker is actively corrupting patient timelines or medication ledgers.
3. **Severe Security Breach:** Active intrusion attempt or exfiltration detected, requiring immediate isolation of compromised credentials or database partitions.

> [!CAUTION]
> Routine software debugging, performance optimization, research dataset extraction, or feature verification **NEVER** qualify as legitimate break-glass triggers. Unauthorized invocation results in immediate termination and potential criminal referral under the DPDP Act 2023.

---

## 3. Dual-Custody Authorization Workflow

Emergency elevated access cannot be granted by a single individual. It requires **Two-Person Integrity (Dual Custody)**:

```mermaid
sequenceDiagram
    autonumber
    actor SRE as Support / SRE Engineer
    actor System as Identity Governance Vault
    actor Approver as Authorizing Approver (CISO / CMO)
    actor Audit as Tamper-Evident SIEM

    SRE->>System: Initiates Break-Glass Request (Reason + Incident Ticket ID)
    System->>Approver: Dispatches High-Priority SMS & Push Challenge
    Approver->>Approver: Reviews incident severity & ticket validity
    Approver->>System: Authorizes Request (MFA WebAuthn Sign-off)
    System->>System: Generates Ephemeral 60-Minute Token & Session
    System->>Audit: Broadcasts Emergency Break-Glass Alert to Security Team
    System->>SRE: Delivers Ephemeral Credentials (Restricted to specific tenant)
    Note over SRE,System: 60-Minute Window: 100% of SQL Queries & Terminal Keystrokes Logged
    System->>SRE: Session Automatically Terminated at 60 minutes
    System->>Audit: Vault Sealed; Incident Post-Mortem Required within 24h
```

---

## 4. Technical Safeguards & Session Constraints

1. **Maximum Time-To-Live (TTL):** Ephemeral break-glass credentials automatically expire and revoke after a maximum of **60 minutes**. No automated extension is permitted.
2. **Tenant Scoping:** The break-glass session must be cryptographically scoped to the specific affected `tenant_id`. Access to unrelated clinic tenants is blocked by kernel-level and database network rules.
3. **Session Recording & Keystroke Auditing:**
   - 100% of terminal commands, database queries, and data views are recorded via session auditing tools (e.g., Teleport / AWS Session Manager).
   - Recordings are streamed in real time to an append-only, immutable S3 bucket with WORM retention enabled.
4. **Automated Notification:** The moment break-glass access is approved, an automated high-priority alert is dispatched to the clinic's Data Protection Officer (DPO) and the Clinic Medical Director.

---

## 5. Post-Incident Review & Disclosure

Within **24 hours** of break-glass termination:
1. The engineering team must produce a formal Incident Post-Mortem documenting the root cause, actions taken during the elevated session, and permanent corrective measures.
2. The Data Protection Officer must review the session audit log to verify that zero patient records were viewed or copied beyond the minimum necessary technical remedy.
3. A copy of the audit log and sign-off certificate is permanently attached to the clinic's organizational compliance file.
