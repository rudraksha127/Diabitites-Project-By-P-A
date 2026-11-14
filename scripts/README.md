# Research Automation Scripts

This directory houses automated Python scripts for research pipeline execution, experimental benchmarking, and model analysis.

---

## Directory Organization

- `data/`: Automated dataset download, checksum validation, and schema verification scripts.
- `preprocessing/`: Cohort extraction, missingness handling, imputation benchmarks, and signal quality routines.
- `training/`: Training orchestration for baseline estimators, gradient boosting (XGBoost/LightGBM/CatBoost), and deep temporal architectures (LSTM/GRU).
- `evaluation/`: Evaluation scripts for Brier calibration, subgroup fairness auditing, decision curve analysis, and external cohort testing.
- `analysis/`: SHAP feature attribution, counterfactual response analysis, and longitudinal ablation studies.

---

## Execution Standards
All research automation scripts import from the canonical `mind_dm` package. To run any script, ensure the active environment has `backend/` installed in editable mode or added to `PYTHONPATH`.

```bash
python scripts/training/run_training.py --config configs/objectives/objective_04/model_config.yaml
```
