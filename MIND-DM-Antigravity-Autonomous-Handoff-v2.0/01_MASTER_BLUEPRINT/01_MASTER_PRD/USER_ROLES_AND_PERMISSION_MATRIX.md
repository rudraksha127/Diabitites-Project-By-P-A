# User Roles & Permission Matrix

Proposed least-privilege intent; validate with customer discovery and security/legal review.

| Capability | Platform operator | Clinic owner/admin | RMP/clinician | Care coordinator | Research/data steward | Patient |
|---|---:|---:|---:|---:|---:|---:|
| Infrastructure | Restricted | No | No | No | No | No |
| Manage own-org users | No | Yes | Request only | No | No | No |
| View org patients | No by default | Admin scope | Assigned/authorised | Assigned/limited | Approved de-identified only | Own record |
| Create/import patient | No | Permissioned | Permissioned | Permissioned | No live DB | No |
| View timeline | Break-glass only | Need-based/audited | Yes | Bounded | Approved research data | Own subset |
| Correct clinical data | No | Controlled workflow | Clinical correction | Submit request | Research annotations | Submit request |
| Medication record | No | No clinical edit by default | Clinical authority | Prepare data per policy | Research labels only | Self-report own use |
| Clinical review note | No | No | Yes | Admin task only | No | No |
| Research model output | No | No | Only after approved release | No | Research workspace | No unless separately approved |
| Model deployment approval | No single-person action | No | Governance approver | No | Propose/review | No |
| Identifiable export | Restricted support | Policy-controlled | Need-based/audited | No by default | Approved/de-identified only | Own rights workflow |

## Mandatory controls
- Server-side RBAC/ABAC; no UI-only permissions.
- Organisation scope checked on every read/write/query/export.
- Patient assignment/care-team access is explicit.
- Break-glass support is time-limited, reason-coded, independently audited and reviewed.
- Research is separated from live identifiable data; removing names alone is not guaranteed de-identification.
- MFA for privileged accounts; no shared accounts.
- Role changes are audited and revoke stale sessions/rights.
- Patient access limited to their own record.
- Model inference and model approval permissions are separate from ordinary user rights.
