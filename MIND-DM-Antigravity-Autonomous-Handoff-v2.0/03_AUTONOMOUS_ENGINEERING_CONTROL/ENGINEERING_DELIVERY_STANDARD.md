# Engineering Delivery Standard

## Definition of done for each feature

A feature is not complete until applicable layers are covered:
- UX/page/component, including loading, empty, error, permission denied, stale/offline and responsive states;
- frontend validation and server-side validation;
- API endpoint/contract with safe error schema;
- authorization and organisation/record-level scope;
- persistence/schema migration with transaction, constraints and rollback plan;
- audit and provenance as appropriate;
- unit, integration, API, regression and E2E tests;
- accessibility and security tests;
- updated documentation, telemetry and support notes.

## Code quality

- Use strict typing and schema validation at boundaries.
- Use domain services, repositories/adapters and clear module boundaries; avoid giant controllers/components.
- Avoid hidden side effects, shared mutable state and unbounded background tasks.
- Use idempotency keys or dedupe keys for retryable imports/events.
- Use transactions for multi-record imports and clinical edits.
- Version API and model contracts.
- Validate uploaded file size, type, content, encoding, schema and malware risk; store outside executable web root.
- Do not log raw request bodies that may contain PHI.
- Enforce rate limits and abuse protection on authentication, imports, search and sensitive endpoints.

## UI quality

- Clinical density without visual clutter; clear patient identity and context; timestamps and units always visible.
- Show source/provenance and uncertainty with textual labels, not colour alone.
- Avoid auto-generated fake graphs or fake risk values.
- All controls have keyboard focus and accessible names.
- Confirm high-impact edits and show before/after changes.
- Ensure responsive desktop/tablet/mobile layouts.

## Database and migration quality

- Referential integrity and appropriate uniqueness constraints.
- Index actual query paths; avoid speculative indexes.
- Use encryption and scoped access for sensitive fields where appropriate.
- Migration tests on empty DB and representative synthetic prior versions.
- Backup before high-risk migrations; prove rollback or forward-recovery.
- Never run destructive migrations on production automatically.

## Git and release discipline

- Preserve uncommitted changes; do not force push or rewrite user history.
- Use small commits with factual messages when committing is enabled.
- Avoid adding secrets, raw datasets or generated PHI to Git.
- Pin dependencies/lockfiles; run vulnerability and license scans.
- Update changelog and release notes.
