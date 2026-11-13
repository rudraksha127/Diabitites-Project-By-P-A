# Research Objective Traceability

This document connects the five research objectives to existing code domains, evidence and the intended patient workspace. It is a navigation aid; implementation and validation status must be checked in the linked source, tests, experiment records and model cards.

## Objective map

| Objective | Research focus | Existing code domains to inspect | Patient workspace |
|---|---|---|---|
| **O1** | Joint medication and longitudinal health monitoring | `data_platform/`, `data_engineering/`, `registry/`, `medications/`, `feature_engineering/`, `track_a_cgm/`, `track_b_t2d/` | Overview, Health Timeline, Medication & Response |
| **O2** | Irregular, noisy and patient-generated data | `data_engineering/`, `data_platform/`, `feature_engineering/`, `evaluation/` | Data Quality |
| **O3** | Early patterns of poor or uncertain medication response | `medications/`, `feature_engineering/`, `models/`, `experiments/`, `evaluation/` | Medication & Response, Early Warnings |
| **O4** | Short-term risk escalation from glucose instability and clinical trends | `models/`, `training/`, `optimization/`, `mlops/`, `evaluation/`, `explainability/`, `inference/` | Risk Prediction, Early Warnings |
| **O5** | AI risk indicators in a real-time decision-awareness workflow | `api/`, `clinical/`, `risk_engine/`, `inference/`, `security/`, `registry/` | Overview, Early Warnings, Care Plan |

## Required evidence chain

For each objective, keep this chain inspectable:

```text
Objective
  → Research question and intended cohort
  → Dataset and access/licence record
  → Data contract and preprocessing
  → Feature/label definition
  → Model or rule implementation
  → Experiment configuration and split
  → Evaluation and uncertainty analysis
  → Model card / limitations
  → Patient-facing evidence and clinician review
```

## Objective acceptance questions

### O1 — Medication and longitudinal health monitoring
- Are medication events linked to the correct patient and time window?
- Is the evidence type preserved (prescription, dispensing, administration, self-report or verified ingestion)?
- Are biological event time and record/availability timestamps distinguished?
- Can a clinician inspect the underlying source event?

### O2 — Irregular and noisy clinical data
- Are missing values distinguished from normal values?
- Are time gaps and sampling irregularity represented?
- Are units and timestamps normalized without losing raw provenance?
- Can the pipeline show when data quality is insufficient for prediction?

### O3 — Medication response patterns
- Is the medication change date explicit?
- Is a before/after observation window defined?
- Are adherence evidence and confounding changes visible?
- Are outputs described as observed associations, not causal proof?

### O4 — Short-term risk prediction
- Is the prediction target and horizon defined?
- Are patient-level splits and temporal leakage controls respected?
- Are discrimination, calibration and subgroup/robustness metrics reported?
- Are uncertainty and abstention behaviour evaluated?

### O5 — Digital decision awareness
- Does the clinician see the risk estimate, time horizon, contributing evidence and data sufficiency?
- Are warning states and their audit trail inspectable?
- Does the UI preserve clinician authority?
- Can the clinician acknowledge, dismiss or request follow-up without the model changing treatment?

## Objective-to-page overview

| UI page | O1 | O2 | O3 | O4 | O5 |
|---|:---:|:---:|:---:|:---:|:---:|
| Overview | ✓ | ✓ | ✓ | ✓ | ✓ |
| Health Timeline | ✓ | | | | |
| Medication & Response | ✓ | | ✓ | | ✓ |
| Risk Prediction | | ✓ | | ✓ | ✓ |
| Early Warnings | | ✓ | ✓ | ✓ | ✓ |
| Data Quality | | ✓ | | ✓ | |
| Complication Risk | | ✓ | | ✓* | ✓* |
| Care Plan | | | | | ✓ |

`*` Complication-specific estimates are an extension and require a defined target, suitable data and validation evidence before display.
