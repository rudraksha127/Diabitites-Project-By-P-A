# Research Configurations

This directory maintains declarative YAML configurations for MIND-DM research workflows, dataset specifications, and the five core research objectives.

---

## Directory Organization

- `datasets/`: Dataset acquisition manifests, column mappings, schema definitions, and cohort selection parameters.
- `shared/`: Common hyperparameters, random seeds, hardware resource budgets, and cross-objective settings.
- `objectives/`: Objective-specific experimental configurations:
  - `objective_01/`: Medication monitoring parameters, NDC/RxNorm mappings, adherence threshold definitions.
  - `objective_02/`: Data quality pipelines, missingness indicators, sensor noise limits, imputation rules.
  - `objective_03/`: Medication response models, counterfactual estimation settings, HbA1c trajectory baselines.
  - `objective_04/`: Risk prediction model specifications, temporal sequence encoders, loss weights, calibration configs.
  - `objective_05/`: Clinical decision support cards, uncertainty abstention thresholds, clinician feedback schemas.
