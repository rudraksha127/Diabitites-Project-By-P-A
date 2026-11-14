# Objective 04: Risk Prediction

## What this objective does

It converts a **calibrated** risk probability into an actionable warning tier —
but only after checking that the patient's longitudinal record is good enough to
score at all. When it is not, the objective abstains explicitly instead of
producing a number nobody should trust.

## What problem it solves

A model that always returns a probability will happily score a patient with one
visit and an 18-month-old lab. That is how unsafe decision support behaves. This
objective enforces the data-sufficiency gate (BR-CDS-003) before any tier is shown,
and it keeps the clinical thresholds, rationale and disclaimers in one shared place
rather than redefining them per objective.

## What input it receives

- `patient_id`
- `calibrated_risk_probability` in `[0, 1]` (produced upstream by the trained,
  calibrated model pipeline — this module does not train or load a model)
- record depth: `visit_count`, `observation_span_days`, `recency_days`
- availability flags: `has_baseline_hba1c`, `has_glucose`

## What processing happens

1. Validate the probability is inside `[0, 1]`.
2. Run the shared `DataSufficiencyEngine` against the record depth.
3. **If insufficient** — return an abstention with the rejecting reason and the
   recommended clinical action (for example: order a fresh HbA1c panel), and no
   warning tier.
4. **If sufficient** — map the probability to Green / Amber / Red with the shared
   `ClinicalWarningEngine`, returning its action, follow-up interval and rationale.

## What output it generates

`RiskPredictionResult` (`schemas/prediction.py`) with:

- `delivery_status` (`evaluated`, `abstained_sparse_data`, `abstained_stale_data`),
- `warning_tier` (Green / Amber / Red, or `None` when abstaining),
- `alert_action`, `recommended_followup_days`, `clinical_rationale`,
- `data_sufficiency` summary including `rejection_reasons`,
- `is_diagnostic: false` and the statutory watermark.

## Which shared modules it uses

| Shared module | Why |
|---|---|
| `mind_dm.evaluation.abstention.DataSufficiencyEngine` | Sufficiency gates and abstention taxonomy |
| `mind_dm.evaluation.calibration.ClinicalWarningEngine` | Tier mapping, actions, statutory watermark |
| `mind_dm.evaluation.calibration.ClinicalWarningThresholds` | One shared definition of operating points |

Training, optimisation, explainability and calibration fitting remain in
`mind_dm/training/`, `mind_dm/optimization/`, `mind_dm/explainability/` and
`mind_dm/evaluation/`.

## Where its tests are located

- Unit tests (this objective):
  `backend/src/mind_dm/objectives/objective_04_risk_prediction/tests/test_risk_prediction.py`
- Supporting engines: `backend/tests/calibration/`, `backend/tests/uncertainty/`,
  `backend/tests/inference/`
- Contract tests: `backend/tests/contracts/`

```bash
cd backend
pytest src/mind_dm/objectives/objective_04_risk_prediction/tests -q
```
