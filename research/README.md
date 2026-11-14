# Research & Scientific Work

This directory encompasses the experimental research programs, scientific methodologies, notebooks, and clinical validation protocols developed under the MIND-DM project.

---

## Directory Organization

- `literature-review/`: Systematic literature surveys, peer-reviewed clinical summaries, and academic references.
- `experiments/`: Objective-wise research experiments:
  - `objective_01/`: Medication tracking and longitudinal adherence experiments.
  - `objective_02/`: Sensor quality, irregular sampling, and missingness benchmarking.
  - `objective_03/`: Causal drug response estimation and before/after trajectory shifts.
  - `objective_04/`: Baseline, tree-based (CatBoost, LightGBM, XGBoost), and deep recurrent (LSTM, GRU) risk modeling.
  - `objective_05/`: Decision curve analysis, clinical utility evaluations, and uncertainty abstention.
- `notebooks/`: Interactive Jupyter exploration, data diagnostics, visual validation, and model interpretation notebooks.
- `ablation-studies/`: Component ablation logs, temporal window variation tests, and feature importance ablations.
- `research-papers/`: Draft manuscripts, abstracts, and publication supplementary material.
- `protocols/`: Clinical study protocols, ethics board review templates, and validation rubrics.
- `legacy/src/`: Archived baseline and prototype research source files preserved for reproducibility.

---

## Reproducibility
All research experiments can be reproduced using standard configurations found in `configs/objectives/` and automated scripts located in `scripts/`.
