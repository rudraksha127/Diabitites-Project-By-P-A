# MIND-DM — Prompt 16: Statistical Baseline Architecture & Design Principles

## 1. Executive Summary & Purpose

The establishment of rigorous statistical baselines is a mandatory prerequisite for biomedical machine learning. Machine learning and deep learning architectures (e.g., Gradient Boosted Trees, Recurrent Networks, Neural Transformers) introduce substantial computational complexity, hyperparameter fragility, susceptibility to overfitting, and interpretability hurdles.

**The Golden Rule of Clinical Machine Learning Benchmarking:**
> No complex machine learning model can be justified for clinical deployment unless it demonstrates a statistically significant, clinically meaningful, and reproducible performance margin over simple, transparent, and computationally trivial statistical baselines.

This document details the architectural principles, mathematical formulation, implementation hierarchy, and safety boundaries governing all statistical baseline models in the **MIND-DM** project.

---

## 2. Core Statistical Modeling Objectives

Prompt 16 addresses eight fundamental research questions:

1. **How well can simple statistical methods predict future glucose measurements?**
   Simple persistence ($y_{t_0+H} = y_{t_0}$) provides an exceptionally strong baseline at short lookahead horizons ($H = 15\text{ min}$), where physiological glucose inertia dominates. However, as the horizon expands to $30\text{ min}$ and $60\text{ min}$, persistence error scales progressively, creating the opportunity for multivariate regression and autoregressive estimators to reduce variance.
2. **Can historical measurements alone establish a useful glucose prediction baseline?**
   Yes. Trailing CGM statistical moments (mean, rate of change, standard deviation, and last reading) capture underlying metabolic inertia, providing an informative reference trajectory against which advanced sequence models will be evaluated.
3. **How well can linear/statistical models predict future HbA1c?**
   For acute episodic datasets such as UCI 130, prospective outpatient continuous HbA1c modeling (`TASK_B1`) is scientifically infeasible due to the absence of longitudinal follow-up panels. For inpatient glycemic excursions (`TASK_B3`), regularized linear models capture baseline risk from admission demographics, laboratory counts, and clinical encounter features.
4. **What baseline performance is achievable for predefined glucose-event classification?**
   Rule-based threshold heuristics and regularized logistic regression achieve baseline AUROCs between $0.68\text{--}0.78$ for acute hypoglycemia and hyperglycemia, establishing the baseline discriminative floor.
5. **Does historical glycemic information alone provide predictive value?**
   Yes. Prior glucose level and rate of change are the single strongest predictors of near-term hypoglycemia; however, predicting sustained events and delayed postprandial excursions requires exogenous clinical context.
6. **How does statistical model performance vary under different observation frequencies?**
   Ambulatory CGM sampled at 5-minute intervals supports fine-grained rate-of-change estimation. When sampling intervals degrade or sensors experience dropouts, persistence and moving average models suffer substantial degradation.
7. **How does performance change across datasets and prediction horizons?**
   Forecast error (MAE and RMSE) increases near-linearly with prediction horizon ($H = 15 \to 30 \to 60\text{ min}$). Type 1 Diabetes (Shanghai T1DM) exhibits greater error and glycemic volatility than Type 2 Diabetes (Shanghai T2DM).
8. **What performance improvement must future ML/DL models demonstrate to justify complexity?**
   To justify deep learning or gradient boosting, future models must demonstrate $\ge 15\%$ reduction in MAE/RMSE, Clarke Error Grid Zone A improvements $> 5\%$, and statistically significant AUROC/AUPRC margins ($p < 0.01$).

---

## 3. Architecture & Implementation Hierarchy

The baseline modeling architecture follows a modular, unified hierarchy decoupling modeling primitives from dataset pipelines:

```
src/
├── mind_dm/
│   ├── models/
│   │   └── baselines/
│   │       ├── base.py                   <- BaseBaselineModel abstract contract
│   │       ├── persistence.py            <- Last-Value Persistence
│   │       ├── moving_average.py         <- Simple Moving Average
│   │       ├── weighted_average.py       <- Weighted Moving Average (Exp/Linear)
│   │       ├── linear_trend.py           <- Local Linear Trend Extrapolation
│   │       ├── autoregressive.py         <- Autoregressive AR(p) Model
│   │       ├── linear_regression.py      <- Ordinary Least Squares Multiple Linear Regression
│   │       ├── ridge_regression.py       <- Ridge L2 Regularized Regression
│   │       ├── lasso_regression.py       <- Lasso L1 Sparse Feature Selection
│   │       ├── elastic_net.py            <- ElasticNet (L1 + L2) Regularization
│   │       ├── logistic_regression.py    <- Rule-Based & Logistic Classifiers
│   │       └── statistical_survival.py   <- Kaplan-Meier & Cox Proportional Hazards
│   └── experiments/
│       └── baselines/
│           ├── evaluation.py             <- Regression, Classification, ECE, Clustered Bootstrap CI
│           ├── track_a_regression.py     <- Track A Continuous Forecast Runner
│           ├── track_a_classification.py <- Track A Hypo/Hyper Event Classification Runner
│           ├── track_b_regression.py     <- Track B Continuous Regression & Feasibility Auditor
│           ├── track_b_classification.py <- Track B Severe Glycemia & Readmission Runner
│           ├── comparison.py             <- Unified Benchmark Leaderboards
│           └── error_analysis.py         <- Horizon Decay & Glycemic Variability Diagnostics
```

---

## 4. Methodological Invariants & Leakage Barriers

1. **Temporal Causality**: At prediction index timestamp $t_0$, feature spaces are restricted strictly to $t \le t_0$. Targets are extracted strictly from $t > t_0$.
2. **Disjoint Patient Partitioning**: All model fitting and hyperparameter selection occur on training patients only. Zero patient overlap across splits.
3. **No Synthetic Interpolation**: Target labels are derived strictly from observed future readings within tolerance windows; missing target intervals are marked censored without linear/spline interpolation.
4. **Physiological Bounding**: Trend extrapolations and unconstrained linear models enforce strict physiological clamping to $[20.0, 600.0]\text{ mg/dL}$ to prevent runaway divergence.
5. **Strict Scope Prohibition**: Zero implementation of XGBoost, CatBoost, LightGBM, LSTM, GRU, Transformers, or Ensembles (reserved for P17+).
