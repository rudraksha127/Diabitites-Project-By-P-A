# MIND-DM — LightGBM Implementation & Architectural Details
**Document Identifier:** `DOC-P17-LIGHTGBM-IMPL`  
**Prompt Stage:** Prompt 17/54  
**Status:** Approved & Implemented  
**Date:** November 2026  
**Authors:** Principal Machine Learning Engineer, Clinical Data Scientist  

---

## 1. Algorithmic Overview & Mathematical Foundations

**LightGBM (Light Gradient Boosting Machine)** (Microsoft Research) is engineered for high computational efficiency, low memory footprint, and high scalability across large-scale biomedical tabular cohorts such as the UCI 130 Inpatient Diabetes dataset ($N = 101,766$ encounters).

LightGBM replaces traditional sorting-based tree split algorithms with four foundational innovations:

### 1.1 Histogram-Based Feature Binning
Instead of sorting continuous floating-point features at every tree node ($O(N \cdot K \cdot \log N)$), LightGBM discretizes continuous variables into $B=256$ discrete integer bins:

$$b_i = \text{bin}(x_i) \in \{0, 1, \dots, 255\}$$

This reduces feature storage by $8\times$ (from 64-bit float to 8-bit integer) and reduces the split finding complexity to $O(N \cdot K + B \cdot K)$, enabling near-instantaneous training on large clinical encounters.

### 1.2 Gradient-Based One-Side Sampling (GOSS)
Instances with small gradients have smaller training errors and are already well-trained. GOSS retains all instances with top $a$ proportion of absolute gradients, and samples a random fraction $b$ from instances with small gradients. To prevent altering the data distribution, GOSS scales small-gradient samples by a constant weight $\frac{1-a}{b}$ during information gain calculation:

$$\tilde{V}_j(d) = \frac{1}{n} \left( \frac{\left(\sum_{x_i \in A_l} g_i + \frac{1-a}{b}\sum_{x_i \in B_l} g_i\right)^2}{n_l^j(d)} + \frac{\left(\sum_{x_i \in A_r} g_i + \frac{1-a}{b}\sum_{x_i \in B_r} g_i\right)^2}{n_r^j(d)} \right)$$

### 1.3 Exclusive Feature Bundling (EFB)
High-dimensional EHR feature spaces (such as sparse diagnosis codes and medication flags) are often mutually exclusive (rarely non-zero simultaneously). EFB bundles mutually exclusive features into denser composite features, reducing the effective feature dimension without information loss.

### 1.4 Leaf-Wise (Best-First) Tree Growth
Conventional boosting grows trees level-wise (depth-first). LightGBM grows trees leaf-wise, choosing the single leaf with the maximum delta loss reduction to split:
- Minimizes training loss faster than level-wise algorithms for a given leaf count $L$.
- Constrained via `max_depth = 4` and `num_leaves = 15` in MIND-DM to prevent overfitting on clinical sample subsets.

---

## 2. Regression Specification: Continuous Glucose Forecasting (Track A)

- **Objective:** `regression` (L2 loss)
- **Metric:** `RMSE`
- **Default Hyperparameters:**
  - `n_estimators`: 150
  - `learning_rate`: 0.05
  - `max_depth`: 4
  - `num_leaves`: 15
  - `subsample`: 0.80
  - `colsample_bytree`: 0.80
  - `reg_alpha`: 0.1
  - `reg_lambda`: 1.0
  - `random_state`: 42
  - `min_clamp_mgdl`: 20.0
  - `max_clamp_mgdl`: 600.0

---

## 3. Classification Specification: Inpatient Dysglycemia & Readmission (Track B)

- **Objective:** `binary`
- **Class Balancing:**
  - `class_weight="balanced"`: Computes inverse class frequency multipliers, scaling loss gradients for 30-day readmission and severe inpatient dysglycemia events.
- **Early Stopping:** Monitored on validation loss with stopping patience of 20 iterations.
