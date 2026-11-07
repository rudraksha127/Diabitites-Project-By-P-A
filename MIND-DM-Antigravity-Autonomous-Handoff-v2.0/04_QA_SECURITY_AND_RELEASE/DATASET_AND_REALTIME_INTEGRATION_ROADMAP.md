# Dataset to Real-Time Integration Roadmap

## Stage 0 — Research data (current planning baseline)

Use only public datasets whose access rights and licenses are verified, or synthetic datasets for software tests. Do not claim any dataset is actually downloaded until files, checksums, data dictionary and access conditions are in the repository.

Existing research library discusses sources such as DiaTrend, ShanghaiT2DM, OhioT1DM, UCI Diabetes 130-US Hospitals and MIMIC-IV. They serve different populations/tasks and are not interchangeable. Verify the authoritative dataset page, release/version, sample population, variable coverage, time granularity, outcomes, license, access application and whether medication history plus longitudinal glycaemic outcomes exist. Do not use a CGM dataset to claim outpatient T2DM medication-response validation if the necessary treatment/outcome data are absent.

## Stage 1 — Canonical internal event model

- Keep immutable raw source payload/file reference and checksum.
- Create normalized event records with source, unit, valid time, recorded time, received time, availability time, quality status and lineage.
- Separate medication event types: medication order/prescription, administration, dispense/refill, patient self-report and verified ingestion evidence.
- Separate clinical measurements from device metadata and derived aggregates.
- Track observation masks, elapsed time since last observation and data sufficiency.
- Preserve original values; normalized values are additional fields with conversion provenance.

## Stage 2 — Manual and file-based clinic intake

Start with secure structured entry and validated CSV/XLSX import, preview, error report, duplicate resolution and transactional commit. Avoid scraping EHR portals. Do not auto-merge patients. Keep an immutable import batch and reconciliation log.

## Stage 3 — Controlled integration pilot

With an authorized partner, map data-use purpose, patient consent/legal basis, data minimization, security, retention, identity matching, interface, incident handling and clinical oversight. Use a test tenant and synthetic/approved de-identified data before production.

## Stage 4 — Standards adapters

Evaluate HL7 FHIR resources (e.g., Patient, Observation, MedicationRequest, MedicationStatement, MedicationAdministration, MedicationDispense, Encounter, Provenance, AuditEvent, Consent) as adapter-level mappings, not as a substitute for internal domain design. HL7 FHIR R5 is a published specification; verify the partner's supported release/profile and the current ABDM implementation guide before integration: https://hl7.org/fhir/

ABDM/ABHA integration is optional and needs current official API, sandbox, consent, security and partner approval. Never invent a FHIR profile or send real patient data in a test.

## Stage 5 — Near-real-time data

Only after a live partner/device integration is approved:
- ingest events through authenticated, signed or mutually authenticated APIs as supported;
- validate source/device identity, timestamp, unit, duplicate/replay and late-arrival handling;
- use idempotency keys, retries, dead-letter queues and reconciliation;
- preserve event time vs arrival time;
- alert on pipeline lag, source silence, failed imports and quality anomalies;
- monitor schema/firmware/API drift;
- maintain per-source consent and revocation handling.

## Stage 6 — Model integration

The first online model deployment must be shadow mode. Persist model version, input snapshot/version, prediction time/index time, horizon, output, calibration, uncertainty, data sufficiency and outcome linkage. No clinical alert or action until validated and approved.

## Data-use rules

No access-control bypass, credential sharing, unapproved scraping, hidden redistribution, or uploading patient data to third-party AI services. Dataset license and provenance are part of the model card and release artefact.
