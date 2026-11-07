# V2-P03 — Intended Use Clinical Safety Regulatory

**Phase:** Discovery  
**Execution mode:** one prompt only; stop at acceptance gate.  
**Prerequisites:** read the README, Master PRD, relevant technical/clinical documents, current decision register, and prior completion reports.

## Objective

Review intended-use wording, users, model outputs and feature claims against India-first regulatory/clinical constraints. Assess CDSCO MDSW guidance, MDR 2017, DPDP phased commencement, ICMR ethics guidance, Telemedicine Practice Guidelines and relevant standards with qualified counsel/clinical experts. Create hazard analysis and research/clinical deployment boundaries.

## Required outputs

Intended-use statement v1; regulatory question log; hazard register; ethics/privacy prerequisites; claims matrix; release-boundary ADR.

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

No legal advice or final classification asserted; no wellness-label workaround; autonomous diagnosis/prescription/dose change/emergency triage remain excluded.

**Stop condition:** After reporting, stop. Do not execute the next prompt until the project owner explicitly accepts this prompt.
