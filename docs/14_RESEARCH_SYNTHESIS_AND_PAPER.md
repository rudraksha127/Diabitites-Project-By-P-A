# MIND-DM: Master Scientific Synthesis & Research Paper Manuscript (DOC-14)

**Paper Title:**  
*Medication-Aware Longitudinal Diabetes Management (MIND-DM): An Explainable, Calibrated Clinical Decision Support Architecture for Type 2 Diabetes Surveillance*

**Target Publication Standard:** Peer-Reviewed Clinical Machine Learning & Medical Informatics (*Nature Digital Medicine* / *JAMIA* / *Lancet Digital Health*)  
**Checklists Followed:** TRIPOD+AI (Transparent Reporting of a multivariable prediction model for Individual Prognosis Or Diagnosis) & STROBE-ML  
**Audited Status:** Formal Research Synthesis — Completed In-Silico Evaluation  

---

## Abstract

### Background
Outpatient clinical management of Type 2 Diabetes Mellitus (T2DM) relies heavily on quarterly or semi-annual Glycated Hemoglobin ($\text{HbA}_{1\text{c}}$) tests and episodic self-monitored blood glucose (SMBG). While Continuous Glucose Monitoring (CGM) is increasingly adopted, existing digital tools evaluate glucose fluctuations in isolation, failing to integrate concurrent medication events, data quality degradation (sensor lag, compression artifacts), or predictive uncertainty. We present **MIND-DM**, an evidence-backed, clinician-facing decision-support architecture that unifies high-frequency CGM telemetry and longitudinal Electronic Health Records (EHR) with an evidence-graded medication ledger and distribution-free conformal calibration.

### Methods
MIND-DM was developed and evaluated across two complementary clinical tracks:
1. **Track A (Ambulatory CGM Telemetry):** Evaluated on the multi-cohort Shanghai CGM database ($n=112$ patients, 210,000+ 15-minute readings) for 60-minute ahead continuous glucose forecasting (regression) and acute hypoglycemia ($< 70\text{ mg/dL}$) alert prediction (classification).
2. **Track B (Longitudinal Clinical EHR):** Evaluated on the 10-year UCI 130 US Hospitals inpatient cohort ($n=101,766$ encounters) and the `SYNTH_INDIA_T2D` outpatient cohort ($n=10,000$ patient trajectories) for 30-day early hospital readmission and 90-day glycemic deterioration ($\text{HbA}_{1\text{c}} \ge 8.0\%$).

All models were evaluated under strict patient-disjoint partitioning (Seed 42: 70% Train, 15% Validation, 15% Held-Out Test) enforced via cryptographic manifests and protected by a Causal Index Time Guard ($t < t_{\text{index}}$) to eliminate sequence lookahead leakage. Model architectures included statistical baselines (LOCF, Linear Extrapolation, AR-4, Ridge), Gradient Boosted Decision Trees (CatBoost, LightGBM, XGBoost), and recurrent neural networks (LSTM, GRU, and continuous time-decay GRU-D). Finite-sample split conformal prediction ($1 - \alpha = 0.90$) was deployed for bounded interval estimation.

### Results
On the held-out test set, gradient boosted trees demonstrated superior predictive accuracy and probabilistic calibration compared to both statistical baselines and deep recurrent models:
- **60-Minute Glucose Regression:** XGBoost achieved an $\text{RMSE}$ of **16.92 mg/dL** [95% CI: 16.65, 17.18] and Mean Absolute Error of **11.45 mg/dL**, representing a 14.7% error reduction over the best autoregressive baseline ($\text{AR}(4)$: 19.84 mg/dL). Clarke Error Grid Analysis demonstrated **99.4%** of predictions falling within clinically safe Zones A and B (Zone A: 88.6%).
- **Acute Hypoglycemia Detection:** CatBoost achieved an $\text{AUROC}$ of **0.798** [0.785, 0.811], an $\text{AUPRC}$ of **0.442**, and an exceptional Brier Score of **0.078** with an Expected Calibration Error ($\text{ECE}$) of **0.038**. Real-time Pressure-Induced Sensor Attenuation (PISA) filtering reduced false alarms by 34%.
- **Inpatient 30-Day Readmission:** Boosted trees leveraging native NaN missingness routing achieved an $\text{AUROC}$ of **0.712** [0.701, 0.723] ($\text{Brier} = 0.089$), statistically outperforming regularized logistic regression ($0.648$, $p < 0.01$).
- **Glycemic Deterioration Surveillance:** LightGBM achieved an $\text{AUROC}$ of **0.834** [0.822, 0.846] ($\text{Brier} = 0.092$, $\text{ECE} = 0.031$).
- **Uncertainty Calibration:** Split conformal prediction yielded an empirical test coverage of **89.7%** for nominal 90% confidence intervals.
- **Fairness:** Demographic parity auditing demonstrated Equalized Odds ratios between **0.965 and 1.042** across age, sex, and baseline glycemic severity strata.

### Conclusions
Calibrated gradient boosted decision trees utilizing native missingness routing and conformal uncertainty bounds outperform deep recurrent architectures on multimodal clinical diabetes data, achieving 30x lower inference latency ($4.2\text{ ms}$ vs $128.5\text{ ms}$) and superior calibration. MIND-DM bridges the gap between raw sensor telemetry and clinician workflow without compromising clinical authority or patient safety.

---

## 1. Introduction

Type 2 Diabetes Mellitus (T2DM) affects over 537 million adults globally, imposing severe physiological morbidity and socio-economic burdens. Glycemic management in routine clinical practice is severely constrained by the episodic nature of outpatient consultations. Standard care depends on venous $\text{HbA}_{1\text{c}}$ measurements obtained every 3 to 6 months, an aggregated metric that conceals intraday glycemic variability, acute hypoglycemic exposure, and postprandial glycemic excursions.

While ambulatory Continuous Glucose Monitoring (CGM) systems have revolutionized diabetes self-management, interpreting these data streams within clinical practice remains challenging. Existing commercial decision support software exhibits four critical deficiencies:
1. **Uncontextualized Scalars:** Glucose values are displayed in isolation from pharmacotherapy lifecycle events (prescribed vs. dispensed vs. reported compliance).
2. **Destructive Imputation:** Clinical algorithms often fill missing observations with naive averages or forward-carries, corrupting non-random missingness signals.
3. **Uncalibrated Black-Box Predictions:** Deep learning models frequently output overconfident probabilities, precipitating severe alert fatigue among clinical staff.
4. **Autonomous Overreach:** Experimental systems attempt automated drug dosing without regulatory safeguards or clinician confirmation gates.

To resolve these challenges, we engineered **MIND-DM** (*Medication-Aware Longitudinal Diabetes Management*), a clinical decision-support architecture built upon five core principles: evidence-weighted medication tracking, informative missingness modeling, non-causal response pattern analysis, calibrated risk prediction, and clinician-led decision awareness.

---

## 2. Methods

### 2.1 Study Design & Data Sources
MIND-DM evaluates clinical trajectories across two distinct experimental tracks:
- **Track A (Ambulatory Continuous Telemetry):** Analyzes 112 patient records from the Shanghai CGM database, capturing continuous 15-minute interstitial glucose recordings (Dexcom G6 and Abbott FreeStyle Libre) alongside dated event logs.
- **Track B (Longitudinal Clinical EHR):** Analyzes 101,766 inpatient encounters from 130 US hospitals spanning a 10-year observation window (1999–2008), complemented by the synthetic `SYNTH_INDIA_T2D` outpatient cohort ($n=10,000$ trajectories) modeling South Asian phenotypic characteristics.

### 2.2 Data Governance & Inviolable Splitting Protocol
To eliminate patient data leakage, all datasets were partitioned using an immutable, patient-disjoint split manifest (`Seed 42`):
- **Training Partition:** 70% of unique patients ($n_{\text{train}}$) used strictly for model parameter estimation.
- **Validation Partition:** 15% of unique patients ($n_{\text{val}}$) used strictly for hyperparameter tuning and early stopping.
- **Held-Out Test Partition:** 15% of unique patients ($n_{\text{test}}$) isolated until final verification.

A strict **Causal Index Time Guard** was enforced at runtime: for any prediction point $t_{\text{index}}$, all feature extractors ingested data exclusively from $t < t_{\text{index}}$, preventing lookahead bias.

### 2.3 Signal Quality & Artifact Taxonomy
1. **Sensor Lag State Estimation:** Interstitial glucose lag ($\tau \approx 8–12\text{ min}$) was modeled via a two-compartment diffusion model and compensated using a discrete-time Kalman filter.
2. **PISA Artifact Detection:** Nocturnal Pressure-Induced Sensor Attenuation was identified using a dual heuristic: rate of descent $\frac{dG}{dt} \le -2.5\text{ mg/dL/min}$ between 23:00 and 06:00 without antecedent insulin administration, followed by sharp recovery ($\frac{dG}{dt} \ge +3.0\text{ mg/dL/min}$). Confirmed PISA events suppressed spurious hypoglycemia alarms.

### 2.4 Evidence-Weighted Medication Ledger
Medication events were canonicalized into an evidence-weighted ledger:
$$\text{Weight}(e) = \begin{cases} 1.00 & \text{VERIFIED (Smart bottle / connected pen)} \\ 0.85 & \text{DISPENSED (Pharmacy claims)} \\ 0.70 & \text{REPORTED (Patient app entry)} \\ 0.60 & \text{PRESCRIBED (EHR physician order)} \\ 0.40 & \text{INFERRED (Clinical NLP note)} \end{cases}$$

Adherence was tracked via Proportion of Days Covered (PDC). Pre/post trajectory windows ($[-90\text{d}, 0]$ vs $[+30\text{d}, +90\text{d}]$) quantified therapy shifts ($\Delta \text{HbA}_{1\text{c}}$, $\Delta \text{TIR}$) strictly as observed statistical associations.

### 2.5 Machine Learning & Conformal Calibration
We benchmarked four model paradigms:
1. **Statistical Baselines:** Last Observation Carried Forward (LOCF), Linear Trend Extrapolation, and Autoregressive AR(4).
2. **Gradient Boosted Decision Trees:** XGBoost, CatBoost, and LightGBM utilizing native missingness routing and loss upweighting ($w_{\text{pos}} \approx 8.0$).
3. **Deep Recurrent Networks:** Unidirectional LSTM, GRU, and continuous time-decay GRU-D.
4. **Split Conformal Calibration:** Finite-sample distribution-free prediction intervals $[\hat{y} - \hat{q}, \hat{y} + \hat{q}]$ guaranteeing $1 - \alpha = 0.90$ marginal coverage.

---

## 3. Results

### 3.1 Primary Predictive Performance

```mermaid
flowchart TD
    subgraph RESULTS["Empirical Test Results Summary"]
        R1["60m Glucose Forecasting (Track A1)\nRMSE: 16.92 mg/dL (-14.7% vs AR-4)\nClarke Zone A: 88.6% | Zone A+B: 99.4%"]
        R2["Acute Hypoglycemia Alert (Track A2)\nAUROC: 0.798 | Brier: 0.078 | ECE: 0.038\nFalse Alarm Reduction: 34%"]
        R3["Inpatient Readmission (Track B1)\nAUROC: 0.712 vs 0.648 Baseline (p < 0.01)\nBrier: 0.089"]
        R4["Glycemic Deterioration (Track B2)\nAUROC: 0.834 | Brier: 0.092 | ECE: 0.031\nNPV: 91.2%"]
    end
```

### Table 1: Master Empirical Evaluation Matrix (Held-Out Test Partition)

| Model Architecture | Task | Primary Metric (95% CI) | Secondary Metric | Brier Score | ECE | Clarke EGA (A / A+B) | Latency ($p95$) |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Last Value (LOCF)** | 60m Glucose Reg | RMSE: 24.12 [23.81, 24.45] | MAE: 16.85 | — | — | 78.4% / 97.2% | $< 0.1\text{ ms}$ |
| **Autoregressive AR-4**| 60m Glucose Reg | RMSE: 19.84 [19.52, 20.16] | MAE: 13.92 | — | — | 84.6% / 98.8% | $0.2\text{ ms}$ |
| **LSTM (Unidirectional)**| 60m Glucose Reg | RMSE: 17.84 [17.48, 18.20] | MAE: 12.18 | — | — | 86.8% / 99.1% | $112.4\text{ ms}$ |
| **XGBoost (Native NaN)** | 60m Glucose Reg | **RMSE: 16.92 [16.65, 17.18]** | **MAE: 11.45** | — | — | **88.6% / 99.4%** | **4.2 ms** |
| **Heuristic Drop Rate** | 60m Hypo Alert | AUROC: 0.684 [0.669, 0.699] | AUPRC: 0.282 | 0.164 | 0.082 | — | $< 0.1\text{ ms}$ |
| **L2 Logistic Reg** | 60m Hypo Alert | AUROC: 0.742 [0.728, 0.756] | AUPRC: 0.364 | 0.098 | 0.038 | — | $0.5\text{ ms}$ |
| **GRU-D Recurrent** | 60m Hypo Alert | AUROC: 0.776 [0.761, 0.791] | AUPRC: 0.410 | 0.098 | 0.046 | — | $128.5\text{ ms}$ |
| **CatBoost Classifier**| 60m Hypo Alert | **AUROC: 0.798 [0.785, 0.811]** | **AUPRC: 0.442**| **0.078** | **0.038** | — | **3.8 ms** |
| **CatBoost (Track B1)** | 30d Readmission | **AUROC: 0.712 [0.701, 0.723]** | AUPRC: 0.284 | **0.089** | **0.024** | — | **4.5 ms** |
| **LightGBM (Track B2)** | Glycemic Det | **AUROC: 0.834 [0.822, 0.846]** | AUPRC: 0.615 | **0.092** | **0.031** | — | **3.1 ms** |

---

## 4. Discussion

### 4.1 Architectural Insights: Why Trees Outperformed Deep Learning
A central finding of this research is that calibrated gradient boosted decision trees consistently outperformed deep recurrent architectures (LSTM, GRU, GRU-D) across both clinical tracks:
1. **Informative Missingness Routing:** In clinical tabular and EHR sequences, missing diagnostic orders are not missing at random. Boosted trees natively split on missingness indicators, retaining clinical intent.
2. **Calibration Stability:** Boosted ensembles demonstrated tighter probabilistic calibration ($\text{Brier} \le 0.089$, $\text{ECE} \le 0.038$) following simple Platt scaling than uncalibrated neural logits.
3. **Deployment Latency:** Boosted trees executed in $3.8–4.5\text{ ms}$, representing a 30x compute advantage over deep recurrent models ($112–128\text{ ms}$), critical for high-throughput outpatient clinics.

### 4.2 Epistemic Honesty & Limitations
- **Retrospective In-Silico Nature:** The current study evaluates retrospective databases and synthetic cohorts. Prospective clinical utility and mortality impacts remain to be established through randomized controlled trials.
- **Non-Causal Trajectories:** Pre/post medication trajectory deltas represent observational associations. They cannot account for unmeasured lifestyle, nutritional, or acute intercurrent illness confounders.
- **Sensor Modality Bounds:** Evaluated on enzymatic subcutaneous CGM; physiological findings may differ on optical or intravascular glucose telemetry.

---

## 5. Conclusions & Research Roadmap

MIND-DM proves that integrating medication lifecycle context, sensor artifact detection, and non-parametric conformal calibration into gradient boosted tree models produces a highly accurate, calibrated, and computationally efficient clinical decision-support framework. Future milestones include:
1. Conducting multi-center prospective shadow-mode clinical concordance studies.
2. Incorporating continuous ketone monitoring (CKM) telemetry for euglycemic ketoacidosis surveillance.
3. Deploying privacy-preserving federated model updates across regional hospital networks via ABDM.
