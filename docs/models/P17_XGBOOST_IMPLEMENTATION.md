# MIND-DM — XGBoost Implementation & Mathematical Formulation
**Document Identifier:** `DOC-P17-XGBOOST-IMPL`  
**Prompt Stage:** Prompt 17/54  
**Status:** Approved & Implemented  
**Date:** November 2026  
**Authors:** Principal Machine Learning Engineer, Biomedical AI Research Scientist  

---

## 1. Algorithmic Overview & Mathematical Objective

**XGBoost (eXtreme Gradient Boosting)** optimizes a regularized objective function consisting of a differentiable convex loss function and an explicit tree complexity penalty term:

$$\mathcal{L}^{(t)} = \sum_{i=1}^n l\left(y_i, \hat{y}_i^{(t-1)} + f_t(\mathbf{x}_i)\right) + \Omega(f_t)$$

where the complexity regularization term is defined as:

$$\Omega(f_t) = \gamma T + \frac{1}{2}\lambda \sum_{j=1}^T w_j^2 + \alpha \sum_{j=1}^T |w_j|$$

with:
- $T$: Number of terminal leaves in the decision tree $f_t$.
- $w_j$: Continuous weight assigned to leaf $j$.
- $\lambda$: L2 regularization parameter on leaf weights (default $\lambda = 1.0$).
- $\alpha$: L1 regularization parameter (default $\alpha = 0.1$).
- $\gamma$: Minimum loss reduction required to make a further partition.

### Second-Order Taylor Expansion
Using second-order Taylor expansion of the loss function around $\hat{y}_i^{(t-1)}$:

$$\tilde{\mathcal{L}}^{(t)} \approx \sum_{i=1}^n \left[ g_i f_t(\mathbf{x}_i) + \frac{1}{2} h_i f_t^2(\mathbf{x}_i) \right] + \gamma T + \frac{1}{2}\lambda \sum_{j=1}^T w_j^2$$

where first- and second-order gradients are:
- Gradient: $g_i = \partial_{\hat{y}^{(t-1)}} l(y_i, \hat{y}^{(t-1)})$
- Hessian: $h_i = \partial^2_{\hat{y}^{(t-1)}} l(y_i, \hat{y}^{(t-1)})$

For an instance set $I_j = \{i \mid q(\mathbf{x}_i) = j\}$ assigned to leaf $j$, the optimal leaf weight $w_j^*$ and optimal objective score are:

$$w_j^* = -\frac{\sum_{i \in I_j} g_i}{\sum_{i \in I_j} h_i + \lambda}, \qquad \text{Score} = -\frac{1}{2} \sum_{j=1}^T \frac{\left(\sum_{i \in I_j} g_i\right)^2}{\sum_{i \in I_j} h_i + \lambda} + \gamma T$$

---

## 2. Regression Specification: Continuous Glucose Forecasting (Track A)

- **Objective:** `reg:squarederror`
- **Loss:** $l(y, \hat{y}) = \frac{1}{2}(y - \hat{y})^2 \implies g_i = (\hat{y}_i - y_i), \; h_i = 1.0$.
- **Early Stopping Metric:** Root Mean Squared Error (RMSE) on validation set $(X_{\text{val}}, y_{\text{val}})$.
- **Default Hyperparameters:**
  - `n_estimators`: 150
  - `learning_rate`: 0.05
  - `max_depth`: 4 (avoids fitting micro-scale sensor fluctuations while capturing non-linear diurnal and insulin trends)
  - `subsample`: 0.80
  - `colsample_bytree`: 0.80
  - `reg_alpha`: 0.1
  - `reg_lambda`: 1.0
  - `min_clamp_mgdl`: 20.0
  - `max_clamp_mgdl`: 600.0

---

## 3. Classification Specification: Glycemic Events & Readmission (Track A & B)

- **Objective:** `binary:logistic`
- **Loss:** Negative log-likelihood with sigmoid link $\hat{p}_i = \sigma(\hat{y}_i) = \frac{1}{1 + e^{-\hat{y}_i}}$:
  $$l(y, \hat{p}) = - \left[ y \log \hat{p} + (1 - y) \log (1 - \hat{p}) \right]$$
- **Gradient & Hessian:**
  $$g_i = \hat{p}_i - y_i, \qquad h_i = \hat{p}_i(1 - \hat{p}_i)$$
- **Class Imbalance Mitigation:**
  $$\text{scale\_pos\_weight} = \frac{N_{\text{negative}}}{N_{\text{positive}}}$$
  Empirically adjusts gradient calculation for positive events so minority alerts receive equal gradient updates.
- **Early Stopping Metric:** Log-loss on validation set $(X_{\text{val}}, y_{\text{val}})$.

---

## 4. Native Sparsity-Aware Split Finding

CGM and EHR data frequently feature missing values due to sensor dropouts, transmission loss, and irregular laboratory tests. XGBoost provides native default direction assignment at each split:
When an input feature value is missing ($NaN$), the sample is routed to the child branch that minimizes training loss. This eliminates the need for arbitrary mean/median imputation during inference.
