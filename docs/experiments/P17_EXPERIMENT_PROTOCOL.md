# MIND-DM — Prompt 17 Experiment Protocol & Reproducibility Standard
**Document Identifier:** `DOC-P17-EXP-PROTOCOL`  
**Prompt Stage:** Prompt 17/54  
**Status:** Approved & Implemented  
**Date:** November 2026  
**Authors:** Principal Machine Learning Engineer, ML Experiment Design Architect  

---

## 1. Experimental Foundations & Cohort Splits

This protocol governs the training, validation, evaluation, and benchmark comparison of tree-based gradient boosting models under Prompt 17.

### 1.1 Data Partitioning & Leakage Prevention
All experiments utilize the immutable, patient-level splits frozen in Prompt 08:
- **Shanghai T1DM ($N=12$ patients):** Patient-stratified split (Train: 8, Validation: 2, Test: 2).
- **Shanghai T2DM ($N=100$ patients):** Patient-stratified split (Train: 70, Validation: 15, Test: 15).
- **UCI 130-US Diabetes ($N=71,518$ unique patients):** Patient-clustered split (Train: 70%, Validation: 15%, Test: 15%).
- **Invariant:** Zero patient overlap across Train, Validation, and Test partitions ($\text{Train} \cap \text{Val} = \emptyset, \; \text{Train} \cap \text{Test} = \emptyset, \; \text{Val} \cap \text{Test} = \emptyset$). All temporal windows and encounters from the same patient reside exclusively in a single split.

---

## 2. Model Training & Early Stopping Protocol

1. **Deterministic Random State:** All models, cross-validation generators, and subsamplers are initialized with `random_state = 42` (or `random_seed = 42`).
2. **Early Stopping Strategy:**
   - Training evaluates loss on the validation partition `(X_val, y_val)` at each boosting iteration.
   - If validation loss fails to improve for $E = 20$ consecutive iterations, training halts, and the model state corresponding to the optimal validation epoch is retained.
   - This prevents overfitting on training data while preserving out-of-fold generalization.
3. **Hyperparameter Standardization:**
   - In strict compliance with Prompt 17 boundaries, all algorithms execute using standardized baseline configurations ($M=150$ trees, $\eta=0.05$ learning rate, tree depth 4–5).
   - Automated hyperparameter searches (GridSearch, Optuna, Hyperband) are strictly prohibited until **Prompt 18**.

---

## 3. Evaluation & Patient-Clustered Statistical Inference

1. **Continuous Metrics (Track A Regression):**
   - Mean Absolute Error (MAE, $\text{mg/dL}$)
   - Root Mean Squared Error (RMSE, $\text{mg/dL}$)
   - Mean Squared Error (MSE, $\text{mg}^2/\text{dL}^2$)
   - Coefficient of Determination ($R^2$)
   - Median Absolute Error ($\text{mg/dL}$)
   - Clarke Error Grid Analysis (EGA): % in Zone A, % in Zone B, % in Zone A+B.
2. **Binary Classification Metrics (Track A & Track B):**
   - Area Under ROC Curve (AUROC)
   - Area Under Precision-Recall Curve (AUPRC)
   - Sensitivity (Recall) and Specificity
   - F1-Score and Balanced Accuracy
   - Brier Score Loss and Expected Calibration Error (ECE)
3. **Patient-Clustered Bootstrap Confidence Intervals:**
   - Conventional i.i.d. bootstrap overestimates confidence on longitudinal clinical sequences due to intra-patient correlation.
   - We execute patient-clustered bootstrap resampling ($B = 200$ resamples of entire patient trajectories), deriving empirical 95% confidence intervals $[\text{CI}_{2.5\%}, \text{CI}_{97.5\%}]$.
