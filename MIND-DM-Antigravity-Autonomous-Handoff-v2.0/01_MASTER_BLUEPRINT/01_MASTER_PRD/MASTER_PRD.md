# Master Product Requirements Document — MIND-DM

**Version:** 1.0 working baseline. Requirements freeze only after V2-P00–V2-P14.

## 1. Product summary
MIND-DM organises longitudinal diabetes-care information for authorised clinics and care teams. The first release focuses on a reliable patient timeline, source-aware medication-event ledger, clinical measurements, data-quality context and clinician review workflow. Research models may later estimate future glycaemic deterioration, but remain investigational until evidence and regulatory gates are satisfied.

## 2. Problem
At follow-up, clinicians/staff may reconstruct a patient's trajectory across labs, glucose readings, medication records and patient-reported information. Records may be fragmented, irregular, duplicated, incomplete or inconsistently timed. The product should reduce reconstruction effort without obscuring provenance or overstating evidence.

## 3. Goals
1. Accurate, time-ordered, source-traceable longitudinal record.
2. Distinguish prescription/order, administration, dispensing/refill, self-report and actual ingestion evidence.
3. Surface missingness, stale/conflicting records and source limitations.
4. Support clinician review without taking clinical authority from the RMP.
5. Provide a governed research environment for fair model comparison.
6. Demonstrate workflow value, secure handling and reliable operation.

## 4. Non-goals
No autonomous diagnosis, medication selection, treatment recommendation or dose modification; no emergency monitoring claim; no EMR replacement; no guaranteed medication-effectiveness determination; no consumer coaching marketplace; no claim of clinical validity from software testing alone.

## 5. User roles
- Clinic owner/admin: organisation/users and operations.
- RMP/clinician: reviews timeline and, only after approval, qualified decision-support outputs.
- Care coordinator: bounded record preparation, import reconciliation and admin follow-up; no independent clinical decisions.
- Research/data steward: approved de-identified research datasets in segregated scope.
- Patient contributor/viewer: optional own-record data submission and permitted views.
- Platform operator/support: tightly restricted, just-in-time and audited access.

Detailed proposed matrix: `USER_ROLES_AND_PERMISSION_MATRIX.md`.

## 6. Functional requirements
### FR-01 Identity and organisation
Authenticate users; resolve membership server-side; enforce least privilege and organisation isolation; support secure recovery, session revocation and audit. No client-side role selector.

### FR-02 Patient registry
Create/import minimum-necessary patient record; duplicate candidate detection and human-confirmed merge; consent/purpose/retention metadata according to legal design; source linkage.

### FR-03 Clinical observations
Store approved glucose types, HbA1c, BP and other relevant observations. Preserve original value/unit/source/time; normalised value/unit is an additional representation. Distinguish event time from recorded/received time.

### FR-04 Medication event ledger
Represent medication concept, dose, route, frequency, validity interval, start/stop/switch/change and source. Keep order/prescription, administration, dispensing/refill, patient report and verified ingestion distinct. Never silently infer adherence or exposure.

### FR-05 Ingestion and reconciliation
Validated structured imports/document attachments; format/schema/required field/duplicate/unit/time checks; preview; row-level errors; reconciliation and import-batch rollback. Raw source immutable.

### FR-06 Timeline and review
Chronological observations, medication events, encounters and source docs; filters; data freshness/missingness; fact-based pre-visit summary; clinician review notes and follow-up tasks.

### FR-07 Research/model platform
Dataset registry, rights/licence and lineage; immutable experiment config/code/data/split/random seed/model card/metrics; Track A and Track B separate; comparable splits; data sufficiency and abstention.

### FR-08 Risk assessment (future gated)
Persist model version, inference time, index time, horizon, endpoint, score/probability, uncertainty, calibration and sufficiency. Warn only for validated population/setting/data and approved thresholds. Deduplicate and audit. Never trigger treatment change.

### FR-09 Audit/privacy/security
Audit access, exports/imports, edits, consent changes, model deployment and risk review. Retention/deletion/correction per legal review. Encryption, secrets management, backups, restore, incident response.

## 7. Main user journeys
1. Admin creates organisation and users.
2. Coordinator imports a patient record; system validates and reconciles.
3. Clinician reviews timeline, measurement provenance, medication event evidence and gaps.
4. Clinician records an independent assessment and follow-up.
5. Research steward uses only approved/de-identified data in a segregated environment.
6. Future shadow model output is compared to subsequent outcomes; not used in care.
7. Only after appropriate approval, qualified output may be shown for clinician review.

## 8. Non-functional requirements
- Security: server-side authorisation, least privilege, organisation isolation if multi-org, secure sessions, audit, secret protection.
- Privacy: minimisation, purpose limitation, lawful processing, retention/deletion/correction and breach response.
- Reliability: idempotent imports, transactions, safe retries, restore and graceful failure.
- Performance: define from pilot volumes and observed load, not invented SLAs.
- Accessibility: target WCAG 2.2 AA where practicable.
- Usability: compact clinical information density, responsive desktop/tablet/mobile and no colour-only risk signals.
- Maintainability: modular design, typed contracts, migrations, tests, ADRs and current docs.
- Interoperability: canonical internal model; tested FHIR/ABDM adapter when justified.
- Observability: PHI-safe logs, metrics, traces and audit separation.

## 9. Success measures
Pilot baselines/targets must be measured: pre-visit review time; source/time/unit provenance completeness; import success/errors; duplicate/conflict correction burden; weekly active clinicians and repeat use; percentage visits using timeline; clinician-rated usefulness; renewal willingness and implementation/support cost.

AI measures include Brier/log loss, calibration intercept/slope, AUROC/AUPRC, sensitivity/PPV at validated threshold, false alerts per patient-time, lead time, risk-coverage/abstention and subgroup results. Accuracy alone is insufficient.

## 10. MVP acceptance
- Required roles have verified server-side permissions.
- Cross-organisation access denied/tested if multi-org.
- Imports validated, batch-reversible and traceable.
- Medication evidence types cannot be conflated.
- Timeline shows original/normalised units, provenance and time semantics.
- Clinician review protected and audited.
- Every page and interactive control has an automated test.
- Critical journeys pass E2E with evidence.
- No unresolved critical/high security defect without documented risk owner.
- Backup restoration demonstrated in non-production.
- Deployment, rollback, incident and support docs exist.
- Predictive output remains hidden/research-only unless separate gates pass.

## 11. Approval caveat
The exact intended-use statement, clinical endpoint, regulatory classification, consent and retention require review by clinicians, statistician, privacy/legal counsel and the institution before real patient data or clinical deployment.
