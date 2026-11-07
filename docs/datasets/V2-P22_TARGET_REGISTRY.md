# MIND-DM: Authoritative Target & Endpoint Registry (V2-P22)

**Phase:** Phase 5 — Modeling & Clinical ML Governance  
**Status:** Frozen v1.0  
**Clinical Standards:** ADA Standards of Care in Diabetes (2026), ATTD Consensus Guidelines, ICMR Type 2 Diabetes Guidelines  

---

## 1. Registry Architecture & Governance

This registry defines the primary, sensitivity, and exploratory prediction targets for MIND-DM. Every target is frozen prior to any model training or test set evaluation. In accordance with clinical safety principles:
- **Index Time ($T_{\text{index}}$):** The precise cutoff timestamp $t_0$ where the inference engine executes. Predictor features are strictly drawn from $t \le T_{\text{index}}$.
- **Lookback Window ($W_{\text{lookback}}$):** The retrospective observation interval $[T_{\text{index}} - W_{\text{lookback}}, T_{\text{index}}]$.
- **Forecast Horizon ($H$):** The prospective lead-time interval $[T_{\text{index}}, T_{\text{index}} + H]$ during which outcomes are evaluated.
- **Outcome Window:** The exact interval where the target event or trajectory is ascertained ($t > T_{\text{index}}$).

---

## 2. Track A: Ambulatory Continuous Glucose Monitoring (CGM)

### Target A1: Short-Term Interstitial Glucose Trajectory (Primary)
- **Task ID:** `TASK_A1_GLUCOSE_REGRESSION`
- **Endpoint Kind:** **PRIMARY**
- **Population:** Adult Type 2 Diabetes Ambulatory CGM Telemetry (Shanghai T2DM)
- **Index Time ($T_{\text{index}}$):** Current telemetry epoch $t_0$
- **Historical Lookback ($W_{\text{lookback}}$):** $180\text{ minutes}$ (12 consecutive 15-minute readings)
- **Forecast Horizon ($H$):** $30\text{ minutes}$ and $60\text{ minutes}$ ($t_0 + 30\text{m}$, $t_0 + 60\text{m}$)
- **Target Variable:** Interstitial glucose concentration ($\text{mg/dL}$)
- **Label Type:** Continuous ($\mathbb{R}^+$)
- **Evaluation Metrics:** RMSE, MAE, Clarke Error Grid (Zone A+B $\ge 98\%$, Zone A $\ge 80\%$)
- **Clinical Rationale:** Provides proactive lead time for patients and automated decision-support prior to postprandial excursions.

### Target A2: Acute Hypoglycemia Excursion Alert (Primary)
- **Task ID:** `TASK_A2_HYPOGLYCEMIA_PREDICTION_60M`
- **Endpoint Kind:** **PRIMARY**
- **Population:** Adult T2DM Ambulatory CGM Telemetry
- **Index Time ($T_{\text{index}}$):** Current telemetry epoch $t_0$
- **Historical Lookback ($W_{\text{lookback}}$):** $180\text{ minutes}$
- **Forecast Horizon ($H$):** $60\text{ minutes}$
- **Target Definition:** Any interstitial glucose reading $< 70\text{ mg/dL}$ (ADA Level 1 Hypoglycemia) occurring within $(t_0, t_0 + 60\text{m}]$
- **Label Type:** Binary ($Y \in \{0, 1\}$)
- **Evaluation Metrics:** AUROC, AUPRC, Sensitivity at 90% Specificity, Brier Score $\le 0.12$
- **Clinical Rationale:** 60-minute early warning allows preventative carbohydrate ingestion before neuroglycopenic symptoms emerge.

### Target A2-S: Clinically Severe Nocturnal Hypoglycemia Alert (Sensitivity)
- **Task ID:** `TASK_A2_S_SEVERE_HYPOGLYCEMIA_54M`
- **Endpoint Kind:** **SENSITIVITY**
- **Target Definition:** Interstitial glucose reading $< 54\text{ mg/dL}$ (ADA Level 2 Hypoglycemia) occurring within $(t_0, t_0 + 60\text{m}]$
- **Clinical Rationale:** Validates detector robustness specifically on severe hypoglycemic events that carry acute cardiovascular and seizure risks.

### Target A3: Acute Hyperglycemia Excursion Alert (Primary)
- **Task ID:** `TASK_A3_HYPERGLYCEMIA_PREDICTION_60M`
- **Endpoint Kind:** **PRIMARY**
- **Target Definition:** Interstitial glucose reading $> 180\text{ mg/dL}$ (Time Above Range - TAR) within $(t_0, t_0 + 60\text{m}]$
- **Label Type:** Binary ($Y \in \{0, 1\}$)
- **Evaluation Metrics:** AUROC, AUPRC, F1-Score

---

## 3. Track B: Longitudinal Inpatient & Outpatient EHR

### Target B1: Acute 30-Day Inpatient All-Cause Readmission (Primary)
- **Task ID:** `TASK_B1_INPATIENT_30D_READMISSION`
- **Endpoint Kind:** **PRIMARY**
- **Population:** Adult Inpatient Diabetes Encounters (UCI 130)
- **Index Time ($T_{\text{index}}$):** Hospital discharge timestamp $t_{\text{discharge}}$
- **Historical Lookback ($W_{\text{lookback}}$):** Complete inpatient encounter ($1 \le \text{LOS} \le 14\text{ days}$)
- **Forecast Horizon ($H$):** $30\text{ days}$ post-discharge
- **Target Definition:** Unplanned acute all-cause readmission within 30 days of discharge (`readmitted == '<30'`)
- **Exclusion & Censoring:** Patients with in-hospital death or hospice transfer (disposition IDs 11, 13, 14, 19, 20, 21) are censored as competing risks.
- **Label Type:** Binary ($Y \in \{0, 1\}$)
- **Evaluation Metrics:** AUROC, AUPRC, Brier Score, Expected Calibration Error (ECE)

### Target B1-S: Acute or Subacute Inpatient Readmission (Sensitivity)
- **Task ID:** `TASK_B1_S_INPATIENT_ANY_READMISSION`
- **Endpoint Kind:** **SENSITIVITY**
- **Target Definition:** Any documented readmission within the observation database (`readmitted in {'<30', '>30'}`)
- **Clinical Rationale:** Tests whether risk factor rank ordering is stable when broadening the outcome definition beyond 30 days.

### Target B2: Outpatient Longitudinal Glycemic Deterioration (Primary)
- **Task ID:** `TASK_B2_OUTPATIENT_GLYCEMIC_DETERIORATION_180D`
- **Endpoint Kind:** **PRIMARY**
- **Population:** Adult Outpatient Longitudinal T2DM (Synthetic Indian Outpatient Cohort)
- **Index Time ($T_{\text{index}}$):** Date of outpatient clinical encounter $t_{\text{visit}}$
- **Historical Lookback ($W_{\text{lookback}}$):** Prior longitudinal visits ($\ge 2$ prior visits spanning $\ge 6$ months)
- **Forecast Horizon ($H$):** $180\text{ days}$ (~6 months follow-up)
- **Target Definition:** Documented laboratory $\text{HbA1c} \ge 8.0\%$ at the subsequent follow-up encounter within $(t_{\text{visit}}, t_{\text{visit}} + 180\text{d}]$
- **Label Type:** Binary ($Y \in \{0, 1\}$)
- **Evaluation Metrics:** AUROC, AUPRC, Net Benefit Curve (Decision Curve Analysis)

### Target B2-S: Outpatient Clinically Meaningful Glycemic Drift (Sensitivity)
- **Task ID:** `TASK_B2_S_GLYCEMIC_DRIFT_0.5PCT`
- **Endpoint Kind:** **SENSITIVITY**
- **Target Definition:** Increase in $\text{HbA1c} \ge +0.5\%$ from index visit baseline within 180 days ($\text{HbA1c}_{t} - \text{HbA1c}_{t_0} \ge 0.5\%$)
- **Clinical Rationale:** Evaluates progressive loss of beta-cell function or non-adherence independent of whether the absolute $8.0\%$ threshold is breached.

---

## 4. Frozen Acceptance Invariants

1. **No Absence-of-Record Equals Negative:**  
   If an outpatient or inpatient record has no documented event within horizon $H$, but follow-up terminates before $H$ has elapsed, the record is classified as `CENSORED`, never assigned $Y=0$.
2. **Prohibition of Medication Escalation Proxies:**  
   Initiation of insulin, upward dose titration, or adding a secondary oral agent cannot be labeled as clinical deterioration or treatment failure without laboratory confirmation ($\text{HbA1c} \ge 8.0\%$). Titration represents appropriate standard-of-care medical optimization.
3. **Immutability Before Test Access:**  
   All targets, horizons, and exclusion rules are permanently locked in this registry before any model weights are fitted.
