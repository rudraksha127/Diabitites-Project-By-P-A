# Environment and Secret Configuration Guide

The agent should create/update `.env.example` with variable names, safe descriptions and non-secret placeholders only. Never include real secrets in the ZIP, Git or logs.

## Configuration groups

- Application: environment, base URL, allowed origins, log level, feature flags.
- Database: host/name/user and secret reference/secret variable; TLS and pool config.
- Authentication: signing/JWK secret reference, issuer/audience, session policy, email/SMS provider configuration.
- Storage: bucket/container, region, endpoint, encryption key reference, signed URL TTL.
- Observability: telemetry endpoint, service name, sampling policy, PHI redaction setting.
- ML: model registry URI, artifact store, model name/version, inference mode (`disabled|shadow|approved`), permitted cohort/population and endpoint version.
- Integrations: FHIR/ABDM/lab/device provider credentials via secret manager only; scopes and sandbox/production flags.
- Deployment: container registry, host/project, domain, DNS provider, region and secret references.

## Rules

- No default production credentials.
- No secrets committed or printed.
- Distinguish local, CI, staging and production values.
- Disable external telemetry by default in local test if it could receive PHI.
- Use synthetic seeded accounts and records.
- Test startup failure for missing required configuration with actionable safe messages.
- Rotate any accidentally exposed secret immediately and document the incident.
