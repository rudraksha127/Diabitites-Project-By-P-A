# MIND-DM — Prompt 16: Acute & Long-Term Event Classification Baselines

## 1. Overview of Evaluated Classification Tasks

Prompt 16 evaluates five formal binary event classification benchmarks across Track A and Track B:
1. **`TASK_A3 (30m)`**: Acute Hypoglycemia Event Prediction ($<70\text{ mg/dL}$ at 30 min).
2. **`TASK_A3 (60m)`**: Acute Hypoglycemia Event Prediction ($<70\text{ mg/dL}$ at 60 min).
3. **`TASK_A4 (30m)`**: Acute Hyperglycemia Event Prediction ($>180\text{ mg/dL}$ at 30 min).
4. **`TASK_A4 (60m)`**: Acute Hyperglycemia Event Prediction ($>180\text{ mg/dL}$ at 60 min).
5. **`TASK_B3`**: Inpatient Severe Poor Glycemic Control (Glu $>300$ or A1c $>8\%$).
6. **`TASK_B4`**: 30-Day Unplanned Hospital Readmission (Model A vs Model B).

---

## 2. Classification Baseline Algorithms

### 2.1 Rule-Based Heuristic Classifiers
- **Hypoglycemia Alert**: Flag positive if trailing glucose $y(t_0) \le 80.0\text{ mg/dL}$.
- **Hyperglycemia Alert**: Flag positive if trailing glucose $y(t_0) \ge 170.0\text{ mg/dL}$.
- **Readmission Alert**: Flag positive if prior acute inpatient admissions $> 0$.
- **Inpatient Glycemia Alert**: Flag positive if laboratory procedure count $> 50$.

### 2.2 Standard Logistic Regression
Maximizes the Bernoulli log-likelihood over training partition:
$$\ell(\beta) = \sum_{i=1}^N \Big[ y_i \log \sigma(x_i^T \beta) + (1 - y_i) \log(1 - \sigma(x_i^T \beta)) \Big]$$

### 2.3 L1 Regularized Logistic Regression (Sparse Lasso)
Applies Laplace prior penalty to eliminate non-informative noise:
$$\min_{\beta} -\ell(\beta) + \lambda \|\beta\|_1, \quad \lambda = 0.5$$

### 2.4 Class-Weighted Logistic Regression
Applies inverse class frequency weights:
$$w_k = \frac{N}{2 \cdot N_k}$$
Penalizes false negatives on minority positive events (e.g. rare severe hypoglycemia).

---

## 3. Class Imbalance & Evaluation Metric Priority

Accuracy is strictly rejected as a sole benchmark metric in imbalanced biomedical data. The evaluation suite prioritizes:
1. **Area Under the Precision-Recall Curve (AUPRC / PR-AUC)**: The golden standard for rare positive events.
2. **Area Under the ROC Curve (AUROC)**: Threshold-independent discriminative power.
3. **Brier Score Loss**: Proper scoring rule measuring probabilistic calibration:
   $$\text{Brier} = \frac{1}{N} \sum_{i=1}^N (\hat{p}_i - y_i)^2$$
4. **Expected Calibration Error (ECE)**: Weighted difference between predicted confidence and empirical accuracy across deciles.
