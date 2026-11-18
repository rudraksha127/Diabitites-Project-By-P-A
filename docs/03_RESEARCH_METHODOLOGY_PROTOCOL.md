# MIND-DM: Scientific Methodology & Experimental Protocol (DOC-03)

**Standard:** TRIPOD+AI, STROBE-ML, and PROBAST Risk of Bias Guidelines  
**Evaluation Standard:** Independent Patient-Level Disjoint Splitting (Seed 42: 70% Train, 15% Val, 15% Test)  
**Verification Method:** Bootstrap Resampling ($B=1,000$ iterations) for 95% Confidence Intervals  
**Temporal Integrity:** Strict Causal Index Time Guard ($t < t_{\text{index}}$, zero future sequence leakage)  

---

## 1. Dual-Track Experimental Architecture

The MIND-DM research platform evaluates clinical time-series phenomena across two complementary clinical tracks reflecting real-world clinical data granularities:

```mermaid
flowchart TD
    subgraph TRACK_A["Track A: Ambulatory CGM Continuous Telemetry"]
        A1["Shanghai T1D / T2D Cohorts\n(15-Minute Sensor Intervals)"] --> A2["Signal Quality & PISA Filtering"]
        A2 --> A3["Task A1: 60-Min Glucose Forecasting (Regression)\nTask A2: 60-Min Acute Hypoglycemia (Classification)"]
    end

    subgraph TRACK_B["Track B: Longitudinal Clinical EHR Records"]
        B1["UCI 130 US Hospitals & SYNTH_INDIA_T2D\n(Multivariate Inpatient & Outpatient)"] --> B2["Medication Ledger & Encounter Sequencing"]
        B2 --> B3["Task B1: 30-Day Hospital Readmission (Classification)\nTask B2: 90-Day Glycemic Deterioration (Classification)"]
    end

    TRACK_A --> C["Evaluation & Validation Suite\n(Discrimination, Calibration, Conformal Intervals, Clarke EGA)"]
    TRACK_B --> C
```

---

## 2. Inviolable Data Splitting & Leakage Prevention Protocol

A major methodological vulnerability in published medical machine learning literature is **patient data leakage**, where observations from the same individual appear across both training and test sets, artificially inflating predictive accuracy.

### 2.1 The Patient-Disjoint Partitioning Policy
To guarantee true prospective generalizability, MIND-DM enforces an inviolable patient-level partition:

$$\text{Patients}(\mathcal{D}_{\text{train}}) \cap \text{Patients}(\mathcal{D}_{\text{val}}) = \emptyset, \quad \text{Patients}(\mathcal{D}_{\text{train}}) \cap \text{Patients}(\mathcal{D}_{\text{test}}) = \emptyset$$

1. **Stratification Anchor:** Partitions are stratified across primary outcome prevalence (e.g., hypoglycemia event rate or readmission rate) and sex.
2. **Fixed Split Ratio:** **70% Training** ($n_{\text{train}}$), **15% Validation** ($n_{\text{val}}$ for early stopping and hyperparameter tuning), and **15% Held-Out Test** ($n_{\text{test}}$ for final audited reporting).
3. **Partition Manifest:** All experiment runs read fixed, cryptographically hashed JSON manifests (`data/manifests/V2-P23_SPLIT_MANIFEST.json`, SHA-256 verified) preventing random re-splitting.

### 2.2 Causal Index Time Guard
To prevent lookahead bias in longitudinal sequences:
- All features must be computed strictly prior to the index prediction time $t_{\text{index}}$.
- For any observation time $t$:
  
  $$\text{Feature Ingestion Condition: } t < t_{\text{index}}$$

- Target ground truth $y$ is computed strictly in the post-index horizon $[t_{\text{index}}, t_{\text{index}} + H]$.

---

## 3. Formal Scientific Hypotheses

The experimental evaluation tests five pre-registered hypotheses:

### Hypothesis 1: CGM Short-Horizon Forecasting Accuracy (Track A Regression)
$$\mathcal{H}_{1, 0}: \text{RMSE}_{\text{Tree/Deep}} \ge \text{RMSE}_{\text{AR}(4)} \quad \text{vs.} \quad \mathcal{H}_{1, 1}: \text{RMSE}_{\text{Tree/Deep}} < \text{RMSE}_{\text{AR}(4)}$$
- **Success Criterion:** Boosted decision trees (XGBoost) or deep recurrent models achieve $\text{RMSE} < 18.0\text{ mg/dL}$ on 60-minute ahead glucose forecasting, reducing error by $\ge 10\%$ over the best statistical baseline (AR-4: $19.84\text{ mg/dL}$, $p < 0.01$).

### Hypothesis 2: Acute Hypoglycemia Detection (Track A Classification)
$$\mathcal{H}_{2, 0}: \text{AUROC}_{\text{CatBoost}} \le 0.74 \quad \text{vs.} \quad \mathcal{H}_{2, 1}: \text{AUROC}_{\text{CatBoost}} > 0.74$$
- **Success Criterion:** CatBoost achieves $\text{AUROC} \ge 0.78$ and Brier Score $\le 0.09$ for predicting acute hypoglycemia ($< 70\text{ mg/dL}$) within a 60-minute lookahead window.

### Hypothesis 3: 30-Day Hospital Readmission Discrimination (Track B Inpatient)
$$\mathcal{H}_{3, 0}: \text{AUROC}_{\text{Boosted}} \le 0.65 \quad \text{vs.} \quad \mathcal{H}_{3, 1}: \text{AUROC}_{\text{Boosted}} > 0.65$$
- **Success Criterion:** Decision trees leveraging native missingness routing achieve $\text{AUROC} \ge 0.70$ on the UCI 130 cohort, statistically outperforming regularized logistic regression ($0.648$, $p < 0.01$).

### Hypothesis 4: Glycemic Deterioration Surveillance (Track B Outpatient)
$$\mathcal{H}_{4, 0}: \text{AUROC}_{\text{LightGBM}} \le 0.78 \quad \text{vs.} \quad \mathcal{H}_{4, 1}: \text{AUROC}_{\text{LightGBM}} > 0.78$$
- **Success Criterion:** Outpatient models fusing medication change signatures with historical laboratory trajectories achieve $\text{AUROC} \ge 0.82$ for predicting glycemic deterioration ($\text{HbA}_{1\text{c}} \ge 8.0\%$).

### Hypothesis 5: Non-Parametric Uncertainty Coverage (Cross-Cutting)
$$\mathcal{H}_{5, 0}: \text{Coverage}_{1-\alpha} < 0.88 \quad \text{vs.} \quad \mathcal{H}_{5, 1}: \text{Coverage}_{1-\alpha} \ge 0.88 \quad (\text{Nominal } 1-\alpha = 0.90)$$
- **Success Criterion:** Split-conformal calibration guarantees test set prediction interval coverage $\ge 89.0\%$ under non-stationary real-world shift.

---

## 4. Analytical Metrics & Validation Standards

| Domain | Primary Evaluation Metrics | Mathematical Formulation | Acceptance Threshold |
| :--- | :--- | :--- | :--- |
| **Regression Accuracy** | Root Mean Square Error (RMSE)<br>Mean Absolute Error (MAE) | $\text{RMSE} = \sqrt{\frac{1}{N}\sum_{i=1}^N (y_i - \hat{y}_i)^2}$ | $\text{RMSE} \le 18.0\text{ mg/dL}$ |
| **Clinical Safety** | Clarke Error Grid Analysis (EGA) | Percentage in Zones A + B (Clinically safe treatment decisions) | $\text{Zone A+B} \ge 98.0\%$<br>$\text{Zone A} \ge 85.0\%$ |
| **Classification Power** | Area Under ROC (AUROC)<br>Area Under Precision-Recall (AUPRC) | Numerical trapezoidal integration of ROC and PR curves | $\text{AUROC} \ge 0.78$<br>$\text{AUPRC} \ge 0.40$ (imbalanced) |
| **Probabilistic Calibration**| Brier Score<br>Expected Calibration Error (ECE) | $\text{ECE} = \sum_{m=1}^M \frac{\|B_m\|}{N} \|\text{acc}(B_m) - \text{conf}(B_m)\|$ | $\text{Brier} \le 0.10$<br>$\text{ECE} \le 0.05$ |
| **Decision Utility** | Net Benefit (DCA) | $\text{NB}(p_t) = \frac{\text{TP}}{N} - \frac{\text{FP}}{N}\left(\frac{p_t}{1-p_t}\right)$ | Positive net benefit across clinical threshold range $[0.05, 0.30]$ |
