# Security Testing and Assurance Playbook

## Reference frameworks

Use these as engineering references and map applicable controls; they do not by themselves establish regulatory compliance:

- OWASP Application Security Verification Standard (ASVS) 5.0.0 stable release: https://asvs.owasp.org/
- NIST Secure Software Development Framework (SSDF) SP 800-218 v1.1: https://csrc.nist.gov/pubs/sp/800/218/final
- OWASP API Security Top 10 (verify the current published edition at test time): https://owasp.org/www-project-api-security/
- IMDRF/FDA/Health Canada/MHRA Good Machine Learning Practice principles; FDA page with the January 2025 IMDRF principles: https://www.fda.gov/medical-devices/artificial-intelligence-enabled-medical-devices/good-machine-learning-practice-medical-device-development-guiding-principles

## Security control categories

1. Identity: safe password hashing, MFA for privileged accounts where supported, account recovery, session rotation/revocation, secure cookies, brute-force protection.
2. Authorization: server-side RBAC/ABAC, least privilege, deny-by-default, object-level checks, tenant/clinic boundaries, privilege escalation tests.
3. Data: encryption in transit/at rest, key rotation, secrets manager, data minimization, retention and deletion policy, secure backups.
4. Web/API: validation, output encoding, CSP, CSRF protection, SSRF defense, safe CORS, rate limits, pagination limits, safe error responses.
5. Files: file type/content validation, size quotas, safe storage, malware scanning where applicable, no public bucket, signed short-lived download URLs.
6. Audit: access, export, import, update, identity/permission changes, consent changes, model activation and clinical review; audit logs are access-controlled and tamper-evident where feasible.
7. Dependencies/supply chain: lockfiles, SCA, SBOM, provenance, signed artefacts where feasible, vulnerability triage, minimal base images.
8. Runtime: secure headers, network segmentation, private DB, non-root containers, no default passwords, environment isolation.
9. Observability: no PHI in logs/traces/metrics; correlation IDs; security event alerts.
10. Recovery: encrypted backup, restore tests, RPO/RTO targets, incident response, credential/key revocation and rollback.

## Minimum negative tests

- User from Clinic A cannot enumerate, read, update, export or infer Clinic B records.
- Coordinator cannot use clinician-only or admin-only functions.
- Revoked, expired or disabled accounts lose access.
- Direct API calls cannot bypass UI visibility rules.
- Upload cannot execute content or bypass file policy.
- Export cannot include unauthorized patients or hidden fields.
- Import duplicate/retry does not create duplicate clinical facts.
- Search/pagination cannot leak records via count, facets or timing without authorization.
- Model service cannot access raw PHI outside its approved purpose/scope.
- Browser tests, analytics and support logs contain no real patient data.

## Automated pipeline

Run appropriate SAST, dependency/SCA, secret scanning, container scanning, IaC scanning, DAST in staging, API fuzz/negative tests and accessibility tests. Pin scanner versions and record reports. Do not assert a scan is clean unless the command actually ran and its report was inspected.

## Release severity rule

No unresolved critical/high exploitable vulnerability in the release scope. Medium/low findings need owner, exploitability/context, compensating controls and due date. Risk acceptance is not the coding agent's unilateral authority for clinical/high-risk patient data.
