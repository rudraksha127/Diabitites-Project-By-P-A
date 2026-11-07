# Canonical Data Model and ERD

**Status:** Conceptual model. Validate against partner schemas and jurisdictional requirements before migration/schema freeze.

## Core entities

- `Organization`: clinic/hospital boundary and legal data controller/processor context.
- `User`: authenticated identity; no clinical role claims trusted from browser.
- `Membership`: user-to-organization membership and role/permission assignment.
- `Patient`: pseudonymous or identifiable record according to deployment authorization.
- `PatientIdentifier`: source-scoped identifiers, with controlled mapping and deduplication review.
- `ConsentRecord`: purpose, scope, notice version, status and timestamps.
- `SourceSystem`: clinic CMS, lab, patient input, device or manual import.
- `ImportJob`: file/API batch, validation status, counts, errors and idempotency key.
- `SourceArtifact`: original report/import document and secure object pointer.
- `ClinicalEvent`: canonical temporal event with event/record/availability timestamps, source, unit and provenance.
- `Observation`: typed measurement and value, e.g. HbA1c, glucose, BP, BMI.
- `MedicationEvent`: typed medication order/start/change/stop/administer/dispense/refill/self-report events.
- `AdherenceEvidence`: evidence type, response, source and confidence semantics; not inferred ingestion.
- `Encounter`: visit/follow-up context.
- `Condition`: relevant coded diagnosis/history where authorized.
- `ModelVersion`: model artifact/version, task, population, horizon, validation state.
- `PredictionRun`: patient/time snapshot, data cutoff, model version, output and uncertainty.
- `WarningEvent`: generated review signal, policy version, deduplication/cooldown metadata.
- `ClinicalReview`: human acknowledgement, disposition, note, reviewer and timestamp.
- `AuditEvent`: actor, action, resource, organization, outcome, timestamp and trace correlation.
- `ResearchDatasetSnapshot`: governed cohort/snapshot lineage, purpose, query version and access approval.

## Required time semantics

Every event should distinguish:
- `effective_at` / event time: when the clinical event occurred or is intended to apply.
- `recorded_at`: when it was entered into the source system.
- `received_at`: when MIND-DM received it.
- `available_at`: when it became available to the prediction process.
- `valid_from` / `valid_to`: interval semantics where appropriate.

Do not use one generic timestamp field for all time semantics.

## Medication evidence taxonomy

Keep separate event types for:
- prescription/order;
- regimen start;
- dose/frequency change;
- discontinuation;
- administration (only where actually captured);
- pharmacy dispense/refill;
- patient-reported use or missed dose;
- validated adherence instrument.

Each event must store source, status, confidence and medication coding as available. Never derive ingestion from prescription or dispensing.

## Clinical observation semantics

Store value, unit, standardized code if available, reference range if source-provided, measurement time, device/source, fasting/postprandial context where relevant, specimen/context, quality flags and original raw value. Do not overwrite original raw values when normalizing units.

## Multi-organization isolation

Include `organization_id` on organization-owned resources where appropriate. Every read/write query must be scoped server-side. Cross-organization patient identity linking must be an explicit, governed feature—not inferred from matching names or phone numbers.

## Data minimization

Only collect fields justified by the defined workflow and approved research protocol. Avoid collecting lifestyle, demographics or identifiers just because a future model might use them.

## Constraints and integrity

- UUIDs or equivalent non-guessable primary identifiers.
- Foreign-key and uniqueness constraints.
- Source-scoped external identifiers.
- Idempotent import keys.
- Explicit duplicate candidates and merge audit.
- Soft deletion/retention semantics under governance; hard deletion workflow where legally required.
- Immutable audit events.
- No PHI in application logs, analytics or model error traces.
