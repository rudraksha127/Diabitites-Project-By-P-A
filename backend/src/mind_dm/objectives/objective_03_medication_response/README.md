# Objective 03: Medication Response Analysis

## What this objective does

It compares a clinical metric (glucose, HbA1c, …) before and after a **recorded**
medication change, and reports whether the trajectory moved — while making clear the
system cannot prove the medication produced that movement.

## What problem it solves

"Is this drug working for this patient?" is a common clinical question, but a naive
before/after chart invites a causal reading it cannot support. Adherence, dose
timing, diet, activity and concurrent regimen changes are all unaccounted for. This
objective reports an observed association, refuses to guess when data is thin, and
always states the confounders.

## What input it receives

- `observations`: `(timestamp, value)` pairs for one metric.
- `change_time`: the recorded effective time of the medication change.
- `medication_name`, `metric_name`, `patient_id`.
- `window_days`: half-width of each comparison window (default 30 days).

The caller supplies medication context from Objective 01 and cleaned observations
from Objective 02 as **plain arguments**. This objective does not import the other
objectives; data is passed in by the calling service.

## What processing happens

1. Split readings into a window before the change and a window after it.
2. For each window, count readings and compute the mean.
3. Compute the absolute difference and the relative percentage change.
4. Mark the comparison **not interpretable** when either window has fewer than 5
   readings, and withhold the point estimate.
5. Generate a non-causal interpretation string and validate it with the shared
   statutory language gate — a forbidden causal term raises an error instead of
   being displayed.
6. Attach fixed caveats about adherence, timing and observational limits.

## What output it generates

`MedicationResponseComparison` (`schemas/response.py`) with:

- `before` / `after` `ObservationWindow` objects,
- `absolute_change`, `relative_change_pct`,
- `is_interpretable`, `interpretation`,
- `caveats` (confounding, window timing, withheld estimate),
- `is_diagnostic: false`.

## Which shared modules it uses

| Shared module | Why |
|---|---|
| `mind_dm.evaluation.explainability.assert_non_causal_language` | Blocks causal wording ("caused", "due to", "led to") |
| `mind_dm.medications` (via caller) | Supplies the recorded change time and medication name |
| `mind_dm.data_engineering` (via caller) | Supplies quality-checked observations |

Feature engineering and temporal modelling remain in the shared
`feature_engineering/`, `data_engineering/temporal/` and `models/` packages.

## Where its tests are located

- Unit tests (this objective):
  `backend/src/mind_dm/objectives/objective_03_medication_response/tests/test_medication_response_comparison.py`
- Supporting engines: `backend/tests/explainability/`, `backend/tests/temporal/`,
  `backend/tests/fusion/`
- Contract tests: `backend/tests/contracts/`

```bash
cd backend
pytest src/mind_dm/objectives/objective_03_medication_response/tests -q
```
