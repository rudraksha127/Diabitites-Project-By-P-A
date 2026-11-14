# Objective 02: Data Quality

## What this objective does

It decides whether an observation series can be analysed at all, and explains what
is wrong with it: missing readings, sensor gaps, and overall completeness.

## What problem it solves

Real clinical data has holes. A glucose series may contain `None` values, sensor
drop-outs recorded as `0`, long unobserved intervals, or too few readings to say
anything useful. Analysing such a series silently produces confident-looking but
meaningless numbers. This objective makes the limitation explicit **before** any
modelling or trend claim.

## What input it receives

- An aligned list of `timestamps` and `values` (for example CGM or SMBG readings).
- The nominal sampling interval (default 15 minutes, the usual CGM cadence).
- A pseudonymous `patient_id` used only for reporting.

## What processing happens

1. **Missing-value classification** — the shared mask generator marks each slot as
   present, absent, or a source failure. A `0` reading is treated as a sensor
   failure unless `allow_zero=True` is passed explicitly.
2. **Gap detection** — the shared gap detector finds intervals longer than 1.25×
   the expected cadence and classifies them (dropout, moderate gap, major outage,
   prolonged detachment).
3. **Wear completeness** — observed time is compared with expected cadence.
4. **Adequacy decision** — below a minimum count of usable readings the series is
   marked insufficient, so downstream code refuses to report a trend.
5. **Explanation** — each issue is described in plain language.

## What output it generates

`DataQualityAssessment` (`schemas/quality.py`) with:

- `n_observations`, `n_valid`, `missing_rate`,
- `gap_count`, `total_gap_minutes`, `longest_gap_minutes`, `wear_completeness_ratio`,
- `is_sufficient_for_analysis` and `quality_notes`,
- `is_diagnostic: false`.

## Which shared modules it uses

| Shared module | Why |
|---|---|
| `mind_dm.data_engineering.missingness.masks.MissingnessMaskGenerator` | Missingness typology and binary mask |
| `mind_dm.data_engineering.missingness.gap_detection.GapDetector` | Gap detection and wear-time aggregation |

Nothing is duplicated: imputation, normalization, timestamp handling and signal
quality detectors remain in `mind_dm/data_engineering/` and can be composed on top
of this assessment.

> **Dependency note:** the shared `missingness` package imports its plotting helpers
> eagerly, so importing this objective requires the optional plotting stack
> (`matplotlib`, `seaborn` — declared in the `training` extra). It is not required
> by the Render runtime because the API does not import this package.

## Where its tests are located

- Unit tests (this objective):
  `backend/src/mind_dm/objectives/objective_02_data_quality/tests/test_data_quality_assessment.py`
- Underlying detectors: `backend/tests/missingness/`, `backend/tests/signal_quality/`,
  `backend/tests/quality/`
- Contract tests: `backend/tests/contracts/`

```bash
cd backend
pytest src/mind_dm/objectives/objective_02_data_quality/tests -q
```
