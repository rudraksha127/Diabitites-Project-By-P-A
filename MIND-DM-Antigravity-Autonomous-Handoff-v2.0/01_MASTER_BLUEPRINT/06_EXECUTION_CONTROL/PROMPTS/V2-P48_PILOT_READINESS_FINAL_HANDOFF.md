# V2-P48 — Pilot Readiness Final Handoff

**Phase:** Release  
**Execution mode:** one prompt only; stop at acceptance gate.  
**Prerequisites:** read the README, Master PRD, relevant technical/clinical documents, current decision register, and prior completion reports.

## Objective

Assemble final product and research handoff: docs, diagrams, source, prompts, test reports, evidence, model cards, deployment/ops docs, unresolved risks and version manifest. Conduct release readiness review and decide research demo/shadow/controlled pilot/production state.

## Required outputs

Portable ZIP; handoff guide; release readiness matrix; final architecture/ERD; user/admin guide; evidence index; go/no-go record.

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

No unverified feature described as complete; all exclusions and outstanding approvals explicit; production-ready only if every required gate passes.

**Stop condition:** After reporting, stop. Do not execute the next prompt until the project owner explicitly accepts this prompt.
