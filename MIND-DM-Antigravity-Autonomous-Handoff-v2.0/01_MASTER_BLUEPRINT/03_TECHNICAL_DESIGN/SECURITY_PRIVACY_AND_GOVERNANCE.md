# Security, Privacy and Governance Design

## Security objectives

Protect confidentiality, integrity and availability of clinical information; prevent cross-organization disclosure; preserve auditability; and constrain privileged access. Threat modelling must be based on actual deployment and data flows.

## Baseline controls

### Identity and access
- Use a maintained identity provider or framework with secure password hashing and supported MFA where appropriate.
- Secure session lifecycle: rotation, expiry, revocation, CSRF protections where applicable and secure cookies.
- Server-side RBAC/ABAC; never trust a client-selected role or organization ID.
- Least privilege and deny-by-default.
- Privileged actions require re-authentication or stronger controls as appropriate.
- Staff deprovisioning and access review process.

### Organization isolation
- Determine the organization from authenticated server-side membership.
- Enforce organization-scoped queries in service/data-access layers and database policies where available.
- Test IDOR/BOLA, cross-tenant list/detail/export, background jobs, file storage, caches and analytics.
- Use opaque identifiers; do not treat unpredictable IDs as authorization.
- Separate platform support access, with approval, reason, duration, audit and break-glass control.

### Data protection
- TLS in transit and encryption at rest.
- Managed secrets; no secrets in repository, images, logs or client bundles.
- Data minimization and purpose limitation.
- Separate production, staging and research data.
- Mask or synthesize data for demos/tests.
- Secure file upload validation, malware scanning where appropriate, private object storage and signed short-lived access.
- Retention/deletion/export workflows and documented backup retention.
- De-identification is not the same as anonymization; evaluate re-identification risk.

### Application and infrastructure
- Dependency and container scanning; SAST/secret scanning; software bill of materials where feasible.
- Input validation, output encoding, safe file parsing, SSRF/XXE/SQLi/XSS protections as applicable.
- Security headers, CORS policy, rate limits, abuse protection and safe error handling.
- Network segmentation and restricted administrative interfaces.
- Centralized security logs with sensitive fields removed.
- Backup encryption, least-privilege restore access and restore tests.

### Audit and accountability
Log actor, organization, action, resource class, result, timestamp, reason and correlation ID. Avoid duplicating clinical payloads in audit logs. Audit data access, export, edits, identity/role changes, import, consent, model release and clinical review actions.

## Privacy governance

Before data collection, document:
- data controller/processor roles;
- purpose and legal basis;
- notice and consent/authorization workflow as applicable;
- data categories and necessity;
- data subject rights and handling route;
- retention and deletion schedule;
- sharing and subprocessors;
- cross-border/data residency assessment;
- breach response;
- research vs care use boundary.

DPDP Rules 2025 have phased commencement; current dates, notifications and exemptions must be checked with counsel at implementation and before production. Do not assume all requirements commenced simultaneously.

## Threat model

Create a living STRIDE-style model covering:
- spoofing: account takeover, forged patient identity;
- tampering: clinical value, medication event or import alteration;
- repudiation: inability to prove who changed/reviewed;
- information disclosure: cross-clinic access, export, logs, object URLs;
- denial of service: login, imports, inference, large requests;
- elevation of privilege: role injection, support account abuse, broken object authorization.

Add healthcare-specific hazards: wrong-patient association, stale data, source confusion, algorithmic automation bias, unsafe inference output and model artifact poisoning.

## Required tests

- Authorization matrix positive and negative tests.
- Cross-organization isolation tests for every resource class.
- IDOR/BOLA and mass assignment.
- Session expiry/revocation and MFA flows.
- Upload, export, audit and retention.
- Secret/dependency/container scans.
- Backup restore and security incident tabletop.

Security acceptance requires documented threat model, controls, test evidence, open risks and named risk acceptance. Do not claim certification/compliance without independent evidence.
