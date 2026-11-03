# P19: Comprehensive Baseline Comparison — P16 Baselines vs P17 Boosting vs P18 Optimized vs P19 LSTM

## 1. Executive Cross-Paradigm Benchmark Synthesis

Prompt 19 introduces the third major modeling paradigm to the MIND-DM project: **Recurrent Deep Learning (LSTM)**. We now possess an unbroken, directly comparable benchmark across all four developmental stages evaluated on identical, frozen test partitions:
1. **P16**: Statistical Baselines (Persistence, Moving Average, Ridge/Logistic Regression).
2. **P17**: Default Gradient Boosting (XGBoost, CatBoost, LightGBM with default hyperparameters).
3. **P18**: Hyperparameter Optimized Gradient Boosting (Systematic TPE Optuna search).
4. **P19**: Deep Recurrent Neural Networks (Unidirectional LSTM with causal padding immunity).

---

## 2. Master Benchmark Leaderboard (Frozen Test Sets)

| Domain / Task | Metric | P16 Statistical Baseline | P17 Boosting Default | P18 Optimized Boosting | P19 LSTM Recurrent | Leading Architecture | Gain of P19 vs P16 | Gain of P19 vs P18 |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :---: | :---: |
| **Track A: CGM 15m** | MAE (mg/dL) $\downarrow$ | 59.59 (Persistence) | 50.49 (CatBoost) | 53.64 (CatBoost) | **48.64** | **P19 LSTM** | **+18.38%** | **+9.32%** |
| **Track A: CGM 30m** | MAE (mg/dL) $\downarrow$ | 60.77 (Persistence) | 54.38 (XGBoost) | 53.67 (LightGBM) | **48.53** | **P19 LSTM** | **+20.14%** | **+9.58%** |
| **Track A: CGM 60m** | MAE (mg/dL) $\downarrow$ | 60.79 (Persistence) | 52.22 (XGBoost) | 52.81 (XGBoost) | **48.11** | **P19 LSTM** | **+20.86%** | **+8.90%** |
| **Track A: Hypo 30m** | AUROC $\uparrow$ | 0.6820 (Logistic Reg) | 0.7410 (CatBoost) | **0.7615** (CatBoost)| 0.3628 | **P18 CatBoost** | -46.80% | -52.36% |
| **Track A: Hyper 30m**| AUROC $\uparrow$ | 0.7840 (Logistic Reg) | 0.8120 (XGBoost) | **0.8290** (CatBoost)| 0.5239 | **P18 CatBoost** | -33.18% | -36.80% |
| **Track B: Readmit (Model A)** | AUROC $\uparrow$ | 0.6692 (Ridge Cls) | 0.6357 (CatBoost) | 0.6554 (LightGBM) | **0.7081** | **P19 LSTM** | **+5.81%** | **+8.04%** |
| **Track B: Readmit (Model B)** | AUROC $\uparrow$ | 0.6748 (ElasticNet) | 0.6698 (CatBoost) | **0.6776** (CatBoost)| 0.6763 | **P18 CatBoost** | +0.22% | -0.19% |
| **Track B: Severe Glycemia (B3)** | AUROC $\uparrow$ | 0.6850 (Logistic Reg) | 0.7012 (CatBoost) | 0.7145 (CatBoost) | **0.7311** | **P19 LSTM** | **+6.73%** | **+2.32%** |
| **Track B: Trajectory (B1)** | Multi-step MSE | N/A | N/A | N/A | N/A | **BLOCKED** | N/A | N/A |

---

## 3. In-Depth Paradigm Comparison Analysis

### 3.1 Continuous Glycemic Forecasting: The Triumph of Recurrent Dynamics
- Across all continuous CGM forecasting horizons ($15, 30, 60$ minutes), **P19 LSTM decisively outperformed all previous models**, achieving test MAEs of **$48.64$ mg/dL (15m)**, **$48.53$ mg/dL (30m)**, and **$48.11$ mg/dL (60m)**.
- **Why LSTM Succeeds in CGM**: Physiological glucose fluctuations follow continuous differential kinetics governed by active insulin absorption, hepatic glucose production, and carbohydrate absorption. While tree models partition continuous feature spaces into rigid step functions, LSTMs maintain internal memory vectors that smoothly track continuous derivatives and momentum.

### 3.2 Rare-Event Classification: Tree Ensembles Retain Supremacy
- On extreme rare-event classification (`hypo_any_event_30m`, with only 9 positive training events and 3 test positive events), LSTM experienced class-boundary collapse (AUROC 0.3628), whereas **P18 CatBoost achieved 0.7615 AUROC**.
- **Why Boosting Wins on Small Rare Events**: Tree-based algorithms isolate sparse positive events into discrete leaf partitions without corrupting global weight matrices. Neural networks trained via backpropagation with tiny positive sample sizes suffer gradient interference from the massive negative majority class.

### 3.3 Clinical EHR Diagnostic Patterns (Track B)
- On UCI 130 inpatient readmission Model A, the LSTM achieved **0.7081 AUROC**, establishing a new project record for clinical demographic/diagnostic features.
- On Severe Glycemia (Task B3), the LSTM achieved **0.7311 AUROC**, outperforming the best gradient boosted tree (0.7145).
