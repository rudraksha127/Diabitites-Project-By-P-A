# Page / Module / Feature and Control Inventory

Initial inventory; refine after repository inspection and discovery. Every page, control, API effect and permission must map to tests.

| Area | Page / subpage | Controls / behaviours | Test focus |
|---|---|---|---|
| Auth | Sign in | identifier, password, show/hide, submit, MFA | valid/invalid, lockout, rate, session |
| Auth | Password recovery | request, token, set password | no enumeration, expiry/reuse |
| Org | Organisation setup | details, invite, role assignment | owner-only, validation, invite expiry |
| Org | User management | list, search, status, role, revoke | RBAC, session revoke, audit |
| Patient | Patient list | search, filters, pagination, create/import | org isolation, empty/error |
| Patient | Patient profile | minimum demographics, ID, status, sources | field/access validation |
| Patient | Timeline | range, event filters, source, original/normalised view | order, units, missingness |
| Clinical | Observation entry | type, value, unit, event time, recorded time, source | validation, plausibility flag |
| Clinical | Import wizard | file, mapping, preview, row errors, confirm, rollback | malformed, duplicate, partial failure |
| Medication | Event ledger | type, medication, dose/frequency, dates, source | evidence distinction |
| Medication | Event detail | provenance, history, correction | audit and permission |
| Clinician | Dashboard | patient queue, trends, filters | count accuracy, scope, accessibility |
| Clinician | Review workspace | timeline, source, notes, status, follow-up | RMP-only actions, retry |
| Research | Dataset registry | dataset, licence, version, cohort, access | permissions and traceability |
| Research | Experiment registry | config, code hash, split, metrics | reproducibility/immutability |
| AI | Shadow prediction log | model, index, horizon, score, uncertainty, abstain | version, no leakage, no care action |
| AI | Model approval | review, approve, reject, rollback | separated approver, audit |
| Admin | Audit log | filter, export | integrity, PHI minimisation |
| Admin | Integration settings | mappings, FHIR status, credentials ref | secrets never displayed |
| Patient (optional) | Contribution portal | own data, upload, correction request | ownership/consent/upload security |

## Shared control requirements
Every button/icon/menu/filter/sort/pagination/date selector/tab/modal/chart drilldown/file upload/form control must have an accessible name and stable test locator; loading/disabled/error/success states; positive/negative validation tests; keyboard/focus behaviour; backend effect verification for mutations; permission-denied/cross-org tests; empty/large data/network failure/retry tests where applicable.
