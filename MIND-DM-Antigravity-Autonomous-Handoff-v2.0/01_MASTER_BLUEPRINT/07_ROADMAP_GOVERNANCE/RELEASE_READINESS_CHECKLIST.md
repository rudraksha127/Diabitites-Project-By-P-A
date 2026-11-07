# Release Readiness Checklist

## Product and workflow
- [ ] Buyer, users, workflow and success metrics validated with target clinics.
- [ ] Master PRD and traceability current.
- [ ] No fake controls; every interactive control has a requirement and automated/manual test.
- [ ] User training, onboarding, support and feedback route exist.

## Clinical and AI
- [ ] Intended use and claims reviewed by qualified specialists.
- [ ] Research data lawful and approved; ethics/consent/waiver addressed.
- [ ] Outcome, cohort, horizon and analysis plan frozen.
- [ ] Patient-level and temporal leakage audit passed.
- [ ] External validation and subgroup evidence documented as available.
- [ ] Calibration, uncertainty, abstention and false-alert burden evaluated.
- [ ] Model card, limitations and release approval present.
- [ ] No diagnosis/prescription/medication adjustment/autonomous emergency advice.
- [ ] If insufficient data, the system clearly abstains.

## Security and privacy
- [ ] Threat model and privacy assessment approved.
- [ ] Server-side authorization and organization isolation tests pass.
- [ ] Secrets, dependency and container checks reviewed.
- [ ] Audit, export, retention, deletion and access-review processes tested.
- [ ] Incident and breach response runbooks reviewed.

## Engineering and operations
- [ ] Unit, integration, E2E, accessibility, regression and performance tests recorded.
- [ ] Playwright traces/screenshots and browser console/network review stored with PHI redacted.
- [ ] Monitoring, error reporting and operational ownership set.
- [ ] Backup restore tested; RPO/RTO approved.
- [ ] Rollback procedure tested.
- [ ] CI/CD staging and production separation verified.
- [ ] Deployment, data migration and support runbooks complete.

## Approval
Release state: Research / Internal demo / Shadow mode / Controlled pilot / Production.
Approvers, evidence, open risks, expiry/review date and rollback owner must be recorded.
