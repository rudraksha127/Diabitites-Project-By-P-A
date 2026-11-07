# MIND-DM: Comprehensive Data Feasibility Report (V2-P21)

**Evaluation Date:** November 2026  
**Auditor:** Autonomous Clinical ML Governance Agent (Phase 5 Gate)  
**Standard:** Master Engineering Constitution v2.0 & Clinical AI Validation Guidelines  

---

## 1. Executive Feasibility Decision Matrix

| Cohort Identifier | Target Population | Distinct Patients | Final Records / Epochs | Primary Endpoint | Prevalence | Feasibility Gate Decision | Operational Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Track B1** | UCI 130 Inpatient Diabetes | 69,990 | 99,343 | Acute 30-Day Readmission (<30) | 11.28% | **GO** | Approved for baseline ML & gradient boosting models. |
| **Track B2** | Synthetic Indian Outpatient T2DM | 5,000 | 59,774 | Glycemic Deterioration ($\text{HbA1c} \ge 8\%$) | 31.00% | **GO** | Approved for longitudinal trajectory modeling & medication-aware temporal fusion. |
| **Track A2** | Shanghai T2DM CGM Telemetry | 105 | 112,287 | Glycemic Excursion (TBR/TAR) | 38.90% | **GO** | Approved for sequence-to-sequence deep temporal modeling (LSTM/GRU/Transformer). |
| **Track A1** | Shanghai T1DM CGM Telemetry | 12 | 15,695 | Nocturnal Hypoglycemia Alert | 2.37% | **REVISE** | Constrained to exploratory / pilot benchmark. Prohibited from standalone clinical deployment without multi-center external validation. |

---

## 2. Five-Dimension Evaluation Deep Dive

### 2.1 Repeated Outcome Coverage
- **Track B1 (Inpatient EHR):** 16,450 patients (23.50%) have $\ge 2$ hospital admissions in the 10-year observation window, providing robust within-subject longitudinal readmission trajectories.
- **Track B2 (Outpatient Indian EHR):** 100.0% of cohort patients have $\ge 3$ visits (mean 11.95 visits, max 18 visits), supporting multi-step autoregressive trajectory modeling.
- **Track A1 & A2 (CGM Telemetry):** Continuous interstitial sensor telemetry sampled every 15 minutes provides dense, unbroken repeated measurements across an average of 10.5 days per subject.

### 2.2 Medication Event Coverage
- **Track B1:** 77.08% of encounters have active diabetes medication regimens documented across 23 distinct pharmacological classes (metformin, glipizide, glyburide, pioglitazone, insulin regimens, etc.).
- **Track B2:** 100.0% of encounters have structured medication adherence and oral hypoglycemic/insulin class tracking.
- **Track A1 & A2:** Basal/bolus insulin and oral medication events are documented alongside continuous glucose traces in accordance with the 5-Tier Semantic Medication Hierarchy.

### 2.3 Follow-up Duration Distribution
- **Track B1 (Acute Inpatient):**
  - Median Length of Stay: **4.0 days**
  - Interquartile Range (IQR): **3.0 days** (25th percentile: 2.0 days; 75th percentile: 5.0 days)
  - Minimum: 1.0 day | Maximum: 14.0 days (enforced acute care boundary)
- **Track B2 (Chronic Outpatient):**
  - Median Follow-up Span: **1,095 days (~3.0 years)**
  - Interquartile Range (IQR): **182.5 days (~6 months)**
  - Visit cadence: 90-day intervals (quarterly routine diabetes surveillance)
- **Track A1 & A2 (Continuous Glucose Telemetry):**
  - Track A1 Sensor Duration: Mean **10.22 days** (range: 6.0 – 14.0 days)
  - Track A2 Sensor Duration: Mean **10.73 days** (range: 5.5 – 14.0 days)

### 2.4 Event Prevalence & Class Balance
- **Track B1 (<30-day Readmission):** 11,208 positive events out of 99,343 encounters (**11.28%**). This provides a balanced acute clinical classification target avoiding extreme rarity while preserving clinical relevance.
- **Track B2 (Glycemic Deterioration $\text{HbA1c} \ge 8\%$):** 18,530 positive events out of 59,774 encounters (**31.00%**). Well-powered for regression and binary risk scoring.
- **Track A2 (TAR > 180 mg/dL):** 43,680 positive epochs out of 112,287 (**38.90%**). Excellent statistical power for sequence forecasting.
- **Track A1 (TBR < 54 mg/dL):** 372 positive epochs out of 15,695 (**2.37%**). Moderate class imbalance representing severe clinical hypoglycemia.

### 2.5 Subgroup Adequacy & Demographic Representation
- **Track B1 Gender:**
  - Female: 53,501 (53.85%)
  - Male: 45,839 (46.14%)
  - Unknown/Invalid: 3 (0.01%)
- **Track B1 Age Distribution:**
  - $[0, 30)$: 2,492 (2.51%)
  - $[30, 50)$: 13,876 (13.97%)
  - $[50, 70)$: 46,989 (47.30%)
  - $[70, 100)$: 35,986 (36.22%)
  - *Assessment:* Subgroups are well-populated ($N > 2,000$ in every strata), satisfying minimum statistical power requirements for fairness auditing (V2-P33).
- **Track B2 Regional & Socio-Demographic Adequacy:**
  - Covers urban, peri-urban, and rural Indian diabetes care archetypes with synthetic representation of dietary, lifestyle, and clinical treatment patterns across northern and southern cohorts.

---

## 3. Bias & Representativeness Assessment

### 3.1 Known Biases in Track B1 (UCI 130)
1. **Academic/Tertiary Bias:** Acquired from 130 hospitals across the United States; higher complexity and comorbid burden than community clinic settings.
2. **Temporal Drift:** Acquired between 1999 and 2008. Practice patterns for SGLT-2 inhibitors and GLP-1 receptor agonists were not present in this era.
3. **Mitigation:** Explicitly framed as an **inpatient acute deterioration benchmark**, not a contemporary outpatient prescription recommendation engine.

### 3.2 Known Biases in Track B2 (Synthetic Indian T2DM)
1. **Synthetic Nature:** Generated from clinical priors and ICMR guideline distributions. Lacks real-world unmeasured confounders.
2. **Mitigation:** Used specifically to audit pipeline robustness, privacy preservation under the DPDP Act 2023, and algorithm performance on Indian clinical schedules before real-world registry onboarding.

### 3.3 Known Biases in Track A1 & A2 (Shanghai CGM)
1. **Geographic & Ethnic Homogeneity:** Collected in Shanghai, China from an East Asian population with distinct dietary carbohydrate profiles.
2. **Small Cohort Size in T1D:** Only 12 patients in Track A1.
3. **Mitigation:** Track A1 is formally downgraded to **REVISE** (exploratory pilot). Models trained on Track A2 must evaluate generalization across pre- and post-prandial windows.

---

## 4. Formal Gate Decision & Next Phase Directives

1. **Track B1 (UCI 130):** **GO**. Proceed to Outcome Label Engineering (V2-P22).
2. **Track B2 (Synthetic India):** **GO**. Proceed to Outcome Label Engineering (V2-P22).
3. **Track A2 (Shanghai T2D):** **GO**. Proceed to Outcome Label Engineering (V2-P22).
4. **Track A1 (Shanghai T1D):** **REVISE**. Confined to baseline comparative telemetry analysis. Standalone clinical claims strictly prohibited.
