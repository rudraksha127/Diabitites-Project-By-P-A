# MIND-DM — Antigravity Autonomous Product Engineering Handoff v2.0

**Prepared:** 07 November 2026  
**Purpose:** Single handoff package for Google Antigravity to inspect the existing MIND-DM repository, preserve useful prior work, and drive the product through specification, engineering, AI research, testing, security, staging deployment and production-readiness evidence.

## The one thing to do

1. Extract this ZIP **inside the existing MIND-DM main repository folder**. The directory should look similar to:

```text
MIND-DM/                         <- existing repository root; open this in Antigravity
├── .git/
├── existing source code ...
└── MIND-DM-Antigravity-Autonomous-Handoff-v2.0/
    ├── ANTIGRAVITY_MASTER_PROMPT.md
    ├── README_START_HERE.md
    ├── 01_MASTER_BLUEPRINT/
    ├── 02_RESEARCH_LIBRARY/
    ├── 03_AUTONOMOUS_ENGINEERING_CONTROL/
    ├── 04_QA_SECURITY_AND_RELEASE/
    ├── 05_ANTIGRAVITY_WORKSPACE_CUSTOMIZATIONS/
    └── 06_TEMPLATES_AND_TRACKERS/
```

2. Open the **existing MIND-DM main repository root** in Antigravity, not only the handoff subfolder. Antigravity Projects define the folder/repository boundaries that agents can access. If the old code is in a separate repository/folder, add it to the same Antigravity Project as a separate folder.
3. Open `ANTIGRAVITY_MASTER_PROMPT.md`, copy its entire contents and submit it as the first agent instruction.
4. Let the agent merge the package's workspace `.agents/` skill/subagent definitions into the repository-root `.agents/` folder non-destructively (preserving any existing customizations). Then begin with `V2-P00` and autonomously proceed through the 49 numbered prompts when each internal gate passes. It must record checkpoints so it can resume after context or session limits.

## Product baseline

MIND-DM is a **clinician-first longitudinal diabetes-care intelligence platform**. The initial product focus is adults with Type 2 Diabetes Mellitus in routine outpatient follow-up, subject to actual data feasibility and customer/clinical discovery. Its first value is not a diagnostic chatbot; it is a source-traceable clinical timeline, medication-event ledger, data-quality visibility and clinician review workflow. AI prediction remains research/shadow-mode until independently validated and explicitly approved for the intended use.

## What is inside

- `01_MASTER_BLUEPRINT/`: previous 49-prompt product blueprint, Master PRD, role/permission matrix, workflows, architecture, data model/ERD, APIs, security, clinical research, QA, release gates and diagrams.
- `02_RESEARCH_LIBRARY/`: latest A4 research/product engineering dossier, research handbook, deep literature review, proposal, 2026–2046 dossier, IEEE/FUSE-CGM papers/source packages and recovered prompt/context files. Original research assets are retained; do not discard them just because newer summaries exist.
- `03_AUTONOMOUS_ENGINEERING_CONTROL/`: the autonomous orchestration protocol, engineering constitution, human-approval boundaries, milestone plan, stack decision policy, development standard, checkpoint/report templates and Antigravity custom skill.
- `04_QA_SECURITY_AND_RELEASE/`: test strategy, security controls, data/realtime integration, clinical/model safety, deployment/SRE, production-readiness and operational runbooks.
- `05_ANTIGRAVITY_WORKSPACE_CUSTOMIZATIONS/`: optional custom subagents and skill materials. The agent may use them when the installed Antigravity version supports them; it must have a single-agent fallback.
- `06_TEMPLATES_AND_TRACKERS/`: decisions, risks, requirements traceability, test evidence, model cards, release records and approval register templates.

## Important: what this package does NOT contain

- It does not contain the user's actual full application repository or all prior P01–P20 execution logs unless those files are found in the repository at runtime.
- It does not prove that public datasets have already been acquired, that models have been trained, or that clinical outcomes have been validated.
- It does not contain credentials, patient records, paid API keys, institution approvals, regulatory clearance or a clinic partnership.
- It cannot guarantee that Antigravity will complete a multi-month programme in one uninterrupted session. It is designed to resume from durable checkpoints and proceed autonomously as far as safe and technically possible.

## Safety and autonomy model

The user is authorising autonomous work for reversible engineering activities: repository inspection, documentation, code changes, local builds, synthetic test-data generation, unit/integration/E2E tests, security scans, accessibility checks, local Docker/dev environment, CI configuration, staging deployment preparation and evidence generation.

The agent must pause only the affected action—not the entire project—when a genuinely human-only approval is required: legal/ethics authorization for patient data, clinical sign-off, regulatory classification/approval, access to secrets or paid services, destructive deletion, external contractual commitments, production DNS/cloud spend or activation for real patients. It should continue independent work using synthetic data and staging, mark the dependency `BLOCKED-HUMAN`, and record exactly what approval is needed.

**Never select Antigravity's unrestricted/Turbo permission preset for this healthcare project.** Default or Auto with explicit Ask/Deny controls is safer. Do not paste secrets or PHI into prompts or agent chat.

## Authoritative rule

`03_AUTONOMOUS_ENGINEERING_CONTROL/AUTONOMOUS_EXECUTION_PROTOCOL.md` defines how the 49 prompts are to be run autonomously. It supersedes older prompt wording that says to stop after every prompt and wait for owner acceptance. The numbered prompt's scope and Definition of Done remain authoritative; the autonomous protocol changes only the orchestration and stop policy. The human-only safety gates remain mandatory.

## Start prompt

Use `ANTIGRAVITY_MASTER_PROMPT.md` and nothing else as the initial long-form prompt. The agent will discover the remaining package documents itself.
