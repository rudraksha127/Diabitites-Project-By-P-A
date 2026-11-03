# MIND-DM — Advanced Traditional Machine Learning: Gradient Boosting Architecture
**Document Identifier:** `DOC-P17-BOOSTING-ARCH`  
**Prompt Stage:** Prompt 17/54  
**Status:** Approved & Implemented  
**Date:** November 2026  
**Authors:** Principal Machine Learning Engineer, Biomedical AI Research Scientist, Clinical Data Scientist  

---

## 1. Executive Summary & Design Scope

The **Medication-Aware Longitudinal Diabetes Management System (MIND-DM)** advances from the simple statistical baselines established in Prompt 16 to **advanced traditional machine learning** utilizing decision-tree gradient boosting. Decision-tree ensembles represent the gold standard in tabular and irregularly sampled physiological data prior to deep neural sequence modeling, delivering non-linear interaction modeling, native handling of missing values, and monotonic feature transformations without artificial continuous scaling.

Under **Prompt 17**, we design, implement, and benchmark three premier gradient boosting algorithms:
1. **XGBoost (eXtreme Gradient Boosting)** (`v3.4.1`)
2. **CatBoost (Categorical Boosting)** (`v1.2.10`)
3. **LightGBM (Light Gradient Boosting Machine)** (`v4.7.0`)

### Strict Boundary Enforcement
- **No Broad Hyperparameter Tuning:** All models operate with standardized, scientifically grounded default hyperparameters (e.g., $M=150$ estimators, $\eta=0.05$ learning rate, tree depth 4–5). Extensive grid, random, and Bayesian optimization are strictly reserved for **Prompt 18**.
- **No Deep Learning / Neural Networks:** LSTM, GRU, GRU-D, Transformers, Neural ODEs, and Autoencoders are strictly prohibited (scheduled for P22–P32).
- **No Stacking or Meta-Ensemble Learning:** Inter-algorithm blending and stacking are prohibited (scheduled for P33–P35).
- **No SHAP / LIME Model Explainability:** Feature attribution and local surrogate explainability are reserved for **P36–P39**. Standard tree feature importances (split gain/frequency) are extracted purely for internal engineering tracking.
- **Strict Data Contract Preservation:** Uses frozen patient splits from P08, canonical representations from P09–P14, and label contracts from P15.

---

## 2. Core Architectural Design: `BaseBoostingModel`

To guarantee modularity, pluggability, and complete interchangeability across tasks, all models inherit from `BaseBoostingModel` (`src/mind_dm/models/boosting/base_boosting.py`).

```
                    ┌───────────────────────────────┐
                    │      BaseBoostingModel        │
                    │  (Abstract Base Interface)    │
                    └───────────────┬───────────────┘
                                    │
         ┌──────────────────────────┼──────────────────────────┐
         │                          │                          │
┌────────┴────────┐        ┌────────┴────────┐        ┌────────┴────────┐
│  XGBoostWrapper │        │ CatBoostWrapper │        │ LightGBMWrapper │
│ Regressor / Cls │        │ Regressor / Cls │        │ Regressor / Cls │
└─────────────────┘        └─────────────────┘        └─────────────────┘
```

### 2.1 Unified Method Contract
- `fit(X, y, eval_set=None, early_stopping_rounds=None)`:
  - Ingests tabular continuous feature matrices (NumPy array or Pandas DataFrame).
  - Validates and enforces consistent column alignment across splits.
  - Passes validation partition `(X_val, y_val)` to monitor out-of-fold generalization error and halt training when validation metric stalls for $E=20$ consecutive iterations, preventing overfitting on training partitions.
- `predict(X)`:
  - Generates deterministic point predictions.
  - For regression tasks, applies clinical physiological bounds clamping $[20.0, 600.0]\text{ mg/dL}$ ensuring that mathematically unconstrained tree leaf outputs never produce unphysiological glucose predictions.
- `predict_proba(X)`:
  - Generates calibrated class probability distributions $[p_0, p_1]$ where $p_0 + p_1 = 1.0$.
  - Required for binary classification tasks (Hypoglycemia, Hyperglycemia, Inpatient Glycemic Control, 30-Day Readmission).
- `get_feature_importance_dict()`:
  - Returns a dictionary mapping each input feature name to its normalized importance score.
- `save(filepath)` / `load(filepath)`:
  - Serializes and reloads model instances using `joblib` preserving learned tree structures, thresholds, and metadata.

---

## 3. Class Imbalance & Clinical Loss Formulations

In diabetes management, clinical adverse events exhibit extreme prevalence skew:
- Level 2 Hypoglycemia ($<54\text{ mg/dL}$): $\approx 2.5\% - 5.0\%$ prevalence.
- 30-Day Inpatient Readmission: $\approx 9.5\% - 11.0\%$ prevalence.
- Inpatient Severe Poor Glycemic Control: $\approx 10.2\%$ prevalence.

Standard log-loss optimization leads models to collapse toward majority-class predictions. Prompt 17 introduces standardized class-weight balancing:
1. **XGBoost:** Implements `scale_pos_weight = N_neg / N_pos`, scaling gradients for minority positive events proportionally.
2. **CatBoost:** Leverages native `auto_class_weights="Balanced"` calculating inverse frequency loss scaling.
3. **LightGBM:** Employs `class_weight="balanced"` to dynamically adjust Hessian weights per class.

---

## 4. Factory and Registry Architecture

MIND-DM employs the Factory and Registry creational patterns to enable declarative model instantiation from YAML experiment configurations:
- `BoostingModelRegistry`: Manages a registered lookup of algorithm families (`xgboost_regression`, `xgboost_classification`, `catboost_regression`, `catboost_classification`, `lightgbm_regression`, `lightgbm_classification`).
- `BoostingModelFactory`: Creates configured wrapper instances dynamically from configuration schemas (`configs/models/boosting/*.yaml`), injecting hyperparameters, seed determinism, and execution concurrency flags.
