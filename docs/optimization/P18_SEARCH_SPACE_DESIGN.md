# P18: Hyperparameter Search Space Design & Clinical Rationale

## 1. Design Principles for Biomedical Machine Learning

In clinical predictive modeling, unconstrained hyperparameter search spaces create severe risks of memorization, clinical artifact fitting, and unstable tree topologies. In MIND-DM, search spaces are strictly bounded based on the following statistical and biomedical criteria:
1. **Regularization Prioritization**: Clinical EHR and CGM series feature substantial physiological noise, sensor calibration drifts, and patient-level heterogeneity. Deep unregularized trees fit sensor drift rather than true glycemic kinetics.
2. **Subsampling Stability**: Subsampling rows (`subsample`, `bagging_fraction`) and columns (`colsample_bytree`, `feature_fraction`) induces ensemble diversity and prevents individual clinical artifacts (such as high blood pressure outliers) from dominating split decisions.
3. **Logarithmic Exploration of Scale-Sensitive Hyperparameters**: Learning rates ($\eta$) and $L_1/L_2$ penalties span multiple orders of magnitude and are sampled log-uniformly to ensure equal coverage across scales.

---

## 2. Search Space Specifications by Model Family

### 2.1 XGBoost Search Space

| Hyperparameter | Type | Domain / Range | Distribution | Rationale / Guardrail |
| :--- | :--- | :--- | :--- | :--- |
| `n_estimators` | `int` | $[50, 300]$ | Integer Uniform | Bounded to prevent excessive runtime while ensuring asymptotic convergence. |
| `max_depth` | `int` | $[3, 8]$ | Integer Uniform | Depths $>8$ in tabular clinical EHR cause catastrophic leaf memorization. |
| `learning_rate` ($\eta$) | `float` | $[0.01, 0.20]$ | Log-Uniform | Balances shrinkage against step count; prevents gradient divergence. |
| `subsample` | `float` | $[0.60, 1.00]$ | Uniform | Stochastic row bagging to decorrelate individual trees. |
| `colsample_bytree` | `float` | $[0.60, 1.00]$ | Uniform | Feature bagging across high-dimensional medication and lab encodings. |
| `reg_alpha` ($L_1$) | `float` | $[10^{-3}, 10.0]$ | Log-Uniform | Sparsity-inducing regularization to zero out spurious noisy predictors. |
| `reg_lambda` ($L_2$) | `float` | $[10^{-2}, 20.0]$ | Log-Uniform | Ridge-style leaf weight shrinkage to stabilize split values. |
| `min_child_weight` | `int` | $[1, 10]$ | Integer Uniform | Minimum sum of instance weight required in a child node. |

### 2.2 CatBoost Search Space

| Hyperparameter | Type | Domain / Range | Distribution | Rationale / Guardrail |
| :--- | :--- | :--- | :--- | :--- |
| `iterations` | `int` | $[100, 400]$ | Integer Uniform | Sufficient boosting rounds for symmetric tree expansion. |
| `depth` | `int` | $[3, 8]$ | Integer Uniform | CatBoost builds oblivious decision trees; depth 8 yields $2^8 = 256$ symmetric leaves. |
| `learning_rate` | `float` | $[0.01, 0.20]$ | Log-Uniform | Controls gradient step sizing across ordered target statistics. |
| `l2_leaf_reg` | `float` | $[1.0, 20.0]$ | Log-Uniform | Penalizes extreme leaf values across dense and categorical interaction spaces. |
| `random_strength` | `float` | $[10^{-3}, 5.0]$ | Log-Uniform | Controls randomization during split selection to avoid local greedy optima. |
| `bagging_temperature` | `float` | $[0.0, 1.0]$ | Uniform | Bayesian bootstrap parameter modulating weight assignment variance. |

### 2.3 LightGBM Search Space

| Hyperparameter | Type | Domain / Range | Distribution | Rationale / Guardrail |
| :--- | :--- | :--- | :--- | :--- |
| `n_estimators` | `int` | $[50, 300]$ | Integer Uniform | Balanced boosting round count. |
| `num_leaves` | `int` | $[15, 63]$ | Integer Uniform | Leaf-wise tree growth constraint; strictly bounded to avoid deep solitary branches. |
| `max_depth` | `int` | $[3, 8]$ | Integer Uniform | Enforces global depth limit to prevent asymmetric path runaway. |
| `learning_rate` | `float` | $[0.01, 0.20]$ | Log-Uniform | Step size attenuation. |
| `min_child_samples` | `int` | $[10, 50]$ | Integer Uniform | Safeguards against leaves with fewer than 10 patients/samples. |
| `subsample` | `float` | $[0.60, 1.00]$ | Uniform | Row subsampling proportion (applied when `subsample_freq > 0`). |
| `colsample_bytree` | `float` | $[0.60, 1.00]$ | Uniform | Column sampling proportion. |
| `reg_alpha` ($L_1$) | `float` | $[10^{-3}, 10.0]$ | Log-Uniform | Feature selection regularizer. |
| `reg_lambda` ($L_2$) | `float` | $[10^{-2}, 20.0]$ | Log-Uniform | Leaf weight regularizer. |

---

## 3. Structural Constraints & Interaction Rules

1. **LightGBM Leaf-Depth Co-Constraint**:
   - In unconstrained LightGBM, `num_leaves` can scale up to $2^{\text{max\_depth}}$. For `max_depth=6`, $2^6 = 64$. We enforce $\text{num\_leaves} \le 63$ to guarantee that leaf-wise expansion cannot exceed the theoretical symmetric tree capacity, preventing degenerate deep single-branch topologies.
2. **Class Imbalance Interaction**:
   - For severe classification tasks (e.g. readmission with $9-11\%$ positive incidence), class weighting parameters (`scale_pos_weight` in XGBoost/LightGBM, `pos_scale` in CatBoost) are held fixed at domain-empirically verified class ratio multipliers ($\sim 8.0-9.0$) or cross-validated rather than freely perturbed, preventing uncalibrated posterior explosion.
3. **Internal Early Stopping Isolation**:
   - To prevent data leakage, early stopping patience rounds ($p=15$) are computed strictly against the Validation partition. The Test partition is entirely excluded from callback observations.
