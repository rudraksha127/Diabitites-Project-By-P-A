# MIND-DM Implementation Roadmap — 49 Controlled Prompts

**Prompt IDs:** V2-P00 to V2-P48. This is a new controlled sequence and does not overwrite legacy P01–P20.

| Phase | Prompt range | Focus | Exit gate |
|---|---|---|---|
| 0 | P00–P03 | Repository/legacy audit, prior art, customer discovery, intended-use safety | Evidence-based discovery decisions |
| 1 | P04–P14 | PRD, personas, workflows, UX, architecture, data model, API, security, QA and documentation freeze | Signed documentation baseline; no feature coding before freeze |
| 2 | P15–P23 | Dataset sourcing, ingestion, canonicalization, quality, cohort, labels and split freeze | Data feasibility and protocol freeze |
| 3 | P24–P35 | Baselines, model comparisons, calibration, robustness, explainability and validation | Research decision: proceed/revise/stop |
| 4 | P36–P43 | Application and workflow implementation; model shadow integration | End-to-end tested research platform |
| 5 | P44–P48 | Optional interoperability, hardening, browser QA, CI/CD, deployment and handoff | Restricted pilot/production readiness decision |

## Prompt execution rule

Only execute one prompt per agent turn. The agent must read the relevant Master PRD, TDD, decision register and previous completion report. It may not silently skip a dependency. Optional prompts (patient PWA, ABDM/FHIR, specific temporal architecture) can be skipped only with a written evidence-based decision record.

## Acceptance protocol

Each prompt produces:
- scoped code/document changes;
- tests and exact commands/results;
- evidence paths;
- updated traceability matrix;
- decision/risk changes;
- a standard completion report;
- explicit gate recommendation.

User/technical lead approval is required before moving to the next prompt. Any blocking issue stops progression.
