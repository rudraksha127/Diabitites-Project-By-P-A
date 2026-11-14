# Frontend Specification — Research Workflow Page

**Proposed route:** `/workflow`  
**Page type:** Project-level, read-only research explainer  
**Status:** Design target; register and implement the route before marking it live.

## Purpose

Explain the end-to-end research journey in a way that a new student, evaluator or collaborator can follow without reading the whole repository.

## Page layout

1. Hero: “How MIND-DM Works — From Clinical Data to Intelligent Risk Monitoring”.
2. Compact end-to-end stage rail.
3. Five research objective cards.
4. Dataset registry: candidates, access status, population and objective fit.
5. Data preparation stages.
6. Medication and longitudinal representation.
7. Model families and experiment status.
8. Evaluation, calibration, explainability and uncertainty.
9. Risk outputs and clinician-review boundary.
10. Evidence panel linking every stage to code, tests and reports.

## Stage detail contract

Each stage card must expose:

- Stage number and title.
- Research objectives supported.
- Inputs and required data contracts.
- Processing steps.
- Outputs and generated artifacts.
- Validation tests and evaluation metrics.
- Status: Planned, Implemented, Tested, Evaluated, Blocked or Archived.
- Source-code, configuration, test and report links.

## Data and research honesty

- A dataset is not “used” merely because it appears in a registry.
- A model is not “evaluated” merely because a source file exists.
- Display metrics only with the dataset/cohort, split, target, horizon, model version and evaluation date.
- Clearly label synthetic or illustrative results.
- Do not show a percentage-complete badge unless it is derived from a maintained, auditable stage registry.

## Interaction

- Selecting a stage opens a side panel or detail route.
- Dataset/model cards open their relevant documentation.
- Timeline filters change the stage view without losing the page's context.
- The page should work on desktop and mobile.
- Mermaid diagrams may be rendered as static documentation previews or converted to app-native diagram components.

## Current application integration

The current route inventory is in [frontend/src/routes/routes.ts](../../frontend/src/routes/routes.ts). The proposed `/workflow` route must be added deliberately with an explicit access policy. Do not bypass the existing tenant and role authorization model.
