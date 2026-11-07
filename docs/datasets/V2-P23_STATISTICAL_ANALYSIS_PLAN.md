# MIND-DM: Statistical Analysis Plan (SAP) (V2-P23)

**Document ID:** MIND-DM-SAP-v1.0  
**Phase:** Phase 5 — Modeling & Clinical ML Governance  
**Author:** Autonomous Clinical ML Governance Agent  
**Standard:** STROBE-ML & TRIPOD+AI Guidelines  
**Status:** Frozen v1.0  

---

## 1. Study Overview & Primary Hypotheses

This Statistical Analysis Plan pre-specifies all formal statistical comparisons, estimation procedures, uncertainty intervals, and multiplicity corrections for MIND-DM before executing model training in Prompts V2-P24 through V2-P35.

### Pre-Specified Hypotheses

| Hypothesis ID | Track | Primary Comparison | Null Hypothesis ($H_0$) | Alternative Hypothesis ($H_1$) | Target Metric |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **$H_1$** | Track A2 (CGM) | GRU / LSTM vs Naive LOCF & Mean | $\text{RMSE}_{\text{model}} \ge \text{RMSE}_{\text{LOCF}}$ | $\text{RMSE}_{\text{model}} < \text{RMSE}_{\text{LOCF}}$ | RMSE at $H=60\text{m}$ |
| **$H_2$** | Track B1 (Inpatient) | Gradient Boosted Trees vs Logistic Regression | $\text{AUROC}_{\text{GBDT}} \le \text{AUROC}_{\text{LogReg}}$ | $\text{AUROC}_{\text{GBDT}} > \text{AUROC}_{\text{LogReg}}$ | Inpatient Readmission AUROC |
| **$H_3$** | Track B2 (Outpatient) | Medication-Aware Fusion vs Static Predictors | $\Delta\text{AUPRC} \le 0$ | $\Delta\text{AUPRC} > 0.05$ | Outpatient Deterioration AUPRC |

---

## 2. Statistical Power & Sample Size Adequacy

- **Track B1 (UCI 130 Inpatient):** $N = 69,990$ distinct patients ($99,343$ encounters) with $11,208$ readmission events ($11.28\%$). Standard sample size formulas for binary discrimination (Riley et al. 2020) require a minimum of 20 events per candidate parameter. With 45 candidate predictors, the required event count is $900$. The available $11,208$ events provide $>99\%$ statistical power at $\alpha = 0.01$.
- **Track B2 (Synthetic Indian Outpatient):** $N = 5,000$ distinct patients ($59,774$ visits) with $18,530$ glycemic deterioration events ($31.00\%$). Provides $>99\%$ statistical power to detect an odds ratio $\ge 1.15$.
- **Track A2 (Shanghai T2DM CGM):** $N = 105$ patients ($112,287$ 15-minute readings). Provides $>95\%$ statistical power to detect an RMSE reduction of $2.0\text{ mg/dL}$ over naive persistence.

---

## 3. Estimation Methods & Confidence Intervals

### 3.1 Patient-Clustered Non-Parametric Bootstrapping
Because health records exhibit intra-patient correlation, standard naive i.i.d. bootstrapping yields artificially narrow confidence intervals:
- **Resampling Procedure:** Bootstrap resampling is conducted **at the patient level** ($N = 1,000$ resamples with replacement). All records or telemetry belonging to a sampled patient are included.
- **Confidence Intervals:** 95% Confidence Intervals are calculated using the empirical percentile method:
  $$\text{CI}_{95\%} = \left[ \hat{\theta}_{2.5\%}^*, \hat{\theta}_{97.5\%}^* \right]$$

### 3.2 Hypothesis Testing & Significance
- **Significance Level:** Two-sided $\alpha = 0.05$.
- **DeLong's Test:** Used for comparing correlated ROC curves between candidate models on the held-out test partition.
- **Diebold-Mariano Test:** Used for comparing time-series forecast accuracy between recurrent models and statistical baselines in Track A.

---

## 4. Evaluation Metrics & Clinical Utility

### 4.1 Continuous Glucose Telemetry (Track A)
1. **Root Mean Squared Error (RMSE):** Measures overall continuous deviation.
2. **Mean Absolute Error (MAE):** Robust linear metric.
3. **Clarke Error Grid Analysis (EGA):**
   - **Zone A (Clinically Accurate):** $\ge 80.0\%$ of predictions.
   - **Zone A + Zone B (Clinically Benign):** $\ge 98.0\%$ of predictions.
   - **Zone C, D, E (Erroneous or Dangerous):** Must be $0.0\%$.

### 4.2 Binary Clinical Event Prediction (Track B & Track A Classification)
1. **Area Under the Receiver Operating Characteristic (AUROC):** Overall rank discrimination.
2. **Area Under the Precision-Recall Curve (AUPRC):** Primary metric under class imbalance.
3. **Brier Score & Expected Calibration Error (ECE):**
   $$\text{Brier} = \frac{1}{N} \sum_{i=1}^N (p_i - y_i)^2 \le 0.12$$
4. **Decision Curve Analysis (Net Benefit):** Evaluates clinical utility across treatment threshold probabilities ($P_t \in [0.05, 0.30]$).

---

## 5. Multiplicity & Subgroup Fairness Governance

When evaluating performance across demographic subgroups (e.g. age brackets $[0, 30), [30, 50), [50, 70), [70+]$, gender, and medication adherence classes):
- **False Discovery Rate (FDR):** P-values are adjusted using the Benjamini-Hochberg procedure ($\alpha = 0.05$) to prevent type I error inflation from multiple hypothesis testing.
- **Subgroup Fairness Invariant:** No demographic subgroup may exhibit an AUROC drop $> 0.08$ compared to the overall population baseline.
