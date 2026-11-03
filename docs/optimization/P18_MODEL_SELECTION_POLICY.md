# P18: Model Selection Policy, Clinical Safety Gates & Reproducibility Fingerprinting

## 1. Principles of Leakage-Free Model Selection

In machine learning pipelines for healthcare, data leakage during model selection is a primary cause of inflated performance claims that collapse upon real-world clinical deployment. In MIND-DM, model selection strictly obeys three structural rules:

```
┌─────────────────────────────────────────────────────────────┐
│                 Model Selection Invariants                  │
├─────────────────────────────────────────────────────────────┤
│ 1. Zero Test Leakage: The test partition is never evaluated │
│    or consulted during study optimization or model selection│
│ 2. Dual-Objective Gate: Selection requires optimal val loss │
│    AND bounded generalization gap (rho_gen <= 0.50)         │
│ 3. Clinical Safety Gate: In regression, Clarke Grid Zone    │
│    A+B must be >= 95.0% (zero tolerance for Zone C/D/E)     │
│ 4. Deterministic Fingerprint: Every selected configuration  │
│    receives a SHA-256 hash freezing parameters for audit    │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Selection Policy Implementation Details

The `BoostingModelSelector` (`src/mind_dm/optimization/model_selection.py`) executes the following sequential selection pipeline:

### Step 1: Trial Qualification & Filtering
- Scans all trials in the completed Optuna study.
- Rejects trials that ended in `PRUNED` or `FAIL` states.
- For each completed trial, calculates the generalization gap ratio:
  $$\rho_{\text{gen}} = \frac{|\text{Loss}_{\text{val}} - \text{Loss}_{\text{train}}|}{\text{Loss}_{\text{val}}}$$
- Disqualifies trials where $\rho_{\text{gen}} > \text{max\_gap\_ratio}$ (default: $0.50$).

### Step 2: Optimal Objective Identification
- For regression tasks (`task_type="regression"`):
  Identifies the qualified trial minimizing the primary validation metric (Validation MAE).
- For classification tasks (`task_type="classification"`):
  Identifies the qualified trial maximizing the primary validation metric (Validation AUROC or AUPRC).

### Step 3: Clinical Safety Verification
- For continuous CGM forecasting tasks, the model's validation predictions are mapped to the Clarke Error Grid:
  $$\text{Safe Proportion} = \text{Zone A (\%)} + \text{Zone B (\%)} \ge 95.0\%$$
- If a candidate configuration achieves superior MAE but incurs $>5.0\%$ predictions in Zones C, D, or E (erroneous treatment recommendations), it is disqualified in favor of the next safest candidate.

### Step 4: Configuration Hashing & Freezing
- Normalizes all chosen hyperparameters into a canonical sorted dictionary.
- Computes a deterministic SHA-256 digest, truncated to 16 hex characters:
  $$\text{Config Hash} = \text{SHA256}(\text{Canonical JSON})[0:16]$$
- Emits a structured selection artifact marked with `selection_status="FROZEN_FOR_TEST_EVALUATION"`.

---

## 3. One-Shot Test Set Evaluation Protocol

Following selection freezing:
1. The frozen configuration is loaded by `final_test_evaluation.py`.
2. A single model instance is fitted using the exact frozen hyperparameters on the designated training/development data.
3. The model performs **one single inference pass** on the isolated test partition (`X_test`, `y_test`).
4. Ground-truth test evaluation metrics (MAE, RMSE, Clarke Grid zones, AUROC, AUPRC, Brier score) are saved to persistent disk artifacts (`artifacts/optimization/p18/comparison_reports/`).
5. No feedback, parameter adjustments, or retries are permitted based on test results.
