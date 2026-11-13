# MIND-DM Diagrams

This folder is the visual index for the system. It links quick-rendering Mermaid diagrams and editable PlantUML source while preserving the detailed workflow specifications already maintained in `docs/workflows/`.

| Diagram | Purpose | Source |
|---|---|---|
| System context | Actors, frontend, backend, data and model boundaries | [01_SYSTEM_CONTEXT.md](01_SYSTEM_CONTEXT.md) |
| End-to-end workflow | Research stages from dataset selection to clinical review | [02_END_TO_END_RESEARCH_WORKFLOW.md](02_END_TO_END_RESEARCH_WORKFLOW.md) |
| Use cases | Human actors and system responsibilities | [03_CLINICAL_USE_CASES.puml](03_CLINICAL_USE_CASES.puml) |
| Patient review sequence | UI/API/data/inference interactions and abstention | [04_PATIENT_REVIEW_SEQUENCE.md](04_PATIENT_REVIEW_SEQUENCE.md) |
| Longitudinal ERD | Core patient, observation, medication and audit entities | [05_LONGITUDINAL_DATA_MODEL.md](05_LONGITUDINAL_DATA_MODEL.md) |

## Existing authoritative diagram sets

- [11 workflow use cases](../workflows/V2-P06_USE_CASE_CATALOG.md)
- [BPMN/activity diagrams](../workflows/V2-P06_BPMN_ACTIVITY_DIAGRAMS.md)
- [Sequence diagrams](../workflows/V2-P06_SEQUENCE_DIAGRAMS.md)
- [State machines](../workflows/V2-P06_STATE_MACHINES.md)
- [Existing master blueprint diagrams](../../MIND-DM-Antigravity-Autonomous-Handoff-v2.0/01_MASTER_BLUEPRINT/04_DIAGRAMS/)

## Rendering

GitHub renders Mermaid code blocks inside Markdown files. PlantUML `.puml` files are editable source files and can be rendered using a PlantUML-compatible tool or CI job. Do not treat a source diagram as proof that the depicted workflow has been implemented.
