# API and Integration Contracts

**Status:** Contract-first outline. Exact schemas/versioning are completed in V2-P11 after repository and workflow audit.

## API principles

- REST/JSON is a reasonable initial option; select based on existing system and integration requirements.
- Version public interfaces (`/api/v1` or equivalent).
- Validate requests at the boundary; return structured errors.
- Use cursor pagination for large lists.
- Enforce organization, patient and role authorization on every request.
- Use idempotency keys for import and create operations where retry is possible.
- Maintain request correlation IDs; never log patient-sensitive payloads.
- Rate-limit authentication, upload, export and high-cost operations.
- Use explicit schema version for import and model inference contracts.

## Candidate resource groups

- `/auth/*`: login/session, MFA/verification and session revocation.
- `/organizations/*`: clinic configuration and memberships.
- `/users/*`: profile and authorized user administration.
- `/patients/*`: patient registry and search.
- `/patients/{id}/timeline`: source-aware longitudinal events.
- `/observations/*`: clinical measurements.
- `/medication-events/*`: medication ledger entries.
- `/imports/*`: upload, validation, mapping, status and error report.
- `/encounters/*`: visit context.
- `/review-queue/*`: reviewable signals and patient summaries.
- `/warnings/*`: warning event, status and history.
- `/clinical-reviews/*`: clinician disposition and note.
- `/model-status/*`: approved model metadata and service health (not raw training artifacts).
- `/audit/*`: privileged and compliance-authorized access.
- `/consents/*`: consent/authorization status according to deployment basis.

## Contract requirements

For each operation specify:
- actor and permission;
- organization scope;
- request and response JSON schema;
- validation rules;
- status/error codes;
- idempotency and retry semantics;
- audit event;
- data classification;
- rate limit;
- test cases;
- deprecation/version strategy.

## Integration sequence

1. Manual structured entry and CSV/XLSX import with preview and mapping validation.
2. Laboratory/report import only where source quality and user workflow warrant it.
3. Existing clinic system integration after customer discovery.
4. FHIR/ABDM adapter only when a partner or regulatory interoperability requirement is confirmed.

## FHIR/ABDM

FHIR R4-compatible contracts may be appropriate for Patient, Observation, MedicationRequest, MedicationStatement, MedicationAdministration, MedicationDispense, Encounter, Condition, Provenance and AuditEvent mappings. The mapping must preserve evidence distinctions. Do not flatten these distinct resources into a generic medication string. A guide's existence does not mean the product is certified or integrated with ABDM.

## Model inference contract

Minimum request context:
- patient pseudonymous ID;
- prediction time and availability cutoff;
- feature snapshot ID/version;
- model task, cohort and horizon;
- permitted clinical features only.

Minimum response:
- prediction ID;
- model version;
- task/population/horizon;
- estimated score/probability only if calibration supports that interpretation;
- calibrated uncertainty or qualified uncertainty state;
- data sufficiency and freshness;
- explanation summary and provenance pointers;
- abstention reason if applicable;
- generated timestamp.

The inference API must reject unknown schema versions, missing required fields and timestamps after cutoff. In initial release it runs in shadow mode and must not trigger autonomous clinical action.
