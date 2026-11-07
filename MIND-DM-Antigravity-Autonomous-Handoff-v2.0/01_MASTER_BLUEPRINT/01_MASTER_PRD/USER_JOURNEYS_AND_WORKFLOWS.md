# End-to-End User Journeys & Business Rules

## A. Clinic setup
Owner verifies organisation, invites staff, staff accept invitation and authenticate, owner assigns least-privilege role/patient scope, audit event records change. No client-side role picker; invitation expires; offboarding revokes sessions.

## B. Patient onboarding
Authorised staff creates/imports minimum record; duplicate candidates are surfaced; merge requires authorised confirmation and preserves source history; applicable privacy notice/lawful basis/consent/retention metadata are recorded. No silent merge or excess identifiers.

## C. Clinical import
Choose approved source/import type; validate file, schema, encoding, units, time zone and rows; preview accepted/rejected rows; confirm; keep raw source immutable; create canonical records with provenance; provide reconciliation and reversible batch correction. Retrying same idempotency key must not duplicate. Never delete a clinically plausible extreme value automatically.

## D. Patient timeline review
Clinician opens authorised patient; timeline shows HbA1c, glucose, BP and approved measurements with original/normalised units, event time, recorded time, source and quality. Medication events use separate evidence types. Missing/stale/conflicting information is visible. Clinician records assessment/follow-up. Empty timeline is not labelled normal.

## E. Medication evidence
- Order/prescription = order event, not ingestion.
- Dispensing/refill = distinct dispense event.
- Administration = only when administration source exists.
- Patient-reported use/adherence = self-reported.
- Actual ingestion = unknown unless sufficiently direct evidence exists.
- Dose/frequency changes retain effective dates and uncertainty.
- Regimen change is not automatically failure/deterioration.

## F. Clinical review and follow-up
Clinician reviews queue, summary references only recorded facts, missing evidence is surfaced, RMP records note/status/follow-up, coordinator manages bounded administrative tasks. Audit records actor/action/time.

## G. Research run
Verify rights/ethics; register dataset version/hash; freeze cohort/index/outcome/horizon/features; patient/time split; train-only preprocessing; baseline first; keep natural missingness separate from simulated stress tests; hold final test untouched; report calibration, uncertainty, false alerts, lead time and subgroup limits. Negative findings retained.

## H. Future AI warning (gated)
Only eligible validated model/version; run data sufficiency/OOD check; abstain if insufficient; persist cutoff/model/horizon/score/uncertainty/evidence; clinician reviews/acknowledges/overrides under approved process; no software treatment action.

## Business invariants
Every event retains patient, source, event time, record time, author/source system, units and corrections. Every feature is available at index time. Each prediction is reproducible from model version and data cutoff. Every workflow action is permission-checked and audited. Research outputs never automatically become production outputs.
