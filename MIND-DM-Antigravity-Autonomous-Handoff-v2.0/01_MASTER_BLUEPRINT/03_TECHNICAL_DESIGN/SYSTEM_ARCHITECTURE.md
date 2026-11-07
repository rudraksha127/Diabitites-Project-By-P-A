# System Architecture — MIND-DM

**Status:** Reference architecture for discovery and review. Technology decisions remain ADR-driven and repository-dependent.

## Architecture principles

1. Start with the clinic workflow and intended use, not a preferred framework.
2. Keep research/model services separated from operational clinical-record workflows.
3. Separate raw source records, normalized clinical events, features and model outputs.
4. Preserve provenance, clinical time, record time and availability time.
5. Apply tenant/organization isolation if multiple clinics are onboarded; do not add tenant complexity prematurely if a single-site research pilot is the only deployment. Still design data ownership boundaries so future migration is safe.
6. Enforce authorization on the server/API and data-access layer.
7. Treat AI as a bounded service with versioning, monitoring and abstention.
8. Make observability, backups, audit and rollback part of the initial deployable foundation.

## Logical layers

### A. Presentation
- Clinician web app: patient search, pre-visit overview, timeline, medication event ledger, data-quality view, review queue and audit trail.
- Clinic administrator workspace: users, access, clinic configuration, imports and operational status.
- Optional patient contribution PWA: profile, report upload/manual entry, medication self-report and consent/preferences, only after workflow and privacy validation.
- Responsive and accessible; do not expose model internals to users without meaningful explanation.

### B. Application services
- Identity and session management.
- Organization/clinic and role authorization.
- Patient registry and record linkage.
- Clinical observations and laboratory result service.
- Medication event ledger.
- Import/validation service.
- Timeline and pre-visit summary service.
- Review/acknowledgement workflow.
- Alert/warning event service.
- Audit and consent service.
- Research/analytics access boundary.
- Model-inference gateway, initially shadow mode only.

### C. Data platform
- Relational system of record (PostgreSQL is a candidate, not mandated).
- Object storage for source documents/import files with encryption, retention and access controls.
- Immutable ingestion metadata and raw source artifact storage as permitted.
- Normalized canonical clinical event records.
- Model feature snapshots / reproducible training datasets stored with version metadata.
- Model registry and evaluation artifacts.
- Audit log store with tamper-resistance appropriate to deployment risk.

### D. AI/research services
- Separate reproducible Python research environment.
- Training/evaluation jobs isolated from production patient-serving APIs.
- Versioned dataset snapshots and data contracts.
- Baseline-first model pipeline.
- Inference service with strict model/data schema contract.
- Model card, intended population, horizon, limitations and validation evidence.
- Shadow mode, canary, approval and rollback controls.

### E. Platform operations
- Containerized application where useful.
- CI checks, signed/traceable build artifacts where feasible.
- Managed secret store or protected runtime secrets.
- Central logs, metrics, traces and security events.
- Encrypted backups, restore testing, recovery objectives and incident runbooks.
- Staging and production separated.
- Infrastructure-as-code when team maturity and hosting provider support it.

## Deployment topology options

**Option 1 — Single-site research deployment:** application + database + object storage + isolated model workspace. Best when one clinic/partner and limited pilot size are confirmed.

**Option 2 — Managed multi-clinic SaaS:** organization-aware application, stronger tenant isolation controls, per-tenant policy/configuration, central platform operations and documented data residency. Adopt only after buyer evidence.

**Option 3 — Institutional/private deployment:** deployment in a clinic/hospital-controlled environment where procurement, data residency or integration needs demand it.

Record a decision through ADRs after comparing cost, operator capability, availability, security, data residency and integration constraints.

## Main data flow

1. Authorized user or approved integration submits a record.
2. Ingestion service captures source, uploader/integration, received time and source identifier.
3. Validation checks schema, identifiers, units, timestamps and duplicate/collision candidates.
4. Raw source is preserved under governed access; invalid/uncertain data is quarantined, not silently discarded.
5. Canonical events are normalized and linked to a patient under reviewable identity rules.
6. Timeline service displays source-aware observations and medication events.
7. Research pipeline constructs a leakage-safe index-time snapshot.
8. In shadow mode, a model returns prediction, uncertainty, data sufficiency, model version and explanation metadata.
9. Policy layer decides whether the output is suppressed, qualified or eligible for clinician review.
10. Clinician review action is recorded independently of the model output.

## Boundaries and failure handling

- UI must not call training code directly.
- Production inference must not train/update itself.
- Patient data in production must not be silently exported into research datasets.
- Import failure must be visible and recoverable, with idempotency and import status.
- If model service is unavailable, the clinical record/timeline workflow must remain usable.
- If a model version is withdrawn, restore prior approved version or disable predictions.
- Do not generate alerts from incomplete or stale records unless the approved policy expressly allows a qualified warning.

## Architecture decisions still open

Database and time-series extension; framework; deployment model; auth provider; file storage; observability stack; FHIR adapter; background queue; model-serving framework; multi-tenancy. Resolve with ADRs and evidence, not habit.
