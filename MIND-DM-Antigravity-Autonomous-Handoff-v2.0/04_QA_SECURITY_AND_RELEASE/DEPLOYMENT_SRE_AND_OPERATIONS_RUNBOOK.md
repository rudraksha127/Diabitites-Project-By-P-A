# Deployment, SRE and Operations Runbook

## Environments

Maintain isolated local/dev, CI/test, staging and production environments. Staging uses synthetic or approved de-identified data only. Production patient data must not be copied to development or staging.

## Build and release pipeline

1. Reproducible build from pinned lockfiles and immutable commit.
2. Lint/type checks/unit/integration/contract tests.
3. SAST, SCA, secret scan, SBOM and container scan.
4. Database migration validation in ephemeral environment.
5. Playwright E2E and accessibility checks in staging.
6. Model/data checks if model artefacts are included.
7. Build signed/traceable artefacts where feasible.
8. Deploy to staging; smoke tests, health checks and telemetry verification.
9. Backup/snapshot and migration/rollback rehearsal.
10. Human authorization for production cutover when it involves paid cloud resources, production secrets, real patient data or clinical workflows.

## Infrastructure requirements (select according to ADR)

- Private database/network path; minimal exposed ports.
- Managed secrets and key management; no secrets in repository or image layers.
- TLS, secure headers, network egress restrictions and access logs.
- Autoscaling only when load evidence requires it; protect background queues.
- Encrypted backups, retention policy and periodic restore test.
- Health/readiness/liveness checks; dependency health visibility.
- Structured PHI-safe application logs, metrics and distributed traces.
- Security monitoring, vulnerability handling and incident notification playbook.

## Operational targets

Do not invent SLO, RPO or RTO. Derive them from clinic workflow, risk assessment, contract and pilot load. Record measured baselines before setting targets. Define availability, latency, import completion, data lag, backup age, restore time and incident response measures.

## Required runbooks

- deploy/release and rollback;
- database migration and recovery;
- backup/restore and disaster recovery;
- secret/key rotation;
- account compromise/security incident;
- suspected PHI exposure/breach assessment;
- failed/duplicate/late import reconciliation;
- data source/device integration outage;
- model rollback/disable/abstention;
- model drift and performance degradation;
- service degradation and maintenance communication.

## Production readiness

Software may be staged and technically deployable while clinical use remains blocked. Report these as separate statuses. The platform must have a feature flag and server-side hard gate that prevents unapproved risk outputs from being exposed. No model promotion can occur simply because CI is green.
