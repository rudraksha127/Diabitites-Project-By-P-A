# MIND-DM — Product Blueprint & Execution Handoff

**Package:** MIND-DM Product Blueprint v1.0  
**Prepared:** 4 November 2026  
**Stage:** Discovery / research-to-product specification; implementation not yet authorised.

## Purpose
This is the starting handoff for taking MIND-DM from its research-proposal and partial research-code state toward a clinically responsible, commercially testable and production-engineerable product. It contains product strategy, market evidence, Master PRD, technical design, data/model protocol, diagrams, security and QA specifications, a master coding-agent instruction and a sequential prompt set.

**It is not evidence that the product is implemented, clinically validated, CDSCO-cleared, deployed or commercially adopted.**

## Recommended decision
**Conditional GO — validate workflow and data feasibility before committing to a clinical prediction product.**

Initial wedge: a clinician-first longitudinal diabetes-care intelligence layer for adult Type 2 Diabetes (T2DM) follow-up in India. The first usable product should reduce friction in consolidating glycaemic history, medication-event history, source provenance and follow-up context. Predictive outputs remain research/shadow-only until data feasibility, a frozen protocol, independent validation, clinical review and regulatory assessment are satisfied.

The main scientific hypothesis is to test whether a time-aware model jointly representing clinical trajectory, observation process, source/measurement reliability and timestamped medication events improves future glycaemic-deterioration prediction over strong baselines under realistic missingness, irregularity and noise. This is a hypothesis, not a proven novelty claim.

## Package map
- `00_EXECUTIVE_DECISION/`: product strategy, market/competitor research, decision register and release scope.
- `01_MASTER_PRD/`: Master PRD, roles/permissions, workflows and page/feature inventory.
- `02_CLINICAL_RESEARCH/`: research protocol, data feasibility, endpoints, clinical safety and sources.
- `03_TECHNICAL_DESIGN/`: architecture, canonical data model, API, security, AI/ML design and MLOps.
- `04_DIAGRAMS/`: 10 editable Mermaid diagrams and 1 PlantUML UML use-case diagram.
- `05_QA_VALIDATION/`: QA strategy, test catalogue and model/clinical release gates.
- `06_EXECUTION_CONTROL/`: master agent instruction and **49 individually scoped prompts** (`V2-P00` to `V2-P48`).
- `07_ROADMAP_GOVERNANCE/`: phases, risks and release checklist.
- `99_LEGACY_AND_SOURCE_ARCHIVE/`: recovered user-owned research assets, checksums and the old P01–P20 migration map.

## Start here
1. Extract this ZIP next to the actual MIND-DM repository, or copy the docs folder into a separate location accessible to your coding agent.
2. Read `06_EXECUTION_CONTROL/MASTER_AI_ENGINEERING_INSTRUCTION.md`.
3. Run `V2-P00_REPOSITORY_AND_LEGACY_AUDIT.md` from the actual repository root.
4. Do not begin product feature coding before `V2-P14_DOCUMENTATION_AND_SPECIFICATION_FREEZE.md` passes.
5. Execute one prompt at a time and require evidence and approval before the next.

The standalone starter prompt is `MIND_DM_START_HERE_MASTER_PROMPT.md` at the package root and is also supplied separately.

## Important repository limitation
The mounted workspace contained research documents, PDFs, LaTeX sources and two research source-kit ZIPs. **No complete MIND-DM application repository or full P01–P20 output directory was available.** Recovered materials are copied into the archive with a checksum manifest. `V2-P00` must inspect the real repository; this package does not pretend to contain application code or prompt outputs that were not present.

## Numbering
The earlier roadmap used `P01–P20` for research/data/model work through GRU. The new roadmap uses `V2-P00–V2-P48` (49 prompts) to avoid confusion. The remembered old sequence is mapped in `99_LEGACY_AND_SOURCE_ARCHIVE/LEGACY_P01_P20_MAP.md`.

## Evidence labels
- Confirmed source fact: supported by an identified file or public source.
- Product recommendation: proposed based on evidence and reasoning.
- Open decision: must be resolved by repository inspection, clinician input, customer discovery, data access or counsel.
- Conditional: proceed only when a stated gate is met.

Original source files outside this ZIP have not been modified or deleted. The source manifest contains byte sizes and SHA-256 hashes.
