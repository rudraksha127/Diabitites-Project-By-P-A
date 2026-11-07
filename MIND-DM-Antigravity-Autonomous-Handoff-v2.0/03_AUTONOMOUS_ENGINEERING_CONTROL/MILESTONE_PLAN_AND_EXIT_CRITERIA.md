# MIND-DM — Milestones, Phases and Exit Criteria

This plan maps to the 49 V2 prompts in `01_MASTER_BLUEPRINT/06_EXECUTION_CONTROL/PROMPT_CATALOG.md`. Do not compress or skip gates merely to finish faster.

| Milestone | Prompt range | Objective | Exit evidence |
|---|---|---|---|
| M0 — Reality and legacy baseline | P00 | Inspect old repo, previous research, code/model artefacts, uncommitted work and dependencies | Baseline audit, checksum snapshot, migration manifest, test baseline, gap report |
| M1 — Product/research feasibility | P01–P03 | Prior art, user/customer workflow, intended use, clinical safety and regulation | Reproducible literature/prior-art matrix, customer discovery protocol/evidence, clinical-risk and regulatory assessment; no invented interviews |
| M2 — Specification freeze | P04–P14 | Product strategy, roles, workflows, UX, architecture, schema, API, security and tests | Approved-by-evidence Master PRD, ADRs, diagrams, permission matrix, threat model, acceptance tests and traceability |
| M3 — Data readiness | P15–P23 | Dataset registry, legal/technical acquisition, schema mapping, ingestion, units, data quality, cohort, outcomes and splits | Licensed data inventory, checksums, data cards, reproducible pipeline, cohort feasibility decision, endpoint and split lock |
| M4 — Research benchmark | P24–P30 | Clinical/statistical baselines, tree models, missingness baselines, recurrent/irregular models, medication fusion, tuning/ablation | Reproducible experiment reports, untouched test protocol, ablation evidence, negative-result documentation |
| M5 — Predictive reliability | P31–P35 | Calibration, uncertainty/abstention, robustness/shift/subgroups, explanations and external validation | Model cards, calibration and reliability reports, subgroup and robustness results, external-validation status, go/no-go research decision |
| M6 — Product foundation and identity | P36–P38 | App foundation, design system, identity, permissions, organisation boundaries, patient registry/timeline | Functional user journeys, server-side security tests, responsive/accessibility evidence and audited patient records on synthetic data |
| M7 — Medication and clinician workflows | P39–P42 | Medication ledger/imports, dashboard/review, follow-up/audit, optional patient PWA | Validated import pipeline, correct event semantics, clinician workflow E2E, role isolation, optional patient experience tested |
| M8 — Governed integration and hardening | P43–P45 | Shadow-mode model API, optional FHIR/ABDM adapter, security/privacy/reliability hardening | Shadow inference records, adapter contract tests, penetration/security scan reports, no unapproved clinical activation |
| M9 — Browser QA and deployment | P46–P47 | Full browser tests, CI/CD, staging, monitoring, backup, rollback and recovery | Playwright traces/screenshots, DevTools evidence where available, CI run, staging smoke test, restore drill, rollback rehearsal |
| M10 — Final handoff and readiness decision | P48 | Pilot readiness, evidence package and final operational handoff | Reproducible handoff, known-issues register, separate software/staging/clinical/regulatory statuses, explicit human approvals |

## Milestone dependency rules

- M2 specification freeze precedes substantial product feature coding.
- M3 data feasibility precedes model claims or advanced training.
- M4 baselines precede complex models.
- M5 predictive reliability precedes any clinician-facing risk output.
- M6–M9 may proceed using deterministic workflows and synthetic data even while real clinical data is blocked.
- M8 shadow mode is not clinical deployment.
- M10 may be `SOFTWARE_READY / CLINICAL_NOT_APPROVED` when legal/clinical gates are pending. Do not mislabel this as full clinical production readiness.

## Quality gate rule

A milestone passes only when its deliverables exist, automated tests are green, relevant review is recorded, traceability is updated and no unresolved critical/high defect remains without explicit owner/risk acceptance. A blocked human gate remains visible and cannot be waived by the agent.
