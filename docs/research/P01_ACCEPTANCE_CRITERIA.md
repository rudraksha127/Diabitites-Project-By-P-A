# MIND-DM: Acceptance Criteria & Experimental Methodology Pipeline
## Document ID: `P01_ACCEPTANCE_CRITERIA.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Programme Stage:** Prompt 01 of 54 — Research Scope, Objectives & Experimental Boundaries  
**Document Version:** 1.0.0  
**Status:** Approved Scientific Foundation  
**Companion Documents:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_RESEARCH_QUESTIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_QUESTIONS.md) | [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md) | [P01_DATASET_STRATEGY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DATASET_STRATEGY.md) | [P01_DECISION_LOG.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DECISION_LOG.md)

---

## 1. Experimental Sequence & Dependency DAG (Stages 1 – 14)

The MIND-DM research programme is structured into a rigorous 14-stage experimental progression. Each stage is strictly gated: no downstream stage may commence until its upstream dependencies have satisfied all scientific acceptance criteria.

```mermaid
flowchart TD
    S01["Stage 01: Dataset Identification & Verification"] --> S02["Stage 02: Data Feasibility & Cohort Compatibility"]
    S02 --> S03["Stage 03: Data Preprocessing & Harmonization"]
    S03 --> S04["Stage 04: Missingness & Irregularity Analysis"]
    S04 --> S05["Stage 05: Baseline Statistical & ML Models"]
    S05 --> S06["Stage 06: Deep Sequence & Recurrent Models"]
    S06 --> S07["Stage 07: Transformer & Continuous-Time Models"]
    S07 --> S08["Stage 08: Ensembles & Multi-Modal Stacking"]
    S08 --> S09["Stage 09: Calibration & Conformal Uncertainty"]
    S09 --> S10["Stage 10: Explainable AI & Temporal Attribution"]
    S10 --> S11["Stage 11: Actionable Early-Warning Generation"]
    S11 --> S12["Stage 12: Risk Escalation & Clinician Review"]
    S12 --> S13["Stage 13: Clinician & Patient Dashboard Integration"]
    S13 --> S14["Stage 14: End-to-End Validation & Stress Testing"]
```

---

## 2. Stage-by-Stage Prerequisites & Acceptance Gates

The following table establishes the mandatory acceptance gates for each stage across the development programme:

| Stage ID & Name | Required Prerequisites | Core Scientific Deliverables | Mandatory Acceptance Criteria |
| :--- | :--- | :--- | :--- |
| **Stage 01: Dataset Identification & Verification** | Approved Research Scope (`P01`) | Candidate dataset provenance audit, licensing verification, integrity hash checks. | All candidate files verified against original publications; zero ungrounded datasets; licenses audited. |
| **Stage 02: Data Feasibility & Cohort Compatibility** | Stage 01 Sign-off | Cohort inclusion/exclusion execution, demographic profiling, missingness summary. | Minimum required cohort sample sizes achieved; cohort attrition documented via PRISMA/CONSORT flow diagrams. |
| **Stage 03: Data Preprocessing & Harmonization** | Stage 02 Sign-off | Unit normalization ($\text{mg/dL}$, $\text{mmol/mol}$), LOINC/ATC code mappings, temporal alignment. | Zero unit contamination; patient-level isolated preprocessing scalers (no test leakage). |
| **Stage 04: Missingness & Irregularity Analysis** | Stage 03 Sign-off | Missingness mechanism characterization (MCAR/MAR/MNAR tests), gap distribution profiling. | Identification of informative missingness patterns; continuous gap duration bounds established. |
| **Stage 05: Baseline Statistical & ML Models** | Stage 04 Sign-off | Linear models (ARIMA, ElasticNet), Tree ensembles (LightGBM, Random Forest). | Rigorous baseline benchmarks established on clean and degraded data splits. |
| **Stage 06: Deep Sequence & Recurrent Models** | Stage 05 Sign-off | LSTM, GRU, TCN, GRU-D architectures evaluated across prediction horizons. | Demonstrates statistically significant improvement over Stage 05 baselines on continuous series. |
| **Stage 07: Transformer & Continuous-Time Models** | Stage 06 Sign-off | PatchTST, iTransformer, Neural ODE models with irregular time embeddings. | Evaluation of computational complexity vs. marginal predictive gain over recurrent architectures. |
| **Stage 08: Ensemble & Multi-Modal Stacking** | Stage 07 Sign-off | Heterogeneous ensemble frameworks combining trees, neural networks, and domain rules. | Superior generalizability across patient holdout folds without variance explosion. |
| **Stage 09: Calibration & Conformal Uncertainty** | Stage 08 Sign-off | Temperature scaling, deep evidential learning, split conformal prediction intervals. | Expected Calibration Error (ECE) $\le 0.05$; conformal prediction coverage $\ge 90\%$ at nominal $\alpha=0.10$. |
| **Stage 10: Explainable AI & Temporal Attribution** | Stage 09 Sign-off | Dynamic SHAP, Temporal Integrated Gradients, attention weight audits. | Explanations pass stability tests under infinitesimal noise; clinical face-validity confirmed by endocrinology review. |
| **Stage 11: Actionable Early-Warning Generation** | Stage 10 Sign-off | Alert threshold optimization, warning lead-time benchmarking, alert density control. | Warning lead time $\ge 20\text{ min}$ for hypoglycemia; alert density $\le 2.0\text{ alerts/day}$ to prevent alert fatigue. |
| **Stage 12: Risk Escalation & Clinician Review** | Stage 11 Sign-off | Multi-tier triage protocol (Green/Amber/Red), human-in-the-loop review workflow. | Zero autonomous prescription changes; all escalation paths require licensed clinician sign-off. |
| **Stage 13: Dashboard Integration** | Stage 12 Sign-off | Clinician and patient UI wireframes/components displaying calibrated risk and XAI summaries. | Adheres to SaMD usability standards; clear uncertainty warnings displayed during sensor dropout. |
| **Stage 14: End-to-End Validation & Stress Testing** | Stage 13 Sign-off | Injected noise stress tests, synthetic dropouts, out-of-distribution external cohort evaluation. | Complete pipeline passes all stress scenarios without unhandled exceptions or silent failures. |

---

## 3. Scientific Evaluation Principles & Metrics Portfolio

Evaluation must be multi-dimensional. A single aggregate accuracy score is fundamentally inadequate for healthcare AI.

```
+----------------------------------------------------------------------------------------------------+
|                                    MIND-DM METRICS PORTFOLIO                                       |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|  REGRESSION (Task A)              CLASSIFICATION (Tasks B & C)       CALIBRATION (Tasks B, C & E)  |
|  * MAE (mg/dL)                    * AUROC                            * Brier Score                 |
|  * RMSE (mg/dL)                   * AUPRC (Primary for imbalance)    * Expected Calibration Error  |
|  * Horizon-wise Error (30/45/60m) * Sensitivity (Recall)             * Calibration Slope & Intercept|
|  * Clarke Error Grid (Zone A/B)   * Specificity                      * Reliability Diagrams        |
|  * Parkes Consensus Error Grid    * F1-Score & F2-Score (Recall prio)| * Conformal Coverage (90%)  |
|                                                                                                    |
|  EARLY WARNING (Tasks A, B & C)   ROBUSTNESS & STRESS TESTING        EXPLAINABILITY (Task A & B)   |
|  * Warning Lead Time (min)        * MCAR/MAR/MNAR Dropout Tiers      * Temporal Integrated Gradients|
|  * False Alerts per Patient-Day   * Continuous Gap Masking (15-120m) * Dynamic TreeSHAP / DeepSHAP |
|  * Missed Event Rate (%)          * Sensor Gaussian Noise Injection  * Explanation Stability Score |
|  * Alert Density / Burden Index   * Cross-Dataset Domain Shift       * Clinician Concordance Rate  |
|                                                                                                    |
+----------------------------------------------------------------------------------------------------+
```

### 3.1 Regression Metrics (Task A: Glucose Forecasting)
1. **Mean Absolute Error (MAE):**
   $$\text{MAE} = \frac{1}{N} \sum_{i=1}^N |y_i - \hat{y}_i|$$
2. **Root Mean Squared Error (RMSE):**
   $$\text{RMSE} = \sqrt{\frac{1}{N} \sum_{i=1}^N (y_i - \hat{y}_i)^2}$$
3. **Horizon-Wise Degradation:**
   Evaluation must report distinct performance at each forecast horizon: $\tau = 30\text{ min}$, $\tau = 45\text{ min}$, and $\tau = 60\text{ min}$.
4. **Clinical Error Grid Analyses (CEGA & PEGA):**
   - **Clarke Error Grid Analysis (CEGA):** Categorizes predictions into Zones A through E:
     - *Zone A:* Clinically accurate (leads to correct treatment decisions).
     - *Zone B:* Benign errors (unlikely to cause harm).
     - *Zone C:* Unnecessary corrective actions.
     - *Zone D:* Dangerous failure to detect hypo/hyperglycemia.
     - *Zone E:* Confusing hypoglycemia with hyperglycemia (life-threatening error).
   - **Mandatory Criterion:** Model predictions must satisfy:
     $$\text{Zone A} \ge 80.0\%, \quad \text{Zone A + B} \ge 98.0\%, \quad \text{Zone D + E} \le 0.5\%$$
   - **Parkes (Consensus) Error Grid (PEGA):** Evaluated separately for Type 1 and Type 2 diabetes consensus standards.

### 3.2 Classification Metrics (Task B: Acute Events & Task C: Deterioration)
1. **Area Under the Precision-Recall Curve (AUPRC):**
   Designated as the **primary discriminative metric** due to severe event imbalance (hypoglycemic events typically occur in $<5\%$ of total monitoring time).
2. **Area Under the Receiver Operating Characteristic (AUROC):**
   Reported for overall diagnostic discriminative capacity.
3. **Sensitivity (Recall) at Fixed High Specificity:**
   Report sensitivity at Specificity $\ge 90\%$ and Specificity $\ge 95\%$ to guarantee low false-alert generation.
4. **F-beta Score ($F_2$):**
   Weights recall twice as heavily as precision to reflect the higher clinical penalty of missed acute hypoglycemia relative to false alerts.

### 3.3 Probability Reliability & Calibration Metrics
1. **Brier Score:**
   $$\text{BS} = \frac{1}{N} \sum_{i=1}^N (p_i - y_i)^2$$
2. **Expected Calibration Error (ECE):**
   Bin predicted probabilities into $M$ bins ($M=10$):
   $$\text{ECE} = \sum_{m=1}^M \frac{|B_m|}{N} \left| \text{acc}(B_m) - \text{conf}(B_m) \right|$$
   - **Mandatory Criterion:** Calibrated models must achieve $\text{ECE} \le 0.05$ post-temperature scaling or Platt scaling.
3. **Calibration Slope and Intercept:**
   Logistic calibration regression: $\text{logit}(P) = \alpha + \beta \cdot \text{logit}(\hat{P})$. Ideal: Intercept $\alpha = 0$, Slope $\beta = 1$.

### 3.4 Early-Warning & Clinical Alert Dynamics
1. **Warning Lead Time ($\Delta t_{lead}$):**
   Elapsed time between the initial alert trigger and the moment the clinical event reaches true threshold:
   $$\Delta t_{lead} = t_{event\_onset} - t_{alert\_fired}$$
   - **Mandatory Target:** Median lead time $\Delta t_{lead} \ge 20\text{ minutes}$ for acute hypoglycemia ($<70\text{ mg/dL}$).
2. **Alert Density (Warning Burden):**
   Total alerts fired per patient-day or patient-week.
   - **Mandatory Target:** Must not exceed $2.0\text{ alerts per patient-day}$ in outpatient monitoring to prevent user desensitization and alert fatigue.
3. **Missed Event Rate:**
   Percentage of true glycemic nadirs that occurred without an advance alert issued $\ge 15\text{ minutes}$ prior.

### 3.5 Robustness & Stress-Testing Scenarios
All candidate architectures must be stress-tested under systematically corrupted data profiles:
1. **Synthetic Random Missingness (MCAR):** Random dropouts injected at rates of $10\%$, $20\%$, $30\%$, and $50\%$.
2. **Continuous Block Dropouts (MNAR-like):** Contiguous gaps of $15\text{ min}$, $30\text{ min}$, $60\text{ min}$, and $120\text{ min}$.
3. **Sensor Noise Injection:** Gaussian white noise ($\sigma = 5, 10, 20\text{ mg/dL}$) added to sensor readings.
4. **Distribution Shift:** Training on one sensor manufacturer (e.g., FreeStyle Libre) and testing zero-shot on another (e.g., Dexcom G6).

---

## 4. Rejection of Universal 98% Accuracy

> [!CAUTION]
> **Scientific Rejection Statement:**  
> MIND-DM formally rejects a universal 98% accuracy target across all tasks.
> - In an imbalanced dataset where hypoglycemia prevalence is $2\%$, a naive model predicting "no hypoglycemia" at every step achieves $98\%$ accuracy while failing to detect $100\%$ of life-threatening events.
> - Acceptance criteria in MIND-DM are defined only after empirical cohort prevalence, clinical loss functions, and zone error distributions are established.

---

## 5. Gate 01 Verification & Audit Checklist

To achieve formal completion of Prompt 01, the project repository must satisfy the following audit items:

- [x] Both research tracks (Track A: CGM, Track B: Longitudinal EHR) defined with complete physiological and temporal independence.
- [x] Five distinct prediction tasks (Tasks A through E) individually specified with populations, lookbacks, horizons, confounders, and metrics.
- [x] Research questions RQ1 through RQ7 formulated with concrete, testable scientific hypotheses.
- [x] Clinical thresholds explicitly classified into clinically established guidelines vs. candidate parameters requiring clinical advisory sign-off.
- [x] Candidate dataset evaluation matrix created for all 9 candidate sources, documenting access governance, known limitations, and verification requirements.
- [x] Scientific Decision Records SDR-001 through SDR-008 documented with rationale, alternatives, and trade-offs.
- [x] Unresolved scientific questions ledger established (OQ-001 through OQ-006).
- [x] Experimental sequence DAG (Stages 1 through 14) and multi-dimensional metrics portfolio defined.
- [x] Universal 98% accuracy target explicitly rejected.
- [x] All six mandatory documentation files created, populated, and cross-referenced.
- [x] Zero code implementation, zero dataset downloading, zero preprocessing started (Prompt 02 remains cleanly decoupled).
