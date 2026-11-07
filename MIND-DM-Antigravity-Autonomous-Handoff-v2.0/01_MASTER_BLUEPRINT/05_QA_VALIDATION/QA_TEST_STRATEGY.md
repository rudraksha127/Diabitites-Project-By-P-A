# QA, Verification and Validation Strategy

## Quality model

Separate four forms of evidence:
1. **Software verification:** does the software meet its specified requirements?
2. **Model verification:** was the model trained/evaluated correctly without leakage or reproducibility defects?
3. **Clinical validation:** does the model/output perform appropriately in the intended population and workflow?
4. **Operational validation:** can the service be securely deployed, monitored, restored and supported?

A passing software test does not establish clinical validity. Synthetic fixtures are not clinical evidence.

## Test layers

- Static analysis, formatting, type checking, dependency and secret scans.
- Unit tests for business rules, event semantics, unit conversion and validation.
- Component tests for form states, loading/empty/error/permission states.
- API integration tests including authorization and organization scope.
- Database constraints, transaction, migration and idempotency tests.
- Import tests with valid/invalid/duplicate/malformed files.
- Model pipeline tests for leakage, split integrity, train-only transforms and deterministic replay.
- Model evaluation tests on synthetic fixtures for code correctness only.
- E2E tests using Playwright for every user journey and critical page control.
- Browser console/network inspection using Chrome DevTools MCP where available.
- Accessibility: keyboard, semantic landmarks, labels, focus, contrast, zoom and automated scans plus manual review.
- Performance/load tests derived from expected pilot scale and service SLOs.
- Security tests including IDOR/BOLA, role escalation, tenant isolation, upload/export and session handling.
- Failure/recovery tests: database outage, source outage, model service timeout, queue retry, backup restore, rollback.

## UI control coverage

Inventory every page, subpage and interactive control. Each item must link to:
- requirement ID;
- role/permission;
- normal test;
- invalid/error test;
- loading/empty state test;
- access-denied test where relevant;
- mobile/responsive state;
- automation selector strategy;
- evidence artifact.

No inert buttons or fake controls. If a control is decorative, it must not look interactive.

## E2E policy

Use stable accessible selectors (role/name/label/test ID); avoid brittle positional selectors. Test from real login to completion, including persisted server state and audit records. Capture screenshots, traces, console logs and network failures. Redact PHI from artifacts. Browser tests use synthetic fixtures unless approved data access is explicitly authorized.

## Exit criteria

Each prompt must state tests executed, exact command, pass/fail/skip and evidence location. A test not run is NOT PASS. A flaky test is not silently ignored. Open issues are triaged with severity and owner. Critical authorization/security defects block progression.

## Clinical/model validation boundary

Research results require appropriate cohort design, endpoint adjudication, patient-level splits, temporal/external validation as possible, uncertainty and confidence intervals, calibration, subgroup analysis and prospective workflow assessment when justified. Model metrics must not be fabricated or inferred from software tests.
