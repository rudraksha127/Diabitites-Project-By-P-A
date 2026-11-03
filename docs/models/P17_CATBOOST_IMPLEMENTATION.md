# MIND-DM — CatBoost Implementation & Architectural Details
**Document Identifier:** `DOC-P17-CATBOOST-IMPL`  
**Prompt Stage:** Prompt 17/54  
**Status:** Approved & Implemented  
**Date:** November 2026  
**Authors:** Principal Machine Learning Engineer, Clinical Data Scientist  

---

## 1. Algorithmic Overview & Mathematical Distinction

**CatBoost** (Yandex) addresses two major weaknesses present in conventional gradient boosting: **prediction shift** (target leakage during gradient computation) and inefficient categorical representation.

### 1.1 Ordered Boosting to Prevent Target Leakage
Standard gradient boosting uses the same data points to calculate gradients and to train subsequent base trees, introducing statistical bias (prediction shift). CatBoost overcomes this through **ordered boosting**:
At each step, random permutations $\sigma$ of the training dataset are generated. The gradient for sample $i$ is calculated using an auxiliary model trained exclusively on preceding samples in permutation $\sigma$:

$$g_i = \partial_{\hat{y}} l\left(y_i, M_{\sigma(i)-1}(\mathbf{x}_i)\right)$$

This ensures that the target value $y_i$ never leaks into the model instance evaluating $\mathbf{x}_i$.

### 1.2 Symmetric (Oblivious) Trees
Unlike XGBoost and LightGBM which build asymmetric decision trees, CatBoost employs **oblivious trees**:
- All nodes at depth $d$ share identical splitting criteria (same feature and split threshold).
- Creates a balanced binary tree with $2^d$ leaves.
- Serves as natural regularization against deep, sparse branches that overfit noise in physiological time series.
- Guarantees constant $O(d)$ inference execution without pointer dereferencing branching overhead.

---

## 2. Regression Specification: Continuous Glucose Forecasting (Track A)

- **Loss Function:** `RMSE`
- **Metric:** `RMSE`
- **Default Hyperparameters:**
  - `iterations`: 150
  - `learning_rate`: 0.05
  - `depth`: 5 (32 terminal leaves)
  - `l2_leaf_reg`: 3.0 (regularizes leaf weight magnitudes)
  - `random_seed`: 42
  - `thread_count`: 4
  - `min_clamp_mgdl`: 20.0
  - `max_clamp_mgdl`: 600.0

---

## 3. Classification Specification: Acute Events & Clinical Outcomes

- **Loss Function:** `Logloss`
- **Evaluation Metric:** `Logloss`
- **Class Balancing:**
  - `auto_class_weights="Balanced"`: CatBoost dynamically computes weights $w_c = \frac{N}{2 \cdot N_c}$ for class $c \in \{0, 1\}$.
  - Prevents under-detection of hypoglycemia events ($<54\text{ mg/dL}$) and 30-day inpatient readmissions.

---

## 4. Strengths in Clinical Time-Series
- High resistance to overfitting on small sample sizes (e.g. Shanghai T1DM cohort, $N=12$ patients).
- Oblivious trees provide robust performance on noisy CGM sensor data with transient motion artifacts.
