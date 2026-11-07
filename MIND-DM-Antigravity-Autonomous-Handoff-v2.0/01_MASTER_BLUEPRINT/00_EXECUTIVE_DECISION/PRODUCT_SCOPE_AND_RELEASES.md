# Product Scope & Release Strategy

## Release 0 — Research and workflow foundation
Product discovery, clinical workflow mapping, data dictionary, security architecture, controlled record import and timeline prototype using synthetic data for software tests and authorised de-identified data for research. No patient-facing medical advice or clinical risk prediction.

## Release 1 — Clinic workflow pilot
Organisation/user access, patient registry, source document/structured import, observations timeline, medication event ledger, data quality flags, clinician review notes, audit and export. Patient contribution only after a separate usability/privacy gate.

## Release 2 — Retrospective research AI
Dataset/cohort frozen, endpoint approved, patient/time splits fixed, baselines and model comparisons, calibration, uncertainty, robustness, subgroup and reproducibility. Research report only.

## Release 3 — Shadow-mode evaluation
Predictions generated but not shown as clinical advice or used for care. Compare with subsequent outcomes and clinician review under approved protocol; monitor calibration, false alerts, missingness and shift.

## Release 4 — Controlled clinical decision support (conditional)
Only after independent validation, intended-use/regulatory assessment, risk management, clinical governance, training, monitoring, approvals and rollback. Human review remains mandatory.

## Explicitly out of initial scope
- Full EMR, billing/inventory or hospital operations replacement.
- Diabetes reversal/coach marketplace.
- Autonomous AI doctor, diagnosis, prescribing or dose adjustment.
- Hardware/CGM sensor manufacturing.
- Mandatory CGM or continuous tracking.
- Emergency/acute hypoglycaemia monitoring claims without dedicated validation and regulatory assessment.
- Claims of preventing complications before evidence.
