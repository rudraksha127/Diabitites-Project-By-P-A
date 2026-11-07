# Production Readiness Checklist

Use separate statuses: `PASS`, `FAIL`, `NOT RUN`, `BLOCKED-HUMAN`, `NOT APPLICABLE`.

## Product and UX
- [ ] Master PRD and workflows reconciled with repository.
- [ ] Every route/page/component and control inventoried.
- [ ] Empty/loading/error/denied/stale/offline states implemented.
- [ ] Responsive layouts and accessibility checks pass.
- [ ] No fake data or fake risk labels in release mode.

## Engineering
- [ ] Reproducible install/build and lockfile.
- [ ] Typed contracts and server-side validation.
- [ ] DB migrations/rollback tested.
- [ ] Idempotent imports and safe retries.
- [ ] API docs and operational docs updated.

## Security/privacy
- [ ] Threat model and data-flow review current.
- [ ] Authentication, authorization, IDOR/BOLA and cross-clinic tests pass.
- [ ] Secrets scan clean; no secrets in Git/build artefacts.
- [ ] SAST/SCA/container/IaC scans completed and triaged.
- [ ] Encryption, audit, retention, consent and deletion controls mapped.
- [ ] No PHI in logs, screenshots, traces or test fixtures.
- [ ] Incident and breach response documented.

## QA
- [ ] Unit/integration/API/contract/E2E regression green.
- [ ] Every page/control has automated evidence or justified exception.
- [ ] Playwright report and traces reviewed.
- [ ] DevTools/browser console/network checked where available.
- [ ] Performance/load baseline and accessibility report available.
- [ ] Backup restore and rollback drill passed in non-production.

## Data and AI
- [ ] Dataset license/access/lineage verified.
- [ ] Cohort/endpoint/horizon/splits prespecified.
- [ ] Train/test leakage tests pass.
- [ ] Baseline and model comparisons reproducible.
- [ ] Calibration/uncertainty/robustness/subgroup evidence exists.
- [ ] Model card and data card complete.
- [ ] AI remains shadow/research-only unless separate gate approved.

## Operations
- [ ] Staging deployment smoke-tested.
- [ ] Health/readiness and PHI-safe observability confirmed.
- [ ] Secret rotation, backup and restore procedures rehearsed.
- [ ] Rollback and incident runbooks validated.
- [ ] RPO/RTO/SLO based on actual needs and measured baseline.
- [ ] Cost and cloud commitments approved by account owner.

## Human and regulatory approvals
- [ ] Clinical intended use and endpoints reviewed by qualified clinician/statistician.
- [ ] Data use/ethics/consent approvals available.
- [ ] Privacy/legal review and regulatory classification documented.
- [ ] CDSCO/other market authorization status confirmed by qualified specialist where required.
- [ ] Production activation for real patients explicitly authorized.

**A software-ready staging release does not imply clinical approval or production permission.**
