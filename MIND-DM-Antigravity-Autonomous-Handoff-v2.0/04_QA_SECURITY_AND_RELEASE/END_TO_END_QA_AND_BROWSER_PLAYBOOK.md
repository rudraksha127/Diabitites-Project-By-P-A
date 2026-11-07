# End-to-End QA and Browser Automation Playbook

## Test pyramid

- Unit: domain functions, validation, medication event semantics, time/unit conversion, permission predicates.
- Component: forms, tables, timeline, dialogs, states, accessibility and responsive behavior.
- Integration: repositories, services, DB transactions, imports, queues, model interface.
- API/contract: positive/negative authz, schemas, pagination, errors, idempotency, rate limits.
- Data/ML: schema checks, leakage tests, pipeline determinism, model reproducibility, calibration, abstention and drift scenarios.
- E2E: full user journeys with synthetic test identities/data.
- Non-functional: performance, accessibility, security, backup/restore, resilience and browser compatibility.

## Playwright

Follow the official Playwright best practices: test user-visible behavior, isolate tests and use deterministic fixtures: https://playwright.dev/docs/best-practices

Every page and visible control must map to a test or be explicitly marked as static/non-interactive. Prefer accessible roles/labels/test IDs where necessary. Save HTML reports, traces, screenshots and videos on failure, with synthetic fixtures only.

## Antigravity browser subagent

Use Antigravity's `/browser` browser subagent when available. Current Antigravity documentation says it can open/read/actuate local Chrome through Chrome DevTools MCP, take screenshots and record WebM interactions. Confirm Node.js/npx and Chrome remote debugging configuration as per official docs before relying on it: https://antigravity.google/docs/ide/browser?platform=linux

Do not pretend browser testing ran when the subagent/MCP is unavailable. Use Playwright and report the limitation.

## Critical journeys

1. Admin creates/updates a clinic and invites users.
2. User signs in, session refresh/recovery/revocation behaves safely.
3. Role/clinic permissions are enforced on UI and direct APIs.
4. Coordinator creates/imports a patient and resolves duplicate candidates.
5. Import preview identifies schema/unit/time/source problems; user confirms; batch is committed atomically and is reversible.
6. Clinician reviews longitudinal timeline and all source evidence.
7. Medication events show evidence type and do not imply ingestion.
8. Clinician records review/follow-up; audit trail is complete.
9. Research user accesses only approved de-identified research scope.
10. Shadow-model result stores correct model version, index time, horizon, uncertainty and data-sufficiency state; not surfaced as clinical action.
11. Optional patient submission is authorized, validated and reconciled.
12. Deactivated users and cross-clinic requests are denied.

## Evidence format

For every run: build/commit ID, environment, browser/version, exact command, test count, pass/fail/skip, HTML report, trace/screenshot path, non-PHI statement, known failures and issue IDs.
