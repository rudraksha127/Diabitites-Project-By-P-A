# MIND-DM User & Administrator Operational Manual

**Document Identifier:** `GUIDE-OPS-01`  
**Version:** 2.0 (Authoritative Release Guide)  
**System Classification:** Non-Device Clinical Decision Support (US FDA 520(o) | CDSCO Medical Device Rules 2017)  
**Target Audience:** Registered Medical Practitioners (RMPs), Care Coordinators, Clinic Administrators, Systems/SRE Engineers

---

## 1. Clinician Operational Manual (Registered Medical Practitioners)

### 1.1 Outpatient Triage Review Queue:
Upon logging in with `ROLE_CLINICIAN_RMP`, the clinician dashboard presents a prioritized review queue organized into 5 clinical cohorts:
1. **High-Priority Review:** Patients with accelerated HbA1c elevation ($\Delta\text{HbA1c} > +1.0\%$) or eGFR slope $< -5\text{ mL/min/1.73m}^2/\text{yr}$.
2. **Care Coordinator Assigned:** Patients with pending medication reconciliation.
3. **Routine Outpatient Follow-up:** Stable T2DM maintenance visits.
4. **Data Deficit (Abstention):** Patients with $< 2$ longitudinal visits where algorithmic predictions are automatically suppressed per `BR-CDS-003`.
5. **New Patient Intake:** First-time clinic visits requiring baseline clinical intake.

### 1.2 30-Second Pre-Consultation Summary Modal:
Clicking any patient opens the 30-second pre-visit summary modal:
- **Card 1: HbA1c Trajectory:** Displays recent vs baseline values and delta.
- **Card 2: Renal Trajectory (eGFR):** Displays current eGFR and longitudinal slope.
- **Card 3: Blood Pressure Trajectory:** Shows systolic/diastolic control trend.
- **Card 4: Medication Adherence (PDC):** Calculates Proportion of Days Covered across active regimens.
- **Non-Device CDS Disposition Banner:** Displays calibrated risk score, 90% conformal prediction bounds, and statutory disclaimer watermark.

### 1.3 Certified Laboratory Source Provenance Modal:
Clicking any data point on the longitudinal SVG timeline opens the **Certified Provenance Modal**:
- Displays raw source value and raw units as measured by the diagnostic equipment.
- Certified laboratory network name (e.g. Dr. Lal PathLabs) and pathologist sign-off.
- Four-tier decoupled timestamps (`effective_time`, `recorded_time`, `received_time`, `available_time`).
- Tamper-evident SHA-256 PDF hash for forensic auditability.

### 1.4 Clinical Review Disposition State Machine:
Clinicians record clinical actions using the **4-State Disposition Modal**:
- **Acknowledge:** Clinician accepts recommendation and schedules follow-up ($1\text{ to }12\text{ weeks}$).
- **Defer:** Action postponed pending laboratory repeat or specialist referral.
- **Dismiss:** Recommendation dismissed as not clinically indicated (requires mandatory $\ge 10$-character clinical justification).
- **Override:** Clinician intentionally chooses an alternate management course (requires mandatory $\ge 10$-character clinical justification).
- **Inviolable Non-Causal Vocabulary Gate:** Form validation blocks causal words (`caused by`, `due to`, `because of`, `leads to`) in real time, preventing unverified causal claims from entering the patient's legal medical record.

---

## 2. Care Coordinator Operational Manual

### 2.1 Patient Master Intake:
1. Open the **Patient Registry** tab.
2. Enter patient demographic information. Mobile phone numbers are automatically hashed using HMAC-SHA256 (`BR-REG-001`) with phone masking (`+91 98*** **321`).
3. If an existing patient matches phone hash and year of birth, the **Duplicate Candidate Modal** opens automatically. Merging requires explicit confirmation and clinical rationale.

### 2.2 Controlled Medication Import Wizard:
1. Navigate to the **Medication Ledger** tab and click **Import Records (CSV)**.
2. Select or drag the outpatient clinic prescription export file.
3. Review column auto-mapping (Drug Name, Dose, Frequency, Evidence Tier).
4. Valid rows are committed atomically with SHA-256 batch idempotency.
5. Malformed rows (unrecognized brand name, missing dose) are safely routed to the **Quarantine Review Queue** with zero silent drops.

### 2.3 Quarantine Reconciliation:
1. Inspect quarantined rows in the quarantine table.
2. Map unrecognized local brand names to standard RxNorm active ingredients.
3. Submit reconciliation with coordinator notes. Records transition to `ACTIVE` with full provenance tracking.

---

## 3. Clinic Administrator Operational Manual

### 3.1 Role-Based Access Control (RBAC) & MFA:
- Clinic administrators manage user accounts across the 6 discrete roles.
- Mandatory Multi-Factor Authentication (MFA) is enforced for all clinical staff.
- Emergency break-glass elevation requires dual-custody authorization and generates a 60-minute expiring token.

### 3.2 DPDP Act 2023 Two-Phase Cryptographic Dissociation:
When a patient exercises their right to erasure under DPDP Act 2023 Section 12:
1. Navigate to **Data Governance & Privacy**.
2. Select the patient and click **Execute Two-Phase Cryptographic Dissociation**.
3. **Phase 1 (Immediate Demographics Shredding):** Personal identifiers (`full_name`, `phone`, `email`) are scrubbed in memory and replaced with `[DISSOCIATED_DATA_PRINCIPAL]`. Phone hash is purged from search indices.
4. **Phase 2 (Statutory Retention Lock):** De-identified clinical timeline is locked for $1095\text{ days}$ (3 years) to satisfy National Medical Commission (NMC) regulations. Hard deletion is prevented by software policy until expiry.
5. An immutable `DissociationReceipt` with SHA-256 audit digest is generated for the data principal.

---

## 4. Systems & SRE Operations Manual

### 4.1 Automated Backup Snapshot Creation:
```powershell
python scripts/ops/backup_snapshot.py --tenant-id tenant-apollo-mumbai --tag "scheduled-nightly"
```
Creates an AES-256-GCM encrypted snapshot archive in `data/backups/` and registers the event in the chained audit ledger.

### 4.2 Automated Restore Verification Drill:
```powershell
python scripts/ops/restore_snapshot.py --backup-id bak-xxxxxxxxxxxx
```
Verifies bit-for-bit SHA-256 checksum integrity and confirms RTO $< 15\text{ minutes}$ and RPO $< 5\text{ minutes}$.

### 4.3 Automated Canary Rollback Drill:
```powershell
python scripts/ops/rollback_drill.py --tag "canary-test"
```
Simulates canary release failure, reverts schema via `run_migrations.py --rollback`, restores snapshot state, and verifies zero data loss in sub-second duration.

### 4.4 Prometheus Telemetry Scraping:
Access operational metrics at:
`http://localhost:8000/api/v1/system/metrics`
Prometheus metrics provide throughput, latency distributions, triage queue depth, quarantine backlog, and 90% conformal coverage with an inviolable zero-PHI guarantee.
