# AI Model and Experiment Design

**Status:** Candidate research design; no model is selected as final until data feasibility and benchmark results support it.

## Primary task

For adults with T2DM and sufficient follow-up, predict a clinically defined future deterioration endpoint at prespecified index times and horizon. The primary estimand and endpoint must be frozen by V2-P22/P23.

## Candidate representation hypothesis

A time-aware patient representation may contain:
1. Clinical signal channel: observed glucose/HbA1c and relevant clinical values.
2. Observation-process channel: masks, measurement frequency, elapsed time since last observation and encounter density.
3. Reliability/provenance channel: source, unit, quality flags, uncertainty and data lineage where available.
4. Medication-event channel: distinct time-stamped order/start/change/stop/administration/dispense/refill/self-report evidence.
5. Patient context: approved static or slowly varying features.
6. Sufficiency/uncertainty gate: abstain or qualify when coverage, recency, distribution or evidence is insufficient.

This is a candidate architecture. The research contribution is the empirically demonstrated incremental value of a validated representation, not the mere combination of these inputs.

## Model hierarchy

### Tier 0 — Data and clinical baselines
- Current/latest measurement or clinically approved simple rule.
- Persistence and simple trend features.
- Logistic/linear model or mixed-effects approach where suitable.
- Survival baseline if event timing and censoring support it.

### Tier 1 — Strong tabular baselines
- Regularized logistic regression.
- Random Forest.
- XGBoost, LightGBM or CatBoost (select based on supported environment and fair comparison).
- Carefully designed missing-value baselines.

### Tier 2 — Temporal models, only if data supports
- LSTM/GRU with correct masks and time-gap representation.
- GRU-D as a missingness/time-gap baseline.
- mTAN or Neural CDE for irregular-time learning where justified.
- BRITS/SAITS as imputation comparators; confirm that deployment prediction uses no future/bidirectional information unavailable at index time.
- DARE or other closest longitudinal T2DM prior art if code/data access permits fair comparison.

### Tier 3 — Proposed medication-aware fusion
Combine only components whose independent and ablation tests show reliable value. Compare separate, shared-representation and hybrid designs; do not assume one is superior.

## Mandatory ablations
- clinical/glycaemic only;
- + medication event types;
- + adherence evidence;
- + mask/time-gap;
- + provenance/reliability;
- complete candidate model;
- selected simpler baseline.

Ablations must use identical patient/time splits and outcomes.

## Robustness protocol
Separate observed natural missingness from synthetic corruption. Evaluate mechanism-specific scenarios:
- MCAR-like random value removal;
- MAR-like removal driven by observed attributes;
- MNAR-like sensitivity scenarios with explicit assumptions (not claimed inferred);
- block gaps and time thinning;
- irregular timestamp jitter where clinically plausible;
- measurement noise/quantization;
- source/modality removal;
- coding/unit conflicts;
- temporal and site shift.

Apply comparable stress masks/seeds to all models. Preserve realistic extreme values; do not automatically clean away true clinical excursions.

## Validation
- patient-level split;
- temporal holdout when data allows;
- external cohort/site when available;
- nested or otherwise leakage-safe tuning;
- train-only transforms;
- bootstrap confidence intervals clustered by patient;
- subgroup analysis pre-specified and adequately powered;
- calibration on a separate validation set only;
- untouched test set once.

## Metrics
- Brier score and log loss for probabilistic outcomes;
- AUROC and AUPRC;
- sensitivity, specificity, PPV, NPV at prespecified operating points;
- calibration curve, calibration intercept/slope;
- decision-curve/net-benefit or another justified clinical-utility method;
- lead time and false alerts per patient-month/time;
- risk-coverage/abstention analysis;
- subgroup performance and uncertainty intervals.

No accuracy-only reporting. Do not compare results across incompatible cohorts/endpoints as head-to-head evidence.

## Stop/continue rules

Proceed to a more complex model only if it yields reproducible, practically meaningful benefit over strongest suitable baseline, with no unacceptable degradation in calibration, subgroup reliability, missingness robustness or alert burden. Otherwise retain simpler model or report no incremental value.

## Track separation

Track B: adult T2DM outpatient longitudinal deterioration is the initial commercial/research priority.

Track A: CGM high-frequency forecasting and glycaemic event prediction is a separate R&D track with its own population, endpoints, dataset and validation. Do not mix Type 1 and Type 2 data indiscriminately.
