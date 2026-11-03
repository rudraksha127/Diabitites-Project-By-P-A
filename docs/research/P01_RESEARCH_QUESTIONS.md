# MIND-DM: Research Questions, Scientific Hypotheses & Task Specifications
## Document ID: `P01_RESEARCH_QUESTIONS.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Programme Stage:** Prompt 01 of 54 — Research Scope, Objectives & Experimental Boundaries  
**Document Version:** 1.0.0  
**Status:** Approved Scientific Foundation  
**Companion Documents:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md) | [P01_DATASET_STRATEGY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DATASET_STRATEGY.md) | [P01_DECISION_LOG.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DECISION_LOG.md) | [P01_ACCEPTANCE_CRITERIA.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_ACCEPTANCE_CRITERIA.md)

---

## 1. Research Questions (RQ1 – RQ7) & Formal Hypotheses

The research programme addresses seven overarching scientific questions, rigorously partitioned by operational track:

```
+--------------------------------------------------------------------------------------------------+
|                                  RESEARCH QUESTIONS BY TRACK                                     |
+--------------------------------------------------------------------------------------------------+
| RQ1: Missingness & Irregularity Representation       -->   [Track A: CGM]     [Track B: EHR]      |
| RQ2: Noise & Artefact vs Clinical Event Discrimination-->   [Track A: CGM]                         |
| RQ3: Model Benchmarking under Quality Heterogeneity  -->   [Track A: CGM]     [Track B: EHR]      |
| RQ4: Value of Time/Missingness-Aware Representations -->   [Track A: CGM]                         |
| RQ5: Incremental Value of Longitudinal Medication    -->                      [Track B: EHR]      |
| RQ6: Uncertainty Quantification & Calibration Shift  -->   [Track A: CGM]     [Track B: EHR]      |
| RQ7: Actionable, Timestamped Early-Warning Signals   -->   [Track A: CGM]     [Track B: EHR]      |
+--------------------------------------------------------------------------------------------------+
```

### RQ1. Representation of Missing & Irregular Clinical Observations
> **Question:** How can missing and irregular clinical observations be represented without losing critical temporal signals (such as observation rate as an informative indicator)?

- **Track A (High-Frequency CGM):**
  - *Context:* CGM streams suffer from sensor warmup dropouts (typically 1–2 hours upon sensor insertion), Bluetooth transmission packet losses, and sensor displacements.
  - *Hypothesis $H1.1_A$:* Continuous-time models (e.g., Neural Ordinary Differential Equations [Neural ODEs] or continuous-time gated recurrent networks with exponential decay, such as GRU-D) provide significantly lower trajectory reconstruction error and post-gap prediction error compared to naive forward-fill or linear interpolation when gaps exceed 15 minutes.
  - *Hypothesis $H1.2_A$:* Explicit binary missingness indicators paired with elapsed-time decay features ($\Delta t$) prevent artificial rate-of-change distortions ($dG/dt$) that otherwise induce false-positive trend alarms.
- **Track B (Longitudinal Ambulatory EHR):**
  - *Context:* Electronic Health Records feature highly irregular encounter intervals (e.g., visits occurring at 1 month, 3 months, or 9 months) where the timing and frequency of clinical encounters are not missing at random (MNAR).
  - *Hypothesis $H1.1_B$:* Encoding encounter intensity (inter-visit duration $\Delta t_{visit}$, rolling count of clinical contacts) yields statistically significant predictive signal regarding metabolic instability, outperforming models assuming uniform discrete temporal steps.

---

### RQ2. Discrimination of Noise & Sensor Artefacts from Clinical Events
> **Question:** How can measurement noise and sensor artefacts be distinguished from genuine clinically important readings?

- **Applicability:** Exclusively **Track A (CGM Time-Series)**.
- *Context:* CGM sensors measure interstitial fluid glucose via enzymatic glucose oxidase reactions. They are vulnerable to mechanical compression (e.g., nocturnal Pressure-Induced Sensor Attenuation [PISA], where sleeping on the sensor compresses local capillaries, causing an artificial steep glucose plummet mimicking acute hypoglycemia) and transient sensor detachment/noise.
- *Hypothesis $H2.1_A$:* A physiologically constrained multi-scale filter (combining localized rate-of-change limits $|dG/dt| > 4.0\text{ mg/dL/min}$, curvature constraints $d^2G/dt^2$, and wavelet packet decomposition) can classify PISA compression artefacts from genuine neuroglycopenic hypoglycemia with an AUPRC exceeding $0.85$, preventing inappropriate carbohydrate consumption alerts.
- *Hypothesis $H2.2_A$:* Supplying raw, uncurated sensor streams without artefact discrimination inflates false-positive hypoglycemic alerts by $\ge 30\%$, severely degrading user trust and inducing alert fatigue.

---

### RQ3. Model Performance under Data-Quality Heterogeneity
> **Question:** Which baseline statistical and machine learning approaches perform reliably under varying data-quality tiers (complete vs. moderately noisy vs. severely degraded)?

- **Track A (CGM):**
  - *Hypothesis $H3.1_A$:* While deep sequence architectures (PatchTST, iTransformer, Temporal Convolutional Networks [TCN]) outperform linear autoregressive baselines (ARIMA, Auto-AR) on clean, uninterrupted CGM benchmarks, gradient-boosted decision trees (LightGBM/XGBoost) trained on lag-engineered summary statistics exhibit superior robustness and lower variance when missingness exceeds $20\%$.
- **Track B (EHR):**
  - *Hypothesis $H3.1_B$:* In sparse longitudinal EHR, regularized linear models (ElasticNet) and gradient-boosted trees remain competitive with or surpass deep recurrent architectures (LSTM, Transformer-based EHR models) unless pre-trained on large-scale multi-center cohorts ($\ge 50,000$ patient trajectories).

---

### RQ4. Incremental Value of Time- and Missingness-Aware Architectures
> **Question:** Do missingness-aware and time-aware representations improve future glucose prediction compared to standard imputation followed by standard forecasting models?

- **Applicability:** Primary focus on **Track A (CGM)** with cross-cutting implications for Track B.
- *Context:* Standard pipelines conventionally perform mean imputation, linear interpolation, or spline fitting before feeding data into standard LSTMs or Transformers.
- *Hypothesis $H4.1_A$:* Architectures natively integrating temporal irregular encodings (e.g., Continuous Time Recurrent Units, Multi-Time-Attention networks, or Time2Vec) achieve a statistically significant reduction in Root Mean Squared Error (RMSE) at 30- and 60-minute prediction horizons ($p < 0.01$ via Wilcoxon signed-rank test across patient folds) compared to two-stage "impute-then-forecast" pipelines.

---

### RQ5. Incremental Predictive Value of Medication History in T2D
> **Question:** Does structured longitudinal medication history provide incremental predictive value for future glycemic deterioration in Type 2 Diabetes over laboratory history alone?

- **Applicability:** Exclusively **Track B (Longitudinal T2D Intelligence)**.
- *Context:* Current outpatient glycemic risk assessments frequently rely solely on historical laboratory $\text{HbA}_{1c}$ trends and demographic variables, ignoring pharmacotherapeutic treatment dynamics.
- *Hypothesis $H5.1_B$:* Incorporating structured longitudinal medication vectors (representing drug classes, multi-drug combinations, dosage escalation, and treatment switching) yields a statistically significant increase in Area Under the Receiver Operating Characteristic (AUROC) and Average Precision (AUPRC) for predicting 6-month and 12-month glycemic deterioration ($\Delta \text{HbA}_{1c} \ge 0.5\%$ or threshold crossing) over baseline models restricted to lab trajectories alone ($\Delta \text{AUROC} \ge 0.04$, $p < 0.001$).
- *Hypothesis $H5.2_B$:* Distinguishing between medication possession/prescription vs. documented adherence proxies mitigates confounding by treatment change in longitudinal EHR risk trajectories.

---

### RQ6. Model Uncertainty Estimation & Calibration under Distribution Shift
> **Question:** How can model uncertainty and calibration be reliably evaluated and maintained under clinical distribution shift?

- **Track A & Track B:**
  - *Context:* Distribution shift occurs across sensor manufacturers, patient clinical phenotype changes (e.g., intercurrent infection, corticosteroid administration, pregnancy), and cross-institutional healthcare settings.
  - *Hypothesis $H6.1_{A/B}$:* Split conformal prediction and deep evidential regression produce well-calibrated $90\%$ prediction intervals across in-distribution test folds (empirical coverage $90\% \pm 1.5\%$), but coverage drops significantly under cross-dataset external validation unless dynamic temperature scaling or adaptive conformal recalibration is applied.
  - *Hypothesis $H6.2_{A/B}$:* Estimating epistemic uncertainty (via Monte Carlo Dropout, Deep Ensembles, or Evidential neural networks) enables effective *selective prediction* (abstention/rejection), allowing the system to flag "unreliable predictions" and suppress dangerous warnings when data quality is compromised.

---

### RQ7. Conversion of Continuous Risk into Actionable, Timestamped Early Warnings
> **Question:** How can continuous predictions and risk scores be converted into actionable, timestamped early-warning indicators that minimize false-alert burden while ensuring adequate clinical lead time?

- **Track A (Acute Warnings):**
  - *Hypothesis $H7.1_A$:* An alert triggering mechanism incorporating both predicted glucose level, rate-of-fall ($dG/dt$), and predictive uncertainty achieves an effective clinical warning lead time $\ge 20\text{ minutes}$ prior to hypoglycemia onset ($<70\text{ mg/dL}$) while reducing false alert rates by $\ge 35\%$ compared to static threshold crossing.
- **Track B (Longitudinal Deterioration Warnings):**
  - *Hypothesis $H7.1_B$:* A risk-escalation tiered warning system (Green: Stable; Amber: Review at Next Routine Encounter; Red: Proactive Outreach Required) calibrated to clinical workload thresholds reduces clinician review burden while identifying at least $80\%$ of deteriorating patients 3 to 6 months prior to confirmed $\text{HbA}_{1c}$ escalation.

---

## 2. Prediction Task Specifications (Tasks A – E)

The system formally dissociates five distinct prediction tasks to avoid metric contamination, leakage, and clinical ambiguity:

```
+--------------------------------------------------------------------------------------------------+
|                                    PREDICTION TASKS IN MIND-DM                                   |
+--------------------------------------------------------------------------------------------------+
| TASK A: CGM Short-Horizon Glucose Forecasting              --> Track A [Regression]              |
| TASK B: Acute Hypoglycemic / Hyperglycemic Event Detection --> Track A [Classification]          |
| TASK C: Longitudinal T2D Glycemic Deterioration            --> Track B [Classification / Surv]   |
| TASK D: Long-Term Microvascular & Macrovascular Risk       --> Track B [Exploratory Survival]    |
| TASK E: Data-Quality, Sensor Integrity & Uncertainty Gate  --> Tracks A & B [Metacognitive QA]  |
+--------------------------------------------------------------------------------------------------+
```

---

### Task A: Short-Horizon Glucose Forecasting (Regression)
- **Primary Research Track:** Track A (CGM Time-Series).
- **Target Population:** Individuals with Type 1 or Type 2 Diabetes utilizing continuous glucose monitors in ambulatory or monitored settings.
- **Input Variables:**
  - Historical CGM glucose sequence: $G_{t_0 - W_{in} + 1 : t_0}$ at 5-minute intervals.
  - First and second numerical temporal derivatives: $\Delta G(t) = G(t) - G(t-1)$, $\Delta^2 G(t)$.
  - Time-of-day encoding: $\sin(2\pi h / 24)$, $\cos(2\pi h / 24)$.
  - Missingness mask $M(t) \in \{0, 1\}$ and time-since-last-measurement $\Delta t$.
  - Auxiliary signals (where documented): Meal/carbohydrate bolus, insulin administration, physical activity tags.
- **Prediction Timestamp (Index Time $t_0$):** Any valid timestamp $t_0$ where the preceding window satisfies minimum continuity criteria.
- **Historical Look-Back Window ($W_{in}$):**
  - Baseline standard: $W_{in} = 2\text{ hours}$ (24 steps at 5-minute sampling).
  - Extended memory ablation: $W_{in} = 4\text{ hours}$ (48 steps) and $W_{in} = 12\text{ hours}$ (144 steps).
- **Forecast Horizons ($H$):**
  - Primary: $\tau = 30\text{ minutes}$ (6 steps forward).
  - Intermediate: $\tau = 45\text{ minutes}$ (9 steps forward).
  - Extended: $\tau = 60\text{ minutes}$ (12 steps forward).
- **Target / Outcome Definition:** Continuous interstitial glucose concentration $G(t_0 + \tau) \in \mathbb{R}^+$ (measured in $\text{mg/dL}$; converted from $\text{mmol/L}$ where necessary: $1\text{ mmol/L} = 18.0182\text{ mg/dL}$).
- **Inclusion Criteria:**
  - Ambulatory CGM records with identifiable patient ID.
  - Sensor active for $\ge 72\text{ consecutive hours}$.
  - At least $70\%$ valid data in the candidate window.
- **Exclusion Criteria:**
  - Complete sensor failure or gap $\ge 120\text{ minutes}$ immediately preceding $t_0$.
  - Physically non-viable readings: $G < 20\text{ mg/dL}$ or $G > 600\text{ mg/dL}$ (unless verified by clinical reference).
- **Required Data Availability:** Minimum 24 steps ($2\text{ hours}$) of historical sensor history with no continuous gap exceeding 30 minutes in the final hour before $t_0$.
- **Potential Confounders:** Unannounced meals, unrecorded rescue carbohydrates, unrecorded bolus insulin, physical exertion, sensor warmup drift.
- **Evaluation Metrics:**
  - Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), Mean Absolute Relative Difference (MARD).
  - Clarke Error Grid Analysis (CEGA) — percentage of points in Zone A and Zone B.
  - Parkes (Consensus) Error Grid Analysis (PEGA) — percentage in Zone A and Zone B.
- **Validation Strategy:** Patient-level stratified split (Train $70\%$, Validation $15\%$, Test $15\%$). Leave-No-Patient-Out cross-validation; zero temporal leakage across train and test partitions.

---

### Task B: Acute Glucose-Event Classification (Probability Estimation)
- **Primary Research Track:** Track A (CGM Time-Series).
- **Target Population:** Same as Task A.
- **Input Variables:** Identical feature vector to Task A.
- **Prediction Timestamp ($t_0$):** Point of risk evaluation.
- **Historical Look-Back Window ($W_{in}$):** $W_{in} = 2\text{ to }4\text{ hours}$.
- **Forecast Horizons ($H$):** Event occurrence within the window $[t_0, t_0 + \tau_{event}]$ where $\tau_{event} \in \{30, 60\}\text{ minutes}$.
- **Target / Outcome Definitions:**
  > [!NOTE]
  > **Clinical Guidelines Reference:** Glycemic definitions follow the International Consensus on Time in Range and ADA Standards of Care (2024/2026).
  - **Level 1 Hypoglycemia:** Any occurrence of $G(t) < 70\text{ mg/dL}$ ($< 3.9\text{ mmol/L}$) sustained for $\ge 15\text{ minutes}$.
  - **Level 2 (Clinically Important) Hypoglycemia:** Any occurrence of $G(t) < 54\text{ mg/dL}$ ($< 3.0\text{ mmol/L}$) sustained for $\ge 15\text{ minutes}$.
  - **Level 1 Hyperglycemia:** Any occurrence of $G(t) > 180\text{ mg/dL}$ ($> 10.0\text{ mmol/L}$) sustained for $\ge 30\text{ minutes}$.
  - **Level 2 Hyperglycemia:** Any occurrence of $G(t) > 250\text{ mg/dL}$ ($> 13.9\text{ mmol/L}$) sustained for $\ge 30\text{ minutes}$.
- **Inclusion & Exclusion Criteria:** Identical to Task A. Patient must be in an euglycemic state at $t_0$ ($70 \le G(t_0) \le 180\text{ mg/dL}$) for onset prediction tasks (to avoid trivial detection of ongoing events).
- **Potential Confounders:** Nocturnal compression artefacts (PISA), sensor lag, post-exercise delayed hypoglycemia.
- **Evaluation Metrics:**
  - Sensitivity (Recall), Specificity, Precision (Positive Predictive Value), F1-Score.
  - Area Under the Receiver Operating Characteristic (AUROC).
  - Area Under the Precision-Recall Curve (AUPRC) — designated as primary discriminator due to low event prevalence.
  - Brier Score and Expected Calibration Error (ECE).
- **Validation Strategy:** Patient-level grouped split with temporal chronological holdouts.

---

### Task C: Longitudinal Glycemic Deterioration in T2D
- **Primary Research Track:** Track B (Longitudinal T2D Intelligence).
- **Target Population:** Adults ($\ge 18\text{ years}$) with confirmed Type 2 Diabetes managed in outpatient/ambulatory settings.
- **Input Variables:**
  - Longitudinal $\text{HbA}_{1c}$ sequence over the look-back window.
  - Fasting plasma glucose, serum creatinine, eGFR, lipid profile (LDL, HDL, Triglycerides, Total Cholesterol).
  - Systolic and diastolic blood pressure, BMI, age, sex.
  - Structured medication history: Cumulative duration, dosage transitions, and class presence (Metformin, SGLT2i, GLP-1 RA, DPP-4i, Sulfonylurea, TZD, Insulin).
  - Encounter intensity metrics: Number of primary care/specialist visits in the preceding 12 months.
- **Prediction Timestamp / Index Date ($t_{index}$):** Date of a documented clinical encounter with a valid baseline $\text{HbA}_{1c}$ measurement.
- **Historical Look-Back Window ($W_{in}$):**
  - Minimum: $12\text{ months}$ preceding $t_{index}$.
  - Preferred: $24\text{ months}$ preceding $t_{index}$.
- **Forecast Horizon ($H$):**
  - Primary: $6\text{ months}$ ($180\text{ days} \pm 45\text{ days}$).
  - Secondary: $12\text{ months}$ ($365\text{ days} \pm 60\text{ days}$).
- **Target / Outcome Definition:**
  > [!WARNING]
  > **Clinical Threshold Advisory:** The following operational definition represents the candidate protocol and is marked for formal review and sign-off by the clinical advisory panel.
  - *Candidate Primary Outcome (Continuous Escalation):* An absolute increase in $\text{HbA}_{1c} \ge 0.5\%$ ($\ge 5.5\text{ mmol/mol}$) from baseline to the target window.
  - *Candidate Secondary Outcome (Threshold Crossing):* Baseline $\text{HbA}_{1c} < 7.0\%$ ($< 53\text{ mmol/mol}$) escalating to $\text{HbA}_{1c} \ge 8.0\%$ ($\ge 64\text{ mmol/mol}$) at follow-up.
- **Inclusion Criteria:**
  - Diagnosed T2D prior to $t_{index}$.
  - At least two documented $\text{HbA}_{1c}$ measurements separated by $\ge 90\text{ days}$ during the look-back window.
  - Valid follow-up $\text{HbA}_{1c}$ measurement within the target forecast window.
- **Exclusion Criteria:**
  - Diagnosed Type 1 Diabetes, secondary diabetes (e.g., pancreatitis), or gestational diabetes.
  - Conditions invalidating $\text{HbA}_{1c}$ accuracy: End-stage renal disease (ESRD on dialysis), severe hemoglobinopathies (e.g., sickle cell disease, thalassemia), recent blood transfusion ($<90\text{ days}$).
- **Required Data Availability:** Baseline $\text{HbA}_{1c}$, at least one prior $\text{HbA}_{1c}$, medication history for $\ge 12\text{ months}$, and confirmed outcome lab.
- **Potential Confounders:** Lifestyle intervention changes, acute severe medical illness, steroid administration, confounding by indication (intensifying medication because the patient is deteriorating).
- **Evaluation Metrics:**
  - AUROC, AUPRC, Sensitivity, Specificity, Brier Score.
  - Decision Curve Analysis (Net Benefit across clinical decision thresholds).
- **Validation Strategy:** Multi-site train/test split or stratified patient-level 5-fold cross-validation with complete temporal isolation.

---

### Task D: Long-Term Microvascular & Macrovascular Complication Risk (Exploratory)
- **Primary Research Track:** Track B (Longitudinal T2D Intelligence — Gated Stage).
- **Target Population:** Longitudinal T2D cohort with extended multi-year follow-up ($\ge 3\text{ to }5\text{ years}$).
- **Input Variables:** Comprehensive clinical, laboratory, medication, comorbidity (Elixhauser/Charlson index), and socioeconomic covariates.
- **Prediction Timestamp ($t_{index}$):** Cohort qualification date.
- **Historical Look-Back Window:** $24\text{ to }36\text{ months}$.
- **Forecast Horizon:** $3\text{ years}$ and $5\text{ years}$.
- **Target / Outcome Definitions (Independent Sub-tasks):**
  1. *Diabetic Kidney Disease (DKD) Progression:* Sustained $\ge 30\%$ decline in eGFR from baseline, or progression to eGFR $< 30\text{ mL/min/1.73m}^2$, or progression from normoalbuminuria to macroalbuminuria ($\text{UACR} > 300\text{ mg/g}$).
  2. *Diabetic Retinopathy (DR) Progression:* Incident documented non-proliferative/proliferative diabetic retinopathy (ICD-10 codes E11.31–E11.35) or requiring panretinal photocoagulation / anti-VEGF therapy.
  3. *Major Adverse Cardiovascular Events (MACE):* Composite endpoint of acute myocardial infarction, ischemic stroke, or cardiovascular mortality.
- **Inclusion & Exclusion Criteria:**
  - Must be free of the target outcome at baseline ($t_{index}$).
  - Must have documented regular surveillance (e.g., annual eGFR/UACR for kidney task; documented eye examinations for retinopathy).
- **Required Data Availability:** Multi-year longitudinal follow-up with documented outcome events or verified non-informative censoring.
- **Potential Confounders:** Age, baseline microvascular disease, smoking status, antihypertensive therapy (ACEi/ARB), statin therapy, loss to follow-up.
- **Evaluation Metrics:**
  - Time-dependent Concordance Index (C-index).
  - Time-dependent Cumulative/Dynamic AUROC.
  - Brier Score at 3 and 5 years.
- **Validation Strategy:** Landmark analysis or Cox proportional hazards / DeepSurv framework evaluated under cross-validation.

---

### Task E: Data-Quality, Sensor Integrity & Uncertainty Assessment
- **Primary Research Track:** Cross-Cutting (Track A & Track B Metacognitive Layer).
- **Target Population:** All data windows presented to Task A, B, C, or D.
- **Input Variables:** Missingness frequency, continuous gap duration, noise variance, rate-of-change anomalies, out-of-distribution (OOD) distance metrics.
- **Prediction Timestamp:** Real-time at every inference invocation.
- **Target / Outcome Definition:**
  - *Binary Metacognitive Decision:* Yield a valid prediction vs. Abstain / Trigger Quality Alarm.
  - *Quality Tier Classification:* Tier 1 (High Reliability), Tier 2 (Moderate Uncertainty — widened confidence intervals), Tier 3 (Unreliable / Insufficient Evidence — output suppressed, sensor check requested).
- **Evaluation Metrics:**
  - Abstention accuracy, Out-of-Distribution detection AUROC, Calibration curve slope/intercept under corrupted inputs.
- **Validation Strategy:** Synthetic corruption experiments (injected dropout, noise, packet drop) and empirical out-of-cohort evaluation.

---

## 3. Clinical Threshold Notation Ledger

The following table documents all empirical and clinical thresholds utilized across MIND-DM, indicating clinical guidance basis and approval status:

| Parameter / Threshold | Proposed Value | Source / Standard | Approval Status |
| :--- | :--- | :--- | :--- |
| **Level 1 Hypoglycemia** | $< 70\text{ mg/dL}$ ($3.9\text{ mmol/L}$) | ADA Standards of Care / Int. Consensus on TIR | **Clinically Established** |
| **Level 2 Hypoglycemia** | $< 54\text{ mg/dL}$ ($3.0\text{ mmol/L}$) | ADA Standards of Care / Int. Consensus on TIR | **Clinically Established** |
| **Level 1 Hyperglycemia** | $> 180\text{ mg/dL}$ ($10.0\text{ mmol/L}$) | ADA Standards of Care / Int. Consensus on TIR | **Clinically Established** |
| **Level 2 Hyperglycemia** | $> 250\text{ mg/dL}$ ($13.9\text{ mmol/L}$) | ADA Standards of Care / Int. Consensus on TIR | **Clinically Established** |
| **CGM Rate-of-Change Limit** | $|dG/dt| > 4.0\text{ mg/dL/min}$ | Physiological maximum glucose flux kinetics | **Candidate — Requires Clinical Panel Sign-off** |
| **CGM Sensor Lag Offset** | $10\text{ minutes}$ (range: 5–15 min) | Interstitial-to-capillary diffusion kinetics | **Empirical Default — To Be Calibrated** |
| **HbA1c Deterioration Delta** | $\Delta \text{HbA}_{1c} \ge 0.5\%$ ($5.5\text{ mmol/mol}$) | Minimum clinically meaningful change (UKPDS) | **Candidate — Requires Clinical Panel Sign-off** |
| **Sustained Glycemic Failure** | $\text{HbA}_{1c} \ge 8.0\%$ ($64\text{ mmol/mol}$) | ADA treatment intensification benchmark | **Clinically Established Guideline** |
| **DKD eGFR Decline Threshold** | $\ge 30\%$ decline over 3 years | KDIGO Clinical Practice Guideline for CKD | **Clinically Established** |
| **Warning Lead Time Target** | $\ge 20\text{ minutes}$ pre-hypoglycemia | Human reaction and oral carbohydrate absorption time | **Candidate — Requires Clinical Panel Sign-off** |
| **Alert Density Ceiling** | $\le 2.0\text{ alerts per patient-day}$ | Human factors & alert fatigue prevention | **Candidate — Requires Human Factors Sign-off** |
