# Target, Label and Endpoint Protocol

**Status:** Protocol template; clinical/statistical sign-off required before test-set access.

## Primary research estimand

Among adults with Type 2 diabetes mellitus (T2DM) who have sufficient longitudinal follow-up and eligible data at a prespecified prediction time, estimate the probability of a prespecified future deterioration-in-glycaemic-control endpoint over a clinically justified forecast horizon.

This is a **prediction** estimand, not a causal medication-effect estimand. The study asks whether documented medication-related temporal information adds predictive value over an otherwise matched clinical/glycaemic history baseline.

## Primary endpoint selection gate

The team must choose exactly one primary endpoint before model development is evaluated on the final test set. Candidate endpoints:

1. Clinician-adjudicated clinically meaningful HbA1c deterioration over a predefined follow-up interval.
2. A prespecified HbA1c rise threshold, with threshold and window agreed by clinicians and justified by literature/data.
3. Sustained abnormal glucose trajectory, only where measurement type, unit, frequency and persistence are sufficient.
4. Another clinically justified endpoint with reliable timestamped outcome capture.

An HbA1c change threshold such as +0.5 percentage points over 90–180 days may be explored as a sensitivity-analysis candidate only. It is not a universal clinical definition or a frozen product rule.

Do not combine endpoints with materially different clinical meanings into one label simply to increase sample size. If HbA1c cadence cannot support short-term prediction, do not force a 24–72-hour forecast horizon onto that task.

## Required label semantics

Every label record must carry:
- patient pseudonymous identifier;
- index/prediction timestamp;
- predictor-availability cutoff;
- outcome-event timestamp or interval;
- outcome definition/version;
- forecast horizon;
- label status: positive, negative, unknown, censored, or insufficient follow-up;
- source record identifiers/provenance;
- adjudication status and reviewer where applicable;
- reason for unknown/censored state.

Absence of a recorded event is not automatically a negative label. A patient lost to follow-up is not automatically event-free.

## Medication-response language

Use cautious terms such as:
- medication-associated trajectory;
- observed glycaemic response after a documented regimen change;
- possible deterioration signal during recorded treatment;
- insufficient evidence to assess response.

Do not equate a regimen escalation with deterioration. It may be appropriate clinical management. Do not label medication ineffective based on one glucose reading or an observational association.

## Leakage controls

- Construct predictors only from information available by index time.
- Preserve event time and record/availability time separately.
- Exclude records entered after index even if backdated, unless the prospective availability is demonstrably known.
- Fit imputation, normalization, feature selection, vocabulary and calibration using training/validation data only.
- Define washout/lookback windows and outcome windows before evaluation.
- Prevent overlapping patient/time windows from crossing partitions in a way that leaks information.
- Keep final test labels inaccessible until the protocol is frozen.

## Censoring and competing events

Define death, transfer, treatment discontinuation, missing follow-up, pregnancy where relevant, and other clinically meaningful competing/censoring events with the statistician and clinicians. Use survival methods only if the outcome and follow-up support them.

## Required sign-offs

Before primary analysis:
1. Clinical reviewer signs endpoint definition and intended interpretation.
2. Statistician signs estimand, censoring, sample-size/precision and analysis plan.
3. Data steward signs availability, provenance and linkage feasibility.
4. Research lead freezes protocol and version.

## Acceptance criteria

A target/label registry, written primary endpoint, horizon, eligibility, censoring rules, label-state definitions, leakage audit, and signed decision record exist before final test-set evaluation.
