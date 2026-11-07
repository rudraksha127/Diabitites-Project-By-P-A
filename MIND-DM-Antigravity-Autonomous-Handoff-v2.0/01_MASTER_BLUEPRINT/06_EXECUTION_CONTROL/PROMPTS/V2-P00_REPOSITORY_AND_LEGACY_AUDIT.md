# V2-P00 — Repository And Legacy Audit

**Phase:** Discovery  
**Execution mode:** one prompt only; stop at acceptance gate.  
**Prerequisites:** read the README, Master PRD, relevant technical/clinical documents, current decision register, and prior completion reports.

## Objective

Inspect repository, all available old P01–P20 artifacts and research assets. Do not implement product features. Record branch/status, file inventory, tech stack, tests, data/code artifacts and conflicts. Create a checksum-preserved snapshot before any migration. Classify every found artifact as RETAIN, ADAPT, REFERENCE, SUPERSEDED or UNKNOWN with evidence and map it to V2 prompts. Never delete anything in this prompt.

## Required outputs

Repository audit; architecture/repo baseline; legacy migration manifest; source SHA256 manifest; preservation snapshot; blockers and audit report.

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

No destructive action; all candidate deletions deferred for user approval; every classification cites actual file/evidence; unknown/unavailable materials explicitly listed.

**Stop condition:** After reporting, stop. Do not execute the next prompt until the project owner explicitly accepts this prompt.
