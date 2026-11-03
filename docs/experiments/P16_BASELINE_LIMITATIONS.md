# MIND-DM — Prompt 16: Statistical Baseline Limitations & Target Margins for ML/DL

## 1. Intrinsic Limitations of Statistical Baselines

The rigorous evaluation executed in Prompt 16 exposes the fundamental structural boundaries of simple statistical approaches:

1. **Inability to Model Non-Linear Biological Coupling**:
   Linear models cannot capture the asymmetric non-linear pharmacodynamics of insulin, carbohydrate absorption delays, and hepatic glucose production.
2. **Failure at Glycemic Inflection Points**:
   Persistence and trend extrapolation exhibit high phase lags at glycemic peaks (postprandial spikes) and nadirs (hypoglycemia troughs). Linear trend models project runaway decreases during falling glucose, requiring artificial hard clamping.
3. **Severe Degradation under High Glycemic Variability**:
   In unstable cohorts ($\text{CV} \ge 36\%$), baseline errors increase by $81\%$, indicating that linear approximations fail when homeostatic control is severely compromised.
4. **Poor Calibration on Rare Events**:
   Unweighted logistic models fail on severe acute hypoglycemia (F1 = 0.0), while class-weighted models suffer elevated false-positive rates due to the absence of expressive interaction terms.

---

## 2. Quantitative Performance Margins Required for Future ML/DL (P17+)

To prevent "complexity creep" and ensure that subsequent ML models provide genuine clinical value, the following minimum performance margins are formally established:

| Prediction Task | Baseline Reference Benchmark | Minimum ML Target (P17+) | Required Improvement Margin |
| :--- | :--- | :--- | :--- |
| **Track A 30m Glucose MAE** | $52.88\text{ mg/dL}$ (AR Model) | **$< 42.0\text{ mg/dL}$** | $\ge 20.0\%$ reduction in MAE |
| **Track A 60m Glucose MAE** | $53.64\text{ mg/dL}$ (Lasso) | **$< 40.0\text{ mg/dL}$** | $\ge 25.0\%$ reduction in MAE |
| **Track A Clarke EGA Zone A**| $27.3\text{--}36.0\%$ | **$> 70.0\%$** | $\ge 2\times$ increase in Zone A |
| **Track A Hypoglycemia AUROC**| $0.7483$ (L1 Logistic) | **$> 0.8500$** | $\ge +0.10$ AUROC margin |
| **Track A Hypoglycemia AUPRC**| $0.3267$ | **$> 0.5000$** | $\ge +0.17$ AUPRC margin |
| **Track B Readmission AUROC** | $0.6748$ (Class-Weighted Logistic) | **$> 0.7200$** | $\ge +0.045$ AUROC margin |
| **Track B Inpatient Severe Glycemia**| $0.7388$ (L1 Logistic) | **$> 0.8000$** | $\ge +0.06$ AUROC margin |

If future complex models (GBDTs, RNNs, Transformers) fail to exceed these thresholds on the frozen test partitions, they must be rejected in favor of the simpler baseline.
