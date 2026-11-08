# ADR-025: Clinician Dashboard, Review Queue & Non-Device CDS Integration

## Status
**ACCEPTED** (Decision **D-036**, Prompt **V2-P40**)

## Context
In Indian outpatient diabetes clinics, clinicians (Registered Medical Practitioners - RMPs) and care coordinators review dozens of patients daily, often having as little as 30 to 60 seconds per patient before face-to-face consultation. Raw longitudinal EHR data causes severe cognitive fatigue, while uncurated black-box algorithmic scores risk causing anchoring bias or diagnostic error. 

Furthermore, under the **Drugs and Cosmetics Act, Medical Device Rules (MDR 2017)** and **CDSCO Guidelines on Software as a Medical Device (SaMD)**, clinical decision support software that calculates risk scores or care trajectories must remain strictly non-diagnostic and assistive. It must never replace clinical judgment, never generate unvalidated predictive claims as biological facts, and never assert causal etiology ("caused by", "due to", "led to").

We require a high-density, sub-second clinician dashboard, prioritized review queue, and 30-second pre-visit summary that enforces:
1. **Inviolable Non-Causal Vocabulary Contract:** Algorithmic explanations and clinical review rationales must strictly use correlational terminology ("statistically associated with", "empirical risk accelerator") and never assert causal etiology ("caused", "due to", "led to", "leads to", "because").
2. **Deterministic Data Freshness & Longitudinal Data Sufficiency Gate (`BR-CDS-003`):** Numerical risk predictions must be automatically suppressed and replaced with explicit abstention notices if data does not meet minimum longitudinal criteria ($\ge 2$ visits, $\le 540$ days recency, $\ge 60$ days span, baseline HbA1c present).
3. **Role-Based Access Control & Clinical Override Auditability:** Care coordinators and clinic admins can view the queue and pre-visit summaries to coordinate scheduling; however, executing non-device CDS evaluations and overriding/acknowledging high-priority risk warnings is strictly gated to authenticated `ROLE_CLINICIAN_RMP` physicians and logged to an immutable audit ledger.

---

## Options Considered

1. **Option A: Unfiltered Real-Time Predictive Alerts & Push Modals (Rejected):**
   - High alert fatigue; popups disrupt clinical consultation flow.
   - Pushing raw scores without data sufficiency checks exposes patients to hallucinated or stale predictions.
   - High risk of classification as an unregulated medical device under CDSCO.

2. **Option B: Static Tabular EHR Viewer without Prioritized Triage (Rejected):**
   - Clinicians must manually inspect every record to identify poorly controlled or high-risk patients.
   - 30-second pre-visit workflow impossible; high probability of missing critical adherence lapses or rapid eGFR decline.

3. **Option C: Tiered Review Queue, 30-Second Pre-Visit Summary & Non-Device CDS Gating (SELECTED):**
   - **Triage Review Queue:** Multi-factor heuristic and calibrated triage that partitions the outpatient day into 5 clear priority cohorts (`HIGH_PRIORITY_REVIEW`, `ELEVATED_CARE_COORDINATION`, `ROUTINE_MONITORING`, `DATA_SUFFICIENCY_DEFICIT`, `UNEVALUATED_NEW_PATIENT`).
   - **30-Second Pre-Consultation Summary:** High-density modal presenting 4 key trajectory glance cards (HbA1c trajectory, eGFR slope, BP status, adherence PDC), non-device CDS disposition banner, 5-tier active medication regimens, and recent lab observations.
   - **Data Freshness & Sufficiency Gates (`BR-CDS-003`):** Automatic abstention (`ABSTAINED_SPARSE_DATA`, `ABSTAINED_STALE_DATA`) when inputs do not meet mathematical minimums.
   - **Deterministic Non-Causal Language Enforcement:** Regular expression filter (`_CAUSAL_REGEX`) validating all explanations and pathway recommendations at service boundaries.
   - **Strict RBAC & Dual-Custody Audit:** RMP-only CDS evaluation and warning acknowledgment with required justification logged in the clinical audit trail.

---

## Decision
We adopt **Option C: Tiered Review Queue, 30-Second Pre-Visit Summary & Non-Device CDS Gating**.

### Core Technical Architecture

1. **Review Queue Service (`ClinicianDashboardService`):**
   - Aggregates upcoming and waiting patients from the registry (`PatientRegistryService`) and medication ledger (`MedicationLedgerService`).
   - Computes data freshness category:
     - `FRESH_UNDER_90D`: Last observation $< 90$ days.
     - `MODERATE_90_180D`: Last observation $90 - 180$ days.
     - `STALE_OVER_180D`: Last observation $180 - 540$ days.
     - `CRITICAL_STALE`: Last observation $> 540$ days.
     - `NO_RECORDS`: Zero lab observations recorded.
   - Computes data sufficiency per `BR-CDS-003`:
     - Requires $\ge 2$ lab/encounter visits, span $\ge 60$ days, recency $\le 540$ days, and at least one baseline HbA1c.

2. **30-Second Pre-Visit Summary:**
   - Synthesizes 4-card Trajectory Glance:
     1. HbA1c Trajectory: Latest value, baseline, delta, and freshness.
     2. Renal Function: Latest eGFR, estimated 24-month slope.
     3. Blood Pressure: Latest seated BP, 90-day mean SBP.
     4. Medication Adherence: 180-day Proportion of Days Covered (PDC) and gap detection.
   - CDS Disposition Banner: Displays clinical tier (Red / Amber / Green / Abstained / No Data), calibrated risk estimate, conformal coverage guarantee (90%), actionable checklist, and mandatory non-device statutory watermark.
   - Active Regimens: Displays active therapies categorized by the 5-tier evidence taxonomy (Prescription, Dispensing, Administration, Self-Report, Ingestion).
   - Recent Labs: Displays recent laboratory observations with abnormal flags.

3. **Inviolable Non-Causal Vocabulary Contract:**
   - Evaluated in `ClinicianDashboardService._validate_non_causal_contract`.
   - Prohibits causal terms: `\b(caused|causing|because|due to|led to|leads to)\b`.
   - Replaces with correlational language: "statistically associated with", "empirical risk accelerator", "in the presence of".
   - Raises HTTP 422 if an unvalidated causal claim is generated.

4. **Role-Based Access Control:**
   - Viewing queue and pre-visit summary: `ROLE_CLINICIAN_RMP`, `ROLE_CARE_COORDINATOR`, `ROLE_CLINIC_ADMIN`.
   - Evaluating CDS (`POST /api/v1/cds/evaluate`): `ROLE_CLINICIAN_RMP` only.
   - Acknowledging warnings (`POST /api/v1/cds/warnings/{id}/ack`): `ROLE_CLINICIAN_RMP` only; clinical override of High-Priority warnings requires explicit clinical rationale ($\ge 10$ characters).

5. **Frontend Implementation:**
   - `ClinicianDashboardView.tsx`: Full queue table with 5 triage counter cards, priority filter pills, freshness selector, debounced UHID/name search, high-density rows, and pre-visit modal launch button.
   - `PreVisitSummaryModal.tsx`: Complete 30-second summary interface with tabbed views, statutory disclaimers, trajectory metrics, and warning acknowledgment flow.

---

## Consequences & Compliance

- **CDSCO Non-Device Exemption:** All responses include `is_diagnostic: false` and statutory disclaimer: *"MIND-DM is a non-diagnostic clinical decision support tool for registered medical practitioners only. Not a medical device under MDR 2017."*
- **NMC Code of Medical Ethics (2023):** Ensures the final diagnostic and therapeutic decisions remain exclusively with the Registered Medical Practitioner.
- **DPDP Act 2023 Compliance:** Patient phone numbers are masked (`XXXXXX1234`), and tenant isolation is enforced at the database and service layer.
