# Test Case Catalog — Initial Baseline

This catalog is a traceable starter set. The coding agent must expand it after inspecting the actual page/control inventory.

| ID | Area | Test | Expected result | Priority |
|---|---|---|---|---|
| AUTH-001 | Authentication | Valid login | Secure session established | P0 |
| AUTH-002 | Authentication | Invalid credentials | Generic safe failure; no identity leak | P0 |
| AUTH-003 | Session | Expired/revoked session | Protected operation denied | P0 |
| AUTH-004 | Authorization | Client attempts role escalation | Server denies | P0 |
| TEN-001 | Organization | User requests another clinic's patient | Denied; no data leak | P0 |
| TEN-002 | Organization | Cross-clinic export/list/search | Strictly scoped | P0 |
| PAT-001 | Patient | Duplicate identifier candidate | Review workflow; no silent merge | P0 |
| PAT-002 | Patient | Wrong-patient linkage correction | Audited and reversible under policy | P0 |
| IMP-001 | Import | Valid CSV/XLSX | Preview, validation and idempotent commit | P0 |
| IMP-002 | Import | Malformed/oversized file | Rejected safely with useful error | P0 |
| IMP-003 | Import | Duplicate retry | No duplicate canonical events | P0 |
| IMP-004 | Import | Mixed units / bad timestamps | Row-level validation/quarantine | P0 |
| OBS-001 | Observation | Unit normalization | Raw value preserved; normalized value correct | P0 |
| OBS-002 | Observation | Clinically extreme value | Flagged, not silently deleted | P0 |
| MED-001 | Medication | Prescription event | Represented as prescription only | P0 |
| MED-002 | Medication | Refill/self-report event | Evidence type retained; no ingestion inference | P0 |
| TIM-001 | Timeline | Late-entered/backdated event | Event/record/availability time distinct | P0 |
| REV-001 | Review | Clinician acknowledges signal | Reviewer, time and disposition audited | P0 |
| REV-002 | Review | Unauthorized care coordinator disposition | Denied according to role matrix | P0 |
| MOD-001 | Model API | Unknown schema version | Rejected safely | P0 |
| MOD-002 | Model API | Insufficient/stale data | Abstention/qualified state | P0 |
| MOD-003 | Model API | Model service unavailable | Core patient record still usable | P0 |
| AUD-001 | Audit | Record edit/export/model review | Required audit event recorded | P0 |
| SEC-001 | Security | IDOR/BOLA attempt | Denied for every object type | P0 |
| SEC-002 | Upload | Malicious file / parser abuse | Rejected or quarantined | P0 |
| SEC-003 | Secrets | Scan repository/build | No exposed secret | P0 |
| UI-001 | Accessibility | Keyboard-only full workflow | Operable and focus visible | P1 |
| UI-002 | Accessibility | Form labels/errors | Programmatically associated | P1 |
| UI-003 | Responsive | Common mobile/tablet/desktop widths | No critical overflow or blocked controls | P1 |
| E2E-001 | E2E | Clinic admin creates user and assigns bounded role | Complete and audited | P0 |
| E2E-002 | E2E | Clinician opens patient and reviews timeline | Correct patient, data and source context | P0 |
| E2E-003 | E2E | Clinician reviews signal and records disposition | Persisted and traceable | P0 |
| E2E-004 | E2E | Import-to-timeline journey | Imported data appears once with lineage | P0 |
| OPS-001 | Recovery | Restore database backup | Data restored within agreed RPO/RTO | P0 |
| OPS-002 | Release | Rollback application/model version | Known good release restored | P0 |

## Evidence format

For each test store: test ID, requirement ID, environment, build/commit, fixture version, command or Playwright test name, timestamp, result, trace/screenshot/log path (redacted), defect ID and reviewer.
