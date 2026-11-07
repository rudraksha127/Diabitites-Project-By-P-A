# Autonomous Execution Protocol

## 1. Purpose

This protocol adapts the 49-prompt V2 roadmap to the user's request for minimum-interruption, autonomous execution in Google Antigravity. It is an orchestration layer; it does not replace the prompt scopes, PRD, clinical safety rules or phase definitions.

## 2. Authority order

1. Applicable law, platform permissions, patient safety and approved clinical governance.
2. `MASTER_ENGINEERING_CONSTITUTION.md` and `HUMAN_APPROVAL_BOUNDARIES.md`.
3. Master PRD, clinical intended-use and safety document, security policy and current approved ADRs.
4. Current V2 prompt's objective, deliverables and Definition of Done.
5. This protocol's autonomous orchestration rule.

This protocol supersedes only legacy prompt instructions that require a human to type “Next” or explicitly accept every individual prompt. It does not permit skipping tests or human-only approvals.

## 3. State machine

```text
READY -> INSPECT -> PLAN -> EXECUTE -> VERIFY -> DOCUMENT -> GATE
                                                        |
                         PASS ---------------------------+--> NEXT PROMPT
                         FAIL ---------------------------+--> REPAIR -> VERIFY
                         BLOCKED-HUMAN -------------------+--> RECORD APPROVAL -> CONTINUE INDEPENDENT WORK
                         BLOCKED-TECH --------------------+--> INVESTIGATE -> SAFE ALTERNATIVE / REPORT
```

A task is complete only when evidence satisfies the current prompt's DoD. A compiler success alone is insufficient.

## 4. Prompt execution algorithm

For each V2 prompt, sequentially:

1. Read the prompt and referenced source docs.
2. Confirm dependency prompts/gates are satisfied.
3. Inspect repository and current Git status; identify conflicts or unrelated modifications.
4. Define the exact change set and risk.
5. Execute only the bounded scope. Use a dedicated branch/worktree for high-risk refactors where available.
6. Run all relevant tests and inspect outputs; fix agent-solvable failures.
7. Ask a second reviewer/subagent to challenge the change when available. Keep reviews read-only and independent.
8. Update traceability, ADR, risk register, docs and evidence index.
9. Record gate PASS/FAIL/BLOCKED-HUMAN/BLOCKED-TECH.
10. If PASS, automatically advance. If blocked by human approval, continue non-dependent tasks or safe synthetic/staging equivalents. If a dependency is genuinely blocking all remaining work, produce a precise handoff checkpoint.

## 5. Never wait for the user for routine engineering

Do not ask the user to choose trivial code style, folder names, test frameworks, component boundaries or fixable defects. Make a justified recommendation, record it as an ADR, and proceed. Do not ask “Should I continue?” after each prompt. Do not ask for already documented information again.

Use conservative defaults for ambiguous, reversible implementation decisions. For consequential product, clinical, legal, privacy, security, data licensing or cost decisions, record assumptions, choose a safe non-production route and continue unrelated tasks.

## 6. Human-only gates

The following cannot be self-approved by the coding agent:

- access to identifiable patient data, a clinical partner's systems or restricted research datasets;
- consent, ethics committee/IRB approval, waiver, data-use agreement or institutional authorization;
- clinician approval of clinical endpoints, risk thresholds, warning semantics or patient-facing medical copy;
- legal/regulatory classification or representation that CDSCO approval is not required;
- live clinical deployment or enabling outputs that may influence care;
- production DNS/domain transfer, paid hosting/API purchases, subscription/contract or irreversible spend;
- entering, rotating or disclosing production secrets or credentials;
- destructive deletion of old source files, backups, databases or patient data;
- external sharing/export of PHI or private institutional code/data;
- publication/submission statements claiming novelty, efficacy, clinical benefit or regulatory clearance.

When blocked, create an actionable approval card in `docs/execution/HUMAN_APPROVAL_REGISTER.md`: decision, why human authority is needed, exact artifact, options/recommendation, consequences, evidence, requested approver role and safe work that can continue.

## 7. Safe defaults

- Preserve legacy source and create snapshots before major migration.
- Use synthetic data, mock integrations and local/staging services in the absence of approval.
- Use fake secrets in `.env.example`, never real values.
- Do not expose services publicly without authentication and access policy.
- Do not let an unvalidated model send alerts or alter care.
- Do not run destructive shell commands or broad cleanup automatically.
- Use reversible migrations and backup before schema/data changes.
- Use the least privilege supported by Antigravity.

## 8. Context/session continuity

Before the agent ends a session, switches model/context, or hits token limits, it must write `PROJECT_STATE.md` and `WORK_LOG.md` with:

- last fully completed prompt and its evidence;
- current prompt and exact substep;
- dirty files and in-flight changes;
- current branch/commit;
- test commands already run and results;
- next eligible prompt;
- all blockers and human approvals;
- paths to logs, screenshots, traces and reports.

On resume, read these state files first. Do not duplicate completed changes or reset the repo.

## 9. Parallel agents

Use subagents only for independent work (e.g. competitor/prior-art review, static security review, accessibility audit, test design, dependency/license audit). Give each a bounded task, read-only access where possible, expected output and evidence requirements. Only the primary agent edits shared architecture and integrates changes. Avoid multiple writers in the same files. Use `/teamwork` only when available and appropriate; single-agent fallback is mandatory.

## 10. End-of-run behavior

At mission completion or a genuine hard blocker, produce a concise final report and a detailed `FINAL_HANDOFF_REPORT.md`. Never describe the product as production-ready if clinical/regulatory human gates remain. State separately:

- software completeness;
- security verification status;
- staging deployment status;
- production infrastructure status;
- clinical research validation status;
- regulatory/ethics status;
- approvals still required.
