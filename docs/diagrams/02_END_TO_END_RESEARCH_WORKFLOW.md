# End-to-End Research Workflow

The workflow connects the five research objectives to the patient workspace. Stages are a research lifecycle; the presence of a stage here does not mean every model or page is already deployed.

```mermaid
flowchart TD
  A["01 · Dataset discovery and feasibility"] --> B["02 · Data ingestion and validation"]
  B --> C["03 · Preprocessing and data quality"]
  C --> D["04 · Longitudinal patient representation"]
  D --> E["05 · Medication and clinical feature engineering"]
  E --> F["06 · Medication response pattern analysis"]
  F --> G["07 · Baseline and candidate model development"]
  G --> H["08 · Temporal validation and model comparison"]
  H --> I["09 · Calibration, explainability and uncertainty"]
  I --> J["10 · Risk estimates and warning generation"]
  J --> K["11 · Clinician review and patient workspace"]
  K --> L["12 · Audit, feedback and monitoring"]
  L -. "Evidence-driven iteration" .-> B
  L -. "Model improvement after review" .-> G

  O1["O1 · Medication + longitudinal health"] -.-> D
  O1 -.-> E
  O2["O2 · Irregular/noisy data"] -.-> C
  O3["O3 · Medication response"] -.-> F
  O4["O4 · Short-term risk escalation"] -.-> G
  O4 -.-> J
  O5["O5 · Digital decision awareness"] -.-> K
```

## Stage contract

Every stage shown on the `/workflow` page should expose:

| Field | Meaning |
|---|---|
| Input | Which data, artifacts or prior-stage output enters the stage |
| Processing | What transformation, analysis or model operation occurs |
| Output | What artifact or evidence is produced |
| Validation | Which tests, metrics or review rules check the output |
| Status | Planned, implemented, tested, evaluated or blocked |
| Traceability | Links to source code, configuration, tests and reports |

## Suggested UI interaction

- The page begins with an 11–12 step overview timeline.
- Selecting a stage opens its detail panel.
- Each stage links to the corresponding GitHub source and documentation.
- Dataset cards distinguish candidate, accessible, acquired and actually used datasets.
- Model cards distinguish implemented, evaluated, shadow-only and planned models.
- Experiment results always show the dataset, cohort, split protocol, model version and evaluation date.

## Detailed workflow sources

- [Research objective traceability](../RESEARCH_OBJECTIVE_TRACEABILITY.md)
- [Use-case catalogue](../workflows/V2-P06_USE_CASE_CATALOG.md)
- [BPMN/activity diagrams](../workflows/V2-P06_BPMN_ACTIVITY_DIAGRAMS.md)
