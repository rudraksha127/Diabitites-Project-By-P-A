# V2-P01 — Prior Art And Research Gap

**Phase:** Discovery  
**Execution mode:** one prompt only; stop at acceptance gate.  
**Prerequisites:** read the README, Master PRD, relevant technical/clinical documents, current decision register, and prior completion reports.

## Objective

Extend the recovered rapid scoping review into a reproducible prior-art search. Search longitudinal T2DM deterioration prediction, DARE and comparable EHR models, medication adherence/refill prediction, treatment-outcome prediction, irregular-time modelling, missingness, CGM completeness, calibration, warning burden and clinical evaluation. Screen primary sources and citation chains; do not claim exhaustive systematic review unless methodology meets that standard.

## Required outputs

Search protocol; deduplicated literature matrix; closest-model comparison; novelty register with confidence; evidence limitations; revised research questions.

## Required execution procedure

1. Inspect current repository state and relevant documentation before changing anything.
2. State the exact scope, assumptions, dependencies and files expected to change.
3. Make a brief implementation/research plan and identify safety or data risks.
4. Execute only this prompt. Preserve unrelated existing files and user work.
5. Run relevant checks/tests. Record exact commands and actual outcomes; distinguish PASS, FAIL and NOT RUN.
6. Update traceability, ADRs, risk register and relevant documentation.
7. Save evidence in the project evidence directory with PHI removed.
8. Produce the mandatory completion report described in `../MASTER_AI_ENGINEERING_INSTRUCTION.md`.

## Definition of Done

- [ ] Scope completed or each uncompleted item explicitly blocked with evidence.
- [ ] Deliverables exist at documented paths.
- [ ] Relevant tests/checks executed and results recorded.
- [ ] No unsupported clinical, market, research or engineering claim added.
- [ ] Security/privacy and medication-event semantics preserved.
- [ ] Documentation and requirement traceability updated.
- [ ] Risks, open decisions and follow-up dependencies updated.
- [ ] Completion report includes ACCEPT / ACCEPT WITH BLOCKERS / REJECT recommendation.
- [ ] No next prompt started.

## Acceptance gate

No unsupported novelty claim; compare population, outcome, time horizon, medication evidence, data, split, validation and metrics; mark full-text inaccessible records.

**Stop condition:** After reporting, stop. Do not execute the next prompt until the project owner explicitly accepts this prompt.
