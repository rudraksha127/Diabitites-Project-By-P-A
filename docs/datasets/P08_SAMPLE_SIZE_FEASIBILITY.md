# MIND-DM: Sample Size, Event Prevalence & Statistical Power Feasibility (Prompt 08)

**Document ID:** `MIND-DM-DOC-P08-005`  
**Stage:** Prompt 08 of 54 — Cohort Selection, Dataset Prioritization & Experimental Freeze  
**Subject:** Statistical Power, Event Count Feasibility, Effective Sample Size & Intra-Subject Correlation  
**Date:** 2026-11-03  
**Status:** APPROVED / FROZEN  
**Traceability:** Formulated from empirical counts in [P07_TRACK_A_CGM_PROFILE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_TRACK_A_CGM_PROFILE.md) and [P07_TRACK_B_T2D_PROFILE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P07_TRACK_B_T2D_PROFILE.md).

---

## 1. Executive Statistical Power Assessment

A common pitfall in healthcare data science is equating the total number of spreadsheet rows with the effective statistical sample size ($N_{\text{eff}}$). 

- In **Track A**, 127,982 raw CGM points exhibit high temporal autocorrelation; sliding windows drawn from the same patient are not mutually independent.
- In **Track B**, 101,766 hospital encounters include 16,773 patients with repeat admissions (up to 40 admissions per patient), inducing intra-subject correlation.

This report establishes the true effective sample size, event prevalence, and statistical feasibility across all primary research tasks.

---

## 2. Track A: CGM Telemetry Sample Size & Window Feasibility

### 2.1 Raw Observations vs Usable Prediction Windows

Applying the standard 24-hour lookback ($L = 96\text{ steps}$) and 1-hour forecast horizon ($PH = 4\text{ steps}$), the initial 100 steps of each continuous series cannot form a complete prediction window.

```
Track A Usable Sliding Window Extraction:
Shanghai T1DM: 15,695 raw points ──> 16 series ──> 13,839 usable 24h sliding windows
Shanghai T2DM: 112,287 raw points ──> 109 series ──> 100,563 usable 24h sliding windows
Combined:      127,982 raw points ──> 125 series ──> 114,402 usable 24h sliding windows
```

| Cohort | Unique Patients | Series Count | Total Raw Observations | Usable 24h Windows | Usable 4h Windows | Usable 2h Windows |
|---|---|---|---|---|---|---|
| **Shanghai T1DM** | 12 | 16 | 15,695 | **13,839** | **15,263** | **15,455** |
| **Shanghai T2DM** | 105 | 109 | 112,287 | **100,563** | **109,887** | **111,195** |
| **Combined** | **117** | **125** | **127,982** | **114,402** | **125,150** | **126,650** |

### 2.2 Event Prevalence and Statistical Adequacy (Track A)

| Clinical Target Endpoint | Target Definition | T1DM Positive Events | T1DM Prevalence | T2DM Positive Events | T2DM Prevalence | Power / Feasibility |
|---|---|---|---|---|---|---|
| **Hypoglycemia Alert** | $< 70\text{ mg/dL}$ | 1,200 | **7.65%** | 2,638 | **2.35%** | **FULLY POWERED** |
| **Severe Hypoglycemia Alert**| $< 54\text{ mg/dL}$ | 372 | **2.37%** | 573 | **0.51%** | **ADEQUATE** (Requires class weighting) |
| **Hyperglycemia Alert** | $> 180\text{ mg/dL}$| 6,078 | **38.73%** | 21,256 | **18.93%** | **FULLY POWERED** |
| **Severe Hyperglycemia Alert**| $> 250\text{ mg/dL}$| 2,282 | **14.54%** | 3,840 | **3.42%** | **FULLY POWERED** |

*Methodological Note on T1D Patient Count*: The T1D cohort comprises 12 unique patients. While 13,839 temporal windows provide dense sequential instances for gradient updates in neural networks, population-level generalizability claims are constrained by $N=12$. Consequently, **T1D evaluation must be benchmarked against independent external data (HUPA-UCM)**.

---

## 3. Track B: Inpatient Encounter Power & Event Feasibility

### 3.1 Eligibility Screening and Attrition Waterfall

```
Total Inpatient Encounters Recorded:                   101,766 (100.0%)
Less In-Hospital Mortality & Hospice Disposition:       -2,274 (2.23%)
  - discharge_disposition_id 11 (Expired):               1,642
  - discharge_disposition_id 13 (Hospice / Home):          399
  - discharge_disposition_id 14 (Hospice / Medical):       212
  - discharge_disposition_id 19, 20, 21 (Expired other):    21
───────────────────────────────────────────────────────────────
Eligible Inpatient Analytical Encounters:               99,492 (97.77%)
  - Unique Eligible Patient Population:                 69,984
```

### 3.2 Events-Per-Variable (EPV) Feasibility Calculation

Standard clinical biostatistics requires $\ge 10$ to $20$ outcome events per candidate predictor variable to prevent severe model overfitting (Harrell's guideline):

$$\text{EPV} = \frac{\text{Total Positive Target Events}}{\text{Candidate Predictor Features}}$$

- **Total Positive Acute Readmissions ($<30\text{ days}$)**: $N_{\text{pos}} = 11,314$
- **Total Candidate Predictor Features (after encoding)**: $P \approx 45\text{ to } 55$
- **Calculated EPV**:
  $$\text{EPV} = \frac{11,314}{50} \approx \mathbf{226.3\ \text{events per variable}}$$

*Verdict*: An EPV of **226.3** massively surpasses the minimum requirement ($\text{EPV} \ge 20$), confirming that Track B is exceptionally well-powered for high-dimensional machine learning, gradient boosted ensembles, and deep tabular architectures without risking parameter under-determination.

---

## 4. Accounting for Repeated Encounters & Clustering

Of the 69,984 eligible patients:
- **54,745 patients (78.2%)** appear exactly once.
- **15,239 patients (21.8%)** appear between 2 and 40 times.

### Intra-Cluster Correlation (ICC)
Repeated hospital encounters for the same individual exhibit non-zero intra-cluster correlation ($\text{ICC} > 0$). Naive pooling of encounters assumes independence, which inflates test statistics and generates over-optimistic p-values.

### Mandatory Mitigations for Downstream Modeling
1. **Grouped Splitting**: All evaluation splits must partition strictly at the `patient_nbr` level (`GroupKFold`), ensuring that no patient has encounters in both training and test sets.
2. **Cluster-Robust Variance**: For baseline logistic regression and generalized additive models, variance estimators must use clustered sandwich estimators:
   $$\text{Var}(\hat{\beta}) = \left( X^T X \right)^{-1} \left( \sum_{j=1}^M X_j^T e_j e_j^T X_j \right) \left( X^T X \right)^{-1}$$
   where $M$ is the number of distinct patients and $X_j, e_j$ are matrices for patient $j$.

---

## 5. Feasibility Summary by Research Objective

| Research Objective | Target Variable | Analytical Cohort | Available Events | Feasibility Status |
|---|---|---|---|---|
| **CGM Glucose Forecasting** | Continuous $G(t_0 + PH)$ | Shanghai T1D / T2D | 114,402 windows | **HIGHLY FEASIBLE** |
| **Acute Hypoglycemia Alert**| Binary ($< 70\text{ mg/dL}$) | Shanghai T1D / T2D | 3,838 events | **HIGHLY FEASIBLE** |
| **Acute Hyperglycemia Alert**| Binary ($> 180\text{ mg/dL}$)| Shanghai T1D / T2D | 27,334 events | **HIGHLY FEASIBLE** |
| **Acute Inpatient Readmission**| Binary ($< 30\text{ days}$)| UCI 130 US Hospitals| 11,314 events | **HIGHLY FEASIBLE** |
| **Medication Titration Dynamics**| Multi-agent status change | UCI 130 US Hospitals| 47,011 events | **HIGHLY FEASIBLE** |
| **Outpatient HbA1c Progression**| Continuous HbA1c delta | SIDIAP / Primary Care | 0 (Unacquired) | **BLOCKED** |
| **Long-term Microvascular Events**| Time-to-retinopathy/ESRD| SIDIAP / Registries | 0 (Unacquired) | **BLOCKED** |
