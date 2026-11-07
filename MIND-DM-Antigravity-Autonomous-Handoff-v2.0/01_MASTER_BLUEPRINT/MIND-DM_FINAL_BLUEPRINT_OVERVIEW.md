# MIND-DM — Final Product Blueprint Overview

**Version 1.0 | 4 November 2026 | Conditional GO**

## Final product direction
MIND-DM should start as a clinician-first longitudinal diabetes-care intelligence layer for adult Type 2 Diabetes follow-up in India. Its first value is a reliable source-aware patient timeline, a medication-event ledger that preserves evidence type, data-quality/sufficiency context and a practical clinician review workflow. This workflow must earn adoption before predictive AI becomes part of clinical decisions.

## Product positioning
Not another consumer glucose tracker. Not an AI doctor. Not a diabetes reversal/coaching programme. Not a CGM hardware business. Not an EMR replacement.

**Proposed wedge:** consolidate what changed between visits—glycaemic trends, documented medication events, evidence of adherence (where available), clinical context, data gaps and source provenance—so clinicians can review a patient more efficiently.

## Initial buyer and users
- Buyers to validate: independent/mid-sized diabetology/endocrinology clinics and hospital diabetes departments.
- Daily users: RMP/clinicians, bounded-scope care coordinators and clinic administrators.
- Optional patient contribution/viewing only after validation.
- Research/data steward in a segregated research workflow.

## AI strategy
- Track B is primary: adult T2DM longitudinal deterioration prediction, only if medication-event/outcome/follow-up data are available.
- Track A is separate R&D: CGM high-frequency time-series analysis, with distinct populations/outcomes/splits.
- Candidate model hypothesis: clinical trajectory + observation process + reliability/provenance + time-stamped medication event stream + uncertainty/abstention.
- Establish strong statistical and boosting baselines before complex temporal models.
- The candidate method earns deployment only through reproducible incremental value and external/temporal validation.
- No autonomous diagnosis, prescription, medication change, counselling or emergency monitoring.

## Key commercial/technical blocker
No publicly verified dataset in the recovered research has been shown to contain all required adult T2DM outpatient medication events, repeated glycaemic outcomes and adequate longitudinal follow-up. A lawful clinical data partner is the central dependency for the intended research question. If it cannot be obtained, narrow the research question or stop that AI workstream.

## Roadmap
49 prompts, V2-P00 to V2-P48:
- P00–P03: repository/legacy audit, prior art, customer discovery, intended-use/safety.
- P04–P14: Master PRD, workflows, roles, UX, architecture, data model, API, security, QA and spec freeze.
- P15–P23: data rights/acquisition, ingestion, quality, cohort, labels and leakage-safe split freeze.
- P24–P35: baselines, temporal/medication-aware models, evaluation, calibration, robustness, explainability and validation.
- P36–P43: application, authorization, patient timeline, medication ledger, clinician review and shadow model integration.
- P44–P48: optional FHIR/ABDM, security hardening, Playwright/DevTools, CI/CD/operations and handoff.

## Start
Run V2-P00 only against the actual repository. Preserve the prior P01–P20 snapshot and all recovered source files. No feature implementation until V2-P14 specification freeze. See the ZIP for the full PRD, technical design, diagrams, test specifications and all individual prompts.

## What is not claimed
No product-market fit, willingness-to-pay, clinical benefit, model superiority, novelty, independent validation, regulatory clearance, deployment or complete old prompt history is claimed.
