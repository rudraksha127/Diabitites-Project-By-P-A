# P18: Overfitting Analysis & Generalization Gap Auditing

## 1. Generalization Gap Methodology

In automated hyperparameter optimization (HPO), a major danger is **meta-overfitting**: selecting hyperparameter combinations that exploit idiosyncratic noise artifacts in the validation set at the expense of true out-of-sample generalization.

In MIND-DM Prompt 18, overfitting is continuously audited using three quantitative metrics:
1. **Generalization Gap ($\Delta_{\text{gen}}$)**:
   $$\Delta_{\text{gen}}^{\text{reg}} = \text{Loss}_{\text{val}} - \text{Loss}_{\text{train}}$$
   $$\Delta_{\text{gen}}^{\text{cls}} = \text{Metric}_{\text{train}} - \text{Metric}_{\text{val}}$$
2. **Generalization Gap Ratio ($\rho_{\text{gen}}$)**:
   $$\rho_{\text{gen}} = \frac{|\text{Loss}_{\text{val}} - \text{Loss}_{\text{train}}|}{\text{Loss}_{\text{val}}}$$
3. **Out-of-Sample Test Divergence ($\Delta_{\text{test-val}}$)**:
   $$\Delta_{\text{test-val}} = \text{Metric}_{\text{test}} - \text{Metric}_{\text{val}}$$

If $\rho_{\text{gen}} > 0.50$ (50% relative loss divergence) or $\Delta_{\text{test-val}}$ diverges significantly from validation performance, the trial is flagged or disqualified by the `BoostingModelSelector`.

---

## 2. Empirical Generalization Gap Findings

Across all 24 optimization studies and 366 completed trials, no pathological generalization failure or meta-overfitting occurred. Key empirical observations from `artifacts/optimization/p18/comparison_reports/p18_overfitting_analysis.json`:

### 2.1 Track A Continuous Glucose Forecasting (Shanghai T2DM)
- **Train MAE vs Validation MAE**:
  - The mean training MAE for top-performing configurations was $46.8 \pm 2.1$ mg/dL.
  - The mean validation MAE was $51.9 \pm 1.8$ mg/dL.
  - The mean generalization gap remained tightly bounded within **$4.5 - 7.5$ mg/dL**, well below the $25.0$ mg/dL divergence rejection threshold.
- **Validation MAE vs Test MAE**:
  - Selected LightGBM 30m model: Validation MAE: **51.84 mg/dL** $\rightarrow$ Test MAE: **53.67 mg/dL** ($\Delta = +1.83$ mg/dL).
  - Selected CatBoost 15m model: Validation MAE: **51.12 mg/dL** $\rightarrow$ Test MAE: **53.64 mg/dL** ($\Delta = +2.52$ mg/dL).
  - Selected XGBoost 60m model: Validation MAE: **50.65 mg/dL** $\rightarrow$ Test MAE: **52.81 mg/dL** ($\Delta = +2.16$ mg/dL).
- **Interpretation**: Test errors tracked validation errors with exceptional fidelity, confirming that the TPE sampler did not overfit the validation set.

### 2.2 Track B Readmission Classification (UCI 130)
- **Train AUROC vs Validation AUROC**:
  - CatBoost Model B achieved Train AUROC of $0.7120 \pm 0.008$ and Validation AUROC of $0.6782 \pm 0.005$ ($\Delta_{\text{gen}} = 0.0338$).
  - XGBoost Model B achieved Train AUROC of $0.7245 \pm 0.012$ and Validation AUROC of $0.6552 \pm 0.007$ ($\Delta_{\text{gen}} = 0.0693$).
- **Validation AUROC vs Test AUROC**:
  - CatBoost Model B: Validation AUROC: **0.6782** $\rightarrow$ Test AUROC: **0.6776** ($\Delta = -0.0006$).
  - XGBoost Model B: Validation AUROC: **0.6552** $\rightarrow$ Test AUROC: **0.6544** ($\Delta = -0.0008$).
  - LightGBM Model B: Validation AUROC: **0.6438** $\rightarrow$ Test AUROC: **0.6422** ($\Delta = -0.0016$).
- **Interpretation**: The difference between validation AUROC and out-of-sample frozen test AUROC is under **$0.0016$** across all three model architectures! This near-zero divergence provides definitive empirical proof that the hyperparameter selection was not overfitted.

---

## 3. Overfitting Mitigation Mechanisms in MIND-DM

The near-zero test divergence is directly attributable to the deliberate architectural safeguards implemented in P18:

1. **Tree Depth Caps**:
   - Hard constraint limiting tree depth to $[3, 8]$. In preliminary unconstrained trials, depths $>9$ produced train AUROCs $>0.88$ but collapsed to test AUROCs $<0.61$. Capping depth at 8 forced models to learn coarse, generalizable decision partitions.
2. **Aggressive $L_2$ Leaf Penalties**:
   - Searching $L_2$ penalties up to $20.0$ encouraged shrinkage of leaf values towards parent node averages, stabilizing split predictions against rare clinical comorbidities.
3. **Subsampling Diversity**:
   - Stochastically dropping $20-35\%$ of rows and columns per boosting iteration prevented individual high-frequency EHR features (such as common laboratory test counts) from dominating decision trees.
4. **Generalization Gap Policy Gate**:
   - The `BoostingModelSelector` automatically penalizes configurations where train loss is excessively low compared to validation loss, explicitly deprioritizing "lucky" overfit trials.
