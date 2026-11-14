# Cross-Project Tests

Tests that span the frontend and backend boundaries live here. Everything that can
be tested inside one deployment root stays in that root:

| Suite | Location | Runner |
|---|---|---|
| Backend unit, API, integration, security | `backend/tests/` | `pytest` from `backend/` |
| Objective-level unit tests | `backend/src/mind_dm/objectives/*/tests/` | `pytest` from `backend/` |
| Frontend unit / component | `frontend/src/tests/` | `vitest` from `frontend/` |
| Browser end-to-end | `frontend/e2e/` | `playwright` from `frontend/` |

## Folders

- `integration/` — frontend↔backend contract and API workflow checks that need both
  applications running.
- `contract/` — schema, payload and path-contract assertions shared across the
  applications.
- `end_to_end/` — full clinical workflow scenarios crossing both applications.

## Rules

- Use synthetic or pseudonymised data only. Never place real patient information in
  fixtures, logs or recorded artefacts.
- Do not import application packages from here by path; call the running services
  through their public HTTP interfaces so the tests stay honest about the boundary.
- These tests are optional for pull requests and required before a release that
  changes an API contract.
