# MIND-DM Documentation Hub

Welcome to the documentation library. Use this page as the starting point instead of searching through every file.

## Start here

| I want to... | Read |
|---|---|
| Understand the project | [Repository README](../README.md) |
| Understand the five research objectives | [Research objective traceability](RESEARCH_OBJECTIVE_TRACEABILITY.md) |
| Understand where code belongs | [Repository navigation](architecture/REPOSITORY_NAVIGATION.md) |
| See how the research pipeline works | [End-to-end workflow](diagrams/02_END_TO_END_RESEARCH_WORKFLOW.md) |
| Understand the application pages | [Patient workspace information architecture](frontend/PATIENT_WORKSPACE_INFORMATION_ARCHITECTURE.md) |
| Understand the `/workflow` page | [Workflow page specification](frontend/WORKFLOW_PAGE_SPEC.md) |

## Documentation map

| Folder | Contents |
|---|---|
| [research/](research/) | Research questions, scope, prior work and experimental boundaries |
| [architecture/](architecture/) | System architecture, repository structure, technical decisions and data contracts |
| [diagrams/](diagrams/) | System context, workflows, use cases, sequence diagrams and ERD |
| [workflows/](workflows/) | Authoritative workflow catalogue, BPMN/activity diagrams, sequence diagrams and state machines |
| [ui/](ui/) | Sitemap, page inventory, interaction and design specifications |
| [frontend/](frontend/) | Page-level frontend specifications and implementation guidance |
| [datasets/](datasets/) | Dataset registry, access, licensing, feasibility and data dictionaries |
| [models/](models/) | Model architecture and experiment-specific technical documents |
| [model_cards/](model_cards/) | Model purpose, validation, intended use and limitations |
| [api/](api/) | API contracts and endpoint specifications |
| [data_model/](data_model/) and [data_architecture/](data_architecture/) | Canonical entities, relationships, provenance and longitudinal schemas |
| [security/](security/) and [regulatory/](regulatory/) | Security, privacy, clinical intended-use and governance documents |
| [qa/](qa/) | Test strategy, verification and validation specifications |
| [adr/](adr/) | Architecture Decision Records |
| [execution/](execution/) and [handoff/](handoff/) | Delivery records, audit notes and project handoffs |
| [deployment/](deployment/) | Vercel/Render deployment boundary, repository migration and service-root audit |\n| [reports/](../reports/) | Generated project and research reports |

## Documentation rules

1. Link to an authoritative document rather than copying the same specification into multiple folders.
2. Mark proposed capabilities as **Planned** or **Design target**; do not label them implemented without code and test evidence.
3. Keep experiment results attached to their dataset, split protocol, model version and evaluation report.
4. Update relevant diagrams when an API, workflow, data contract or user journey changes.
5. Do not put identifiable patient data, credentials or private datasets in documentation or screenshots.

## Diagram standards

- Mermaid `.md` documents are used for GitHub-rendered flowcharts, sequence diagrams and ER diagrams.
- PlantUML `.puml` files are retained as editable UML source.
- Detailed specifications in [workflows/](workflows/) remain authoritative for business rules and acceptance criteria.
