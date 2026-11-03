# MIND-DM: Research Readiness Gate & Downstream Specifications (Prompt 07)

**Document ID:** `MIND-DM-DOC-P07-009`  
**Stage:** Prompt 07 of 54 — Exploratory Data Analysis & Statistical Profiling  
**Subject:** Formal Research Readiness Gate & Actionable Specifications for Prompt 08 (Preprocessing & Cleaning)  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Traceability:** Synthesizes P01 through P07 findings.

---

## 1. Executive Gate Decision: PROCEED TO PROMPT 08

Following comprehensive exploratory statistical profiling, missingness topology mapping, and multidimensional data quality auditing, the acquired datasets are declared:

$$\mathbf{RESEARCH\ READINESS\ STATUS:\ PASSED\ (READY\ FOR\ PREPROCESSING)}$$

The acquired empirical data for **Track A** (127,982 CGM points across 128 series) and **Track B** (101,766 hospital encounters across 71,518 unique patients) satisfy all structural, statistical, and clinical invariants required to proceed to **Prompt 08 (Preprocessing, Cleaning & Cohort Standardization)**.

---

## 2. Readiness Sign-Off Checklist

| Criterion / Gate Requirement | Verification Evidence | Status |
|---|---|---|
| **Raw Data Immutability** | Zero write operations performed on `data/raw/`. File hashes match P05 manifest. | **CONFIRMED** |
| **Statistical Baseline Established**| Full empirical distributions (mean, std, IQR, percentiles) computed for all cohorts. | **CONFIRMED** |
| **Consensus Clinical Metrics** | International TIR, TBR (L1/L2), TAR (L1/L2), and GMI calculated for Track A. | **CONFIRMED** |
| **Missingness Characterization** | All missing variables classified into 4 clinical typologies; MCAR/MAR/MNAR evaluated. | **CONFIRMED** |
| **Temporal Stability Audited** | 99.99% nominal 15-min regularity confirmed; day/night balance verified (66.2% / 33.8%). | **CONFIRMED** |
| **Noise & Outliers Profiled** | Rate-of-change boundaries audited (99.98% valid); zero non-clinical outliers trimmed. | **CONFIRMED** |
| **Automated Profiling Suite** | 46 passing tests in `pytest tests -v` verifying calculation logic and artifact integrity. | **CONFIRMED** |
| **Machine-Readable Artifacts** | All 4 JSON profile summaries and 10 publication figures generated in `artifacts/profiling/`. | **CONFIRMED** |

---

## 3. Mandatory Invariants for Prompt 08 (Preprocessing & Cleaning)

Downstream implementation in Prompt 08 must adhere strictly to the following binding research invariants:

### 3.1 Track A (CGM Time-Series Preprocessing)
1. **No Target Trimming or Deletion**:
   - Observations with glucose < 54 mg/dL or > 250 mg/dL must **never be deleted, clipped, or Windsorized** when constructing prediction targets. Severe hypoglycemia and extreme postprandial surges are the core clinical endpoints.
2. **Minimal Feature-Smoothing for Sensor Jumps**:
   - For the 25 transitions (0.02%) exceeding |ROC| > 5.0 mg/dL/min, apply a median filter or bilateral smoother **only to the input feature channels**, ensuring the future target labels remain ground truth.
3. **Discrete Event Impulse Modeling**:
   - Meals, subcutaneous insulin, and CSII boluses must be represented as discrete impulse signals (e.g. cumulative dose within past 30/60/120 minutes) rather than continuous series with imputed zeros.
4. **Temporal Shuffling Prohibition**:
   - Training, validation, and test splits for CGM forecasting must be performed chronologically (block split) or on disjoint participant sets. Shuffling individual 15-minute observations induces catastrophic autoregressive leakage.

### 3.2 Track B (Longitudinal Inpatient Preprocessing)
1. **No Naive Mean Imputation for Clinical Tests**:
   - `max_glu_serum` and `A1Cresult` must retain their `"None"` / `"Not_Ordered"` status as an explicit category.
   - Generate binary indicator features: `a1c_tested` and `glucose_serum_tested`.
2. **Patient-Level Stratified Partitioning**:
   - All cross-validation and evaluation splits must group by `patient_nbr` (e.g., `GroupKFold(groups=df['patient_nbr'])`) to prevent cross-encounter leakage from the 16,773 patients with multiple hospitalizations.
3. **ICD-9 High-Level Diagnostic Grouping**:
   - Diagnostic codes (`diag_1`, `diag_2`, `diag_3`) contain hundreds of granular ICD-9 strings. Prompt 08 must map these into the 9 canonical clinical diagnostic clusters (Circulatory, Respiratory, Digestive, Diabetes, Injury, Musculoskeletal, Genitourinary, Neoplasms, Other).
4. **Preservation of Administrative Codes**:
   - `payer_code` and `medical_specialty` missingness must be preserved as `"Missing"` / `"Unknown"`. Do not drop rows.

---

## 4. Transition Pathway to Prompt 08

With the completion and sign-off of Prompt 07, the MIND-DM development programme is fully prepared to commence Prompt 08:
- **Repository State**: Clean, documented, tested, reproducible.
- **Data Repositories**: Raw data intact; profiling artifacts version-controlled in `artifacts/profiling/`.
- **Next Stage Scope**: Prompt 08 will construct the automated preprocessing pipelines, transforming raw Excel and CSV inputs into standardized, validated, and leakage-free Parquet data frames adhering to P02 contracts.
