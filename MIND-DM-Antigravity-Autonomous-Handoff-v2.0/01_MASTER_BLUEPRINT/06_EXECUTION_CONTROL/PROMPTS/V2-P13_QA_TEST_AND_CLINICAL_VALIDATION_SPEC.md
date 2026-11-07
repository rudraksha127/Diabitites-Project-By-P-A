# V2-P13 — Qa Test And Clinical Validation Spec

**Phase:** Specification  
**Execution mode:** one prompt only; stop at acceptance gate.  
**Prerequisites:** read the README, Master PRD, relevant technical/clinical documents, current decision register, and prior completion reports.

## Objective

Create requirements-based software QA and separate model/clinical evaluation protocol. Map every page/control and critical journey to unit/API/E2E, negative permission, accessibility, performance, security, recovery and evidence tests. Define clinical/model endpoints, calibration, alert burden, subgroup and external validation requirements.

## Required outputs

QA strategy; expanded test catalogue; traceability; Playwright plan; DevTools inspection plan; clinical model gates.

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

Synthetic software tests clearly separated from clinical validation; no test marked pass without execution evidence.

**Stop condition:** After reporting, stop. Do not execute the next prompt until the project owner explicitly accepts this prompt.
