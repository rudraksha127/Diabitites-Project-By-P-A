# ADR-023: Medication Ledger Evidence Taxonomy, Anti-Prescription-as-Ingestion Invariant, and Controlled Batch Imports

**Status:** APPROVED  
**Date:** 2026-11-07  
**Decision Reference:** D-034  
**Context:** Phase 6 — Application Foundation, QA & Pilot Launch (`V2-P39`)  
**Scope:** Medication Event Ledger, Semantic Evidence Taxonomy, Ingestion Inference Prohibition, Idempotent CSV/XLSX Batch Ingestion, Zero-Silent-Drop Quarantine Architecture.

---

## 1. Context and Problem Statement

In chronic disease management for Type 2 Diabetes across outpatient hospital systems, electronic health record (EHR) data, pharmacy claims, and patient recollections represent fundamentally disparate layers of evidentiary certainty. Traditional clinical informatics systems routinely commit one of two catastrophic modeling fallacies:

1. **The Ingestion Fallacy (Prescription-as-Ingestion):** Treating the issuance of a prescription or the dispensing of a pharmacy pack as biological ingestion. In real-world outpatient diabetes cohorts, non-adherence exceeds 40–50%. Conflating a prescribed drug with actual pharmacodynamic receptor occupancy creates severe time-travel and confounding leakage in downstream machine learning risk models.
2. **The Silent Drop Fallacy:** When ingesting batch CSV or Excel datasets from heterogeneous clinic management systems (CMS), rows with malformed dates, ambiguous medication names, or unparseable doses are quietly discarded. This creates missingness-not-at-random (MNAR) gaps and violates clinical evidentiary auditability.

MIND-DM requires an uncompromising architectural framework for medication events that preserves strict evidentiary hierarchy, eliminates automated ingestion inference, ensures deterministic idempotent batch ingestion, and mandates zero silent drops through a governed quarantine queue.

---

## 2. Decision Drivers

- **Clinical Safety & Legal Non-Device CDS Boundary:** Compliance with US FDA 520(o) and CDSCO Medical Device Rules 2017 (`is_diagnostic: false`). Medication records must be descriptive evidentiary facts, not autonomous medical directives.
- **Evidentiary Rigor:** Alignment with the frozen 5-Tier Semantic Hierarchy (`ADR-005`, `PRD-REQ-002`) and 8-Class Evidence Taxonomy (`CANONICAL-ERD`).
- **Deterministic Idempotency:** Ability to re-run identical batch imports without creating duplicate medication entries (`BR-MED-002`).
- **Auditability and Zero Silent Drops:** Every malformed, ambiguous, or incomplete row must be routed into a quarantined review state with explicit diagnostic reason codes and full lineage (`BR-MED-003`).

---

## 3. Considered Options

- **Option A (Loose EHR Mirroring):** Ingest raw medication tables as free text strings without taxonomy mapping; infer intake from prescription dates. *(Rejected: Violates core clinical safety principles; severe ML feature contamination).*
- **Option B (Strict Binary Split - Order vs Dispense):** Distinguish only orders and dispensings, discarding patient recall or bedside administration. *(Rejected: Inadequate for multimodal temporal fusion and real-world adherence tracking).*
- **Option C (Unified 8-Class Evidence Taxonomy with Decoupled 4-Tier Timestamps, Anti-Ingestion Invariant, and Governed Quarantine):** Map every event to an authoritative 8-class taxonomy and 5-tier semantic hierarchy, enforce `is_inferred_ingestion = False` on orders and dispenses, decouple 4-tier timestamps, compute deterministic idempotency keys, and route uncertain rows to quarantine. *(Selected).*

---

## 4. Decision Outcome: Chosen Option C

### 4.1 8-Class Medication Evidence Taxonomy
Every medication record in MIND-DM is classified into one of eight discrete event types:
1. `PRESCRIPTION_ORDER`: Physician order or e-prescription issued (Tier 1).
2. `REGIMEN_START`: First scheduled or documented start of a dosing regimen (Tier 1).
3. `DOSE_CHANGE`: Documented titration or frequency adjustment (Tier 1).
4. `DISCONTINUATION`: Deprescribing order or clinical stop (Tier 1; automatically deactivates active regimens).
5. `DISPENSING`: Pharmacy pack fulfillment or claims record (Tier 2).
6. `ADMINISTRATION`: Bedside hospital nurse-verified or directly observed administration (Tier 3).
7. `SELF_REPORT`: Patient recall, diary entry, or reported missed dose (Tier 4).
8. `ADHERENCE_INSTRUMENT`: Validated adherence score, e.g. MARS-5 or MMAS-8 (Tier 4).

### 4.2 Anti-Prescription-as-Ingestion Invariant (`BR-MED-001`)
The system strictly enforces that `is_inferred_ingestion` is boolean `False` across all `PRESCRIPTION_ORDER`, `REGIMEN_START`, and `DISPENSING` events. Pharmacological ingestion cannot be derived or assumed without Tier 3 direct observation, Tier 4 validated adherence/recall, or Tier 5 digital sensor telemetry.

### 4.3 Decoupled 4-Tier Timestamps
Every medication event records four independent chronological moments:
- `effective_time`: Biological or intended event execution moment.
- `recorded_time`: Entry timestamp into originating EHR or clinic software.
- `received_time`: Ingestion moment into the MIND-DM gateway.
- `available_time`: Moment the record became accessible for inference or clinician review.

### 4.4 Deterministic Batch Ingestion & Idempotency Key (`BR-MED-002`)
Batch imports compute an SHA-256 idempotency key:
$$\text{Key} = \text{SHA256}(\text{tenant\_id} \parallel \text{patient\_id} \parallel \text{norm(med\_name)} \parallel \text{event\_type} \parallel \text{effective\_time} \parallel \text{dose})$$
Re-executing an identical CSV/XLSX file or importing duplicate rows skips duplicate creation, returning identical job identifiers and zero phantom data.

### 4.5 Zero-Silent-Drop Quarantine & Reconciliation (`BR-MED-003`, `BR-MED-004`)
Rows failing schema validation (missing patient ID, unparseable date, unrecognized event type, negative dose) are immediately isolated into a tenant-scoped quarantine queue. Quarantined rows can be reviewed by `ROLE_CLINICIAN_RMP` or `ROLE_CLINIC_ADMIN` and either reconciled (re-ingested with verified parameters) or dismissed with mandatory clinical justification, writing an immutable SHA-256 chained audit ledger entry.

---

## 5. Consequences

### Positive
- Prevents clinical confounding and time-travel data leakage in ML models.
- Guarantees complete auditability and zero data loss during clinic onboarding.
- Empowers clinicians to resolve data discrepancies without engineering intervention.
- Ensures total regulatory compliance under FDA 520(o) and CDSCO Medical Device Rules 2017.

### Negative / Trade-offs
- Demands explicit field mapping and schema validation during CSV onboarding.
- Clinicians must manually review and reconcile quarantined error records.
