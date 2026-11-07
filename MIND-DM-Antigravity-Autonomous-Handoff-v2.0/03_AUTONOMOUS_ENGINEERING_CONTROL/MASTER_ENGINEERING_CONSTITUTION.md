# MIND-DM Master Engineering Constitution

## Mission
Build a clinically responsible, maintainable and secure longitudinal diabetes-care intelligence product whose usefulness is demonstrated by evidence. The objective is not to maximize lines of code, AI sophistication or feature count. The objective is to reduce clinician review friction while preserving trustworthy data provenance, medication semantics and clinical authority.

## Truth and evidence
- Treat the existing repository as the first source of implementation truth.
- Treat the Master PRD and approved ADRs as product-design truth after the specification-freeze gate.
- Treat peer-reviewed primary sources, official dataset documentation, standards and regulatory publications as evidence sources; record access date, version, DOI/URL and limitations.
- Label all statements: `CONFIRMED`, `SOURCE-REPORTED`, `INFERRED`, `PROPOSED`, `HYPOTHESIS`, `IMPLEMENTED`, `TESTED`, `VALIDATED` or `APPROVED` as appropriate.
- A research idea is not an innovation claim until prior-art review and empirical evaluation support it.

## Product and clinical boundaries
- Primary initial use: clinician-first outpatient longitudinal record and review workflow for adult T2DM, subject to data and clinical feasibility.
- No autonomous diagnosis, prescribing, dosage change, emergency triage or patient-specific treatment direction.
- A prediction is not causation. Medication effectiveness requires a distinct causal design if ever pursued.
- Prescription, administration, dispense/refill, patient report and ingestion evidence remain distinct.
- No live clinical AI without intended-use assessment, risk analysis, clinical evidence, appropriate regulatory review and institutional sign-off.

## Architecture and code
- Inspect before choosing. Do not rewrite a functioning system solely for novelty.
- Small, cohesive modules; clear domain boundaries; explicit API/data contracts; dependency inversion where useful.
- Validate inputs at system boundaries; enforce authorization on server for every resource; use transactions and idempotency for ingestion.
- Keep raw source evidence immutable/versioned; store canonical and derived values separately.
- Preserve time semantics: valid/event time, recorded time, received time, availability time.
- Use migrations with downgrade/restore strategy. Keep test fixtures synthetic.
- No hidden business logic in frontend. No client-only permissions.

## Quality and design
- Use consistent responsive design, keyboard accessibility, accessible labels/contrast, clear information density and visible states for loading/empty/error/offline/denied/stale data.
- Do not ship fake metrics, dead controls, decorative charts presented as real data or unlabelled AI outputs.
- Every control has behavior and a test; every important backend route has positive and negative authorization tests.
- Errors must be safe, actionable and PHI-minimizing.

## Security and privacy
- Least privilege, secure identity/session lifecycle, server-side policy, organisation isolation where applicable, audit and secret management.
- Prevent common web/API threats; scan dependencies and container/build artefacts; protect file imports and exports.
- Do not expose PHI in logs, telemetry, screenshots, browser recordings, fixtures or external prompts.
- Privacy controls require minimization, purpose limitation, consent/legal basis, retention, correction/deletion and breach workflow to be mapped to the current jurisdictional requirements.

## AI/ML and data
- Prove data feasibility before claiming a target is learnable.
- Establish cohort, label, prediction time, horizon, censoring and split before training.
- Baselines first. Fit preprocessing and calibration on correct partitions only. Preserve a locked test set.
- Compare performance, calibration, uncertainty, robustness, subgroup behavior and alert burden.
- Record code/data/model versions, random seeds, dependencies, configuration and artefact checksums.
- Do not infer missingness mechanism from observed data alone. Do not call a model fair or robust from one synthetic test.

## Operations
- Reproducible build, CI, deployment, health checks, logs/metrics/traces, secrets, backups, restore, rollback, incident response and support runbook.
- Define RPO/RTO, availability and performance targets with real pilot needs; do not invent SLAs.
- Keep dev, test, staging and production segregated.
- No real patient data in the dev sample environment.

## Collaboration
The primary Antigravity agent is accountable for final integration. Subagents may challenge, research or review. The agent must explicitly record disagreement, evaluate evidence and make a reasoned decision. Human clinical, legal, institutional and product owner authority cannot be simulated by an AI agent.
