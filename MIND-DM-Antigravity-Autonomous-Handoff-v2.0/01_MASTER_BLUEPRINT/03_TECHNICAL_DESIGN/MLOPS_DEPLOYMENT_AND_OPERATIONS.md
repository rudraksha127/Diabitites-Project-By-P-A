# MLOps, Deployment and Production Operations

## Environments

- Local development: synthetic/de-identified fixtures only.
- Research: controlled access; immutable dataset snapshots; separate credentials.
- CI: synthetic fixtures; no production patient data.
- Staging: production-like configuration and access controls; synthetic or approved test data.
- Production: minimum necessary access, approved model versions and operational monitoring.

## Model lifecycle

1. Dataset snapshot and data contract frozen.
2. Experiment definition, code commit and environment pinned.
3. Train/validation/test separation materialized and versioned.
4. Training and evaluation reproducibly run.
5. Model card and evaluation report generated.
6. Clinical, statistical, security and product review.
7. Model artifact signed/hashed and registered.
8. Shadow-mode evaluation.
9. Explicit release approval and canary/controlled activation if authorized.
10. Monitor performance and data drift; rollback or disable if guardrail breached.

Production must never silently retrain or automatically promote a model.

## Model registry metadata

Model ID/version, task, intended population, outcome/horizon, training data snapshot, features/schema version, code commit, environment, metric report, calibration method, limitations, intended use, approval state, release date and rollback target.

## Monitoring

- Data freshness and schema failures.
- Missingness/observation density and feature distribution.
- Source mix and medication-event documentation quality.
- Input drift and out-of-range values.
- Inference latency, error rate and service availability.
- Prediction distribution, abstention rate and warning volume.
- Calibration/performance only when valid outcome labels become available.
- Subgroup and site differences where lawful and statistically meaningful.
- Security events and privileged access.

A drift statistic alone does not prove model performance degradation. Pair input monitoring with outcome/performance monitoring when labels mature.

## Deployment controls

- CI: unit, integration, schema, authorization, accessibility, static/security scans.
- CD: build immutable artifact; deploy to staging; smoke and acceptance tests; approval; production rollout.
- Canary/blue-green strategy according to infrastructure and rollback risk.
- Database migrations with expand/contract approach and tested rollback/restore plan.
- Feature flags for optional modules/model inference.
- Health checks, structured logs, metrics and traces.
- Secrets managed outside source control.
- SBOM/dependency inventory and patch process.

## Backup and recovery

Define RPO/RTO with customer/clinical partner. Encrypt backups, protect access, test restores regularly, document retention and off-site copies where appropriate. Backups are not proven until restore is tested.

## Operational runbooks

Incident response; data breach; wrong-patient linkage; import backlog; source outage; model rollback; database restore; identity-provider outage; suspected model drift; user offboarding; data export/deletion.

## Deployment decision

Do not choose a cloud provider before data residency, access controls, operational capability, cost, clinical partner IT constraints and regulatory review are understood. A deployment diagram and cost model must be produced for the selected hosting option.
