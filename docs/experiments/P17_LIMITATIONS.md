# MIND-DM — Prompt 17 Boundaries, Technical Limitations & Research Protocol
**Document Identifier:** `DOC-P17-LIMITATIONS`  
**Prompt Stage:** Prompt 17/54  
**Status:** Approved & Implemented  
**Date:** November 2026  
**Authors:** Principal Machine Learning Engineer, Clinical Data Scientist, Biostatistician  

---

## 1. Algorithmic & Scope Limitations of Prompt 17

Prompt 17 focuses exclusively on the engineering, implementation, and benchmarking of **advanced traditional machine learning models** using XGBoost, CatBoost, and LightGBM. To maintain scientific reproducibility and strict separation of concerns across the 54-prompt roadmap, the following boundaries were strictly enforced:

### 1.1 Prohibition of Broad Hyperparameter Tuning
- **Current State:** Models executed with fixed, standard baseline hyperparameters ($M=150$ trees, $\eta=0.05$ learning rate, tree depth 4–5, subsampling 0.80).
- **Rationale:** Establishing un-tuned tree benchmarks isolates algorithmic inductive biases from hyperparameter search artifacts.
- **Roadmap Transition:** Systematic hyperparameter search (Bayesian optimization, Optuna, early stopping schedules, and regularization tuning) is allocated strictly to **Prompt 18**.

### 1.2 Exclusion of Deep Sequence Architectures
- **Current State:** Models operate on flattened tabular feature representations extracted from temporal sliding windows.
- **Exclusions:** Recurrent Neural Networks (LSTM, GRU), Gated Recurrent Units with Decay (GRU-D), Temporal Convolutional Networks (TCN), and Transformer attention architectures are strictly prohibited in P17.
- **Roadmap Transition:** Neural sequence learning is introduced in **Prompts 22–32**.

### 1.3 Exclusion of Meta-Ensemble Stacking
- **Current State:** XGBoost, CatBoost, and LightGBM are evaluated as independent standalone models.
- **Exclusions:** Super learners, weighted blending, and multi-tier meta-stacking are excluded.
- **Roadmap Transition:** Ensembling and meta-learning are scheduled for **Prompts 33–35**.

### 1.4 Post-Hoc Model Explainability
- **Current State:** Internal feature importance rankings (split frequency and gain) are extracted solely for pipeline verification.
- **Exclusions:** Full Game-Theoretic TreeSHAP, SHAP interaction values, and LIME local surrogates are prohibited in P17.
- **Roadmap Transition:** Dedicated clinical interpretability and explanation engines are developed in **Prompts 36–39**.

---

## 2. Dataset and Clinical Feasibility Limitations

### 2.1 Rigorously Blocked Tasks Under P17
In adherence to the **Report Truth Over Intent** invariant, tasks that lack clinical ground truth or valid longitudinal linkage were formally audited and marked as **BLOCKED**:

1. **`TASK_A3_L3` (Level 3 Hypoglycemia):** Requires clinical emergency department logs or third-party cognitive assistance documentation, which are unrecorded in ambulatory CGM datasets.
2. **`TASK_B1` & `TASK_B2` (Outpatient HbA1c Trajectory & Deterioration):** UCI 130 is an acute inpatient dataset without serial outpatient longitudinal visits. Synthesizing outpatient visits from episodic admissions violates clinical validity.
3. **`TASK_B5`, `TASK_B6`, `TASK_B7` (Incident MACE, DKD, and Retinopathy):** Lack post-discharge longitudinal EHR linkage and verified 12-month pre-index disease-free washout periods in UCI 130.

### 2.2 Cohort Size Constraints
- **Shanghai T1DM ($N=12$ individuals):** While providing high-frequency 15-minute sensor intervals, the small patient count increases sample variance in patient-clustered bootstrap confidence intervals.
- **UCI 130 ($N=101,766$ encounters):** Although statistically powered, it reflects 1999–2008 clinical practice patterns, which precede contemporary SGLT2 inhibitors and GLP-1 receptor agonists.

---

## 3. Operational & Clinical Safety Boundaries

1. **Decision Thresholds:** All binary event metrics are evaluated at unadjusted default thresholds ($p=0.50$). Decision curve analysis, clinical alert utility weighting, and cost-sensitive threshold optimization will be conducted in downstream operational stages.
2. **Physiological Clamping:** Glucose predictions are rigidly clamped to $[20.0, 600.0]\text{ mg/dL}$. While preventing unphysiological divergence, individual patient hypoglycemic unawareness requires personalized alarm thresholds.
