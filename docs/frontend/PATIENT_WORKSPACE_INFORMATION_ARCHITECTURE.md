# Frontend Specification — Patient Workspace

**Page scope:** One selected patient, one consistent workspace, ten focused pages.
**Status:** Design target and implementation guide.

## Navigation

The selected patient context is preserved across all pages.

| Page | Proposed route suffix | Primary purpose |
|---|---|---|
| Overview | `/patients/:patientId/overview` | Glanceable health and risk summary |
| Health Timeline | `/patients/:patientId/health-timeline` | Longitudinal clinical events |
| Medication & Response | `/patients/:patientId/medication-response` | Medication evidence and observed response |
| Risk Prediction | `/patients/:patientId/risk-prediction` | Horizon, estimate, calibration and uncertainty |
| Early Warnings | `/patients/:patientId/early-warnings` | Timestamped signals and evidence |
| Data Quality | `/patients/:patientId/data-quality` | Completeness, gaps, signal quality and readiness |
| Complication Risk | `/patients/:patientId/complication-risk` | Validated organ-specific assessments, when supported |
| Care Plan | `/patients/:patientId/care-plan` | Clinician-reviewed tasks and follow-up |
| Clinical Data | `/patients/:patientId/clinical-data` | Structured evidence and baseline feature context |
| AI Insights | `/patients/:patientId/ai-insights` | Existing trajectory, quality and explainability context |

In the deployed tenant-scoped application, retain the tenant route boundary (for example `/:tenantSlug/patients/:patientId/...`). The suffixes above describe the patient workspace information architecture, not a replacement for tenant-scoped routing.

## 1. Overview

- Patient identity header and last-updated time.
- Latest HbA1c, glucose, medication snapshot and data status.
- Risk estimate only when supported by an eligible model and sufficient data.
- Glucose and HbA1c trends with separate units and appropriate time ranges.
- Key observed changes and recent warnings.
- Medication response summary with evidence qualification.
- Care gaps and next clinical review priorities.

## 2. Health Timeline

- Date-range filters: 6 months, 12 months, 24 months and all available.
- Glucose and CGM events.
- HbA1c and laboratory results.
- Medication start, stop and dose-change events.
- Visits, encounters and relevant clinical observations.
- Event provenance, source and original units.

## 3. Medication & Response

- Current regimen and historical medication events.
- Evidence tier: prescription, dispensing, administration, self-report or verified ingestion.
- Dose and regimen timeline.
- Adherence indicators only when evidence supports them.
- Before/after comparison around a medication event.
- Response summary with observation window and data sufficiency.
- Avoid causal language unless a causal design supports it.

## 4. Risk Prediction

- Target and prediction horizon.
- Risk estimate and category.
- Historical/predicted trajectory and interval.
- Calibration and model version.
- Contributing feature explanation.
- Data sufficiency, confidence and abstention reason.
- Explicit statement that a prediction is not a diagnosis.

## 5. Early Warnings

- Active, historical and resolved warnings.
- Generation timestamp and observation window.
- Triggering observations and baseline comparison.
- Severity, confidence and data quality.
- Clinician acknowledgement and disposition.
- Evidence drill-down.

## 6. Data Quality

- Completeness and missingness by variable.
- Timestamp gaps and sampling irregularity.
- Freshness and source reliability.
- Noise/outlier and unit consistency checks.
- Imputation/masking disclosure.
- Prediction-readiness and abstention reason.

## 7. Complication Risk

- Cardiovascular, kidney and retinal assessments only when the appropriate validated model and inputs are available.
- Outcome definition, horizon, source variables and last assessment.
- Data sufficiency and model limitations.
- Do not imply that all organ-specific models are implemented.

## 8. Care Plan

- Monitoring and follow-up checklist.
- Pending laboratory reviews.
- Clinician-approved tasks and review dates.
- Patient health journey.
- Completed, upcoming and overdue statuses.
- No autonomous medication or treatment changes.

## 9. Clinical Data

- Reuses the existing baseline feature and medication evidence components.
- Identifies fixture-backed values as **Demo data**; it does not imply a live EHR connection.
- A requested patient identifier without a loaded record must show an explicit unavailable state.

## 10. AI Insights

- Composes existing risk, trajectory, data-quality and TreeSHAP components only.
- States that information is observational clinical decision support, not a diagnosis or new inference.
- Keeps the visible demo-data label and persistent CDS disclaimer.

## Shared interaction and component rules

- Reuse patient header, time-range selector, source/provenance panel and status badges.
- Use consistent chart axes, units, tooltips and empty states.
- Support loading, error, no-data and insufficient-data states.
- Keep demo fixtures separate from API-backed patient data.
- Never present illustrative metrics as real patient results.
- Preserve keyboard navigation and accessible labels.
- Keep a persistent clinical decision-support disclaimer where required.

## Existing frontend starting points

- [App composition](../../frontend/src/App.tsx)
- [Route inventory](../../frontend/src/routes/routes.ts)
- [DiaRisk components](../../frontend/src/components/diarisk/)
- [Patient components](../../frontend/src/components/patient/)
- [Dashboard components](../../frontend/src/components/dashboard/)

Refactor incrementally; keep API types, authorization and regression tests intact.
