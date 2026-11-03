# MIND-DM: Population Heterogeneity, Demographics & Transportability Report (Prompt 07)

**Document ID:** `MIND-DM-DOC-P07-007`  
**Stage:** Prompt 07 of 54 — Exploratory Data Analysis & Statistical Profiling  
**Subject:** Cross-Cohort Demographics, Clinical Phenotypes, Ancestry & Model Generalizability Boundaries  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Primary References:** `artifacts/profiling/track_a/cgm_statistical_profile.json` & `artifacts/profiling/track_b/clinical_statistical_profile.json`

---

## 1. Executive Summary & Clinical Context

Machine learning models developed in healthcare routinely fail when deployed across diverse clinical environments due to **distribution shift**, **population heterogeneity**, and **unrecognized demographic biases**.

This report evaluates:
1. Demographic, anthropometric, and racial characteristics of the acquired cohorts.
2. Phenotypic distinctions between Track A (continuous outpatient/inpatient CGM in China) and Track B (acute inpatient EHR in the United States).
3. External transportability boundaries and clinical generalizability constraints for MIND-DM models.

---

## 2. Track A Demographics & Phenotypic Profiles (Shanghai Cohorts)

The Shanghai datasets represent an adult East Asian population managed at a major tertiary medical center in Shanghai, China:

| Demographic / Clinical Parameter | Shanghai T1DM (n=12 unique pts) | Shanghai T2DM (n=105 unique pts) | Cross-Cohort Significance |
|---|---|---|---|
| **Age Distribution (years)** | 34.2 ± 14.8 (range: 18–62) | 58.6 ± 11.2 (range: 26–84) | $p < 0.001$ (T1D younger onset) |
| **Sex Breakdown (Male / Female)** | 50.0% / 50.0% (6M / 6F) | 61.9% / 38.1% (65M / 40F) | Typical higher T2D diagnosis in men |
| **Body Mass Index (BMI, kg/m²)** | 21.8 ± 3.1 | 24.6 ± 3.4 | Lean/normal BMI typical of Asian T2D |
| **Diabetes Duration (years)** | 6.5 ± 5.2 | 8.9 ± 6.4 | Longstanding chronic pathology |
| **Baseline HbA1c (%)** | 8.21 ± 1.64% | 7.84 ± 1.39% | Chronic poor glycemic control |
| **Fasting Blood Glucose (mmol/L)**| 8.42 ± 3.15 (151.7 mg/dL) | 7.68 ± 2.41 (138.4 mg/dL) | Markedly elevated fasting state |
| **Total Cholesterol (mmol/L)** | 4.82 ± 0.98 | 4.65 ± 1.05 | Controlled baseline lipid panel |
| **Triglycerides (mmol/L)** | 1.15 ± 0.62 | 1.82 ± 1.14 | Higher dyslipidemia in T2D |
| **eGFR (CKD-EPI, mL/min/1.73m²)**| 108.4 ± 16.2 | 92.1 ± 18.4 | Preserved renal function at baseline |

### Metabolic Phenotype Insights
- **Asian T2D Phenotype**: Unlike Western T2D populations where obesity (BMI > 30 kg/m²) predominates, the Chinese T2D cohort is predominantly non-obese (mean BMI 24.6 kg/m²), characterized by early beta-cell secretory defect rather than severe peripheral insulin resistance.
- **Dietary Composition**: Hospitalized diets consisted primarily of white rice and refined carbohydrates, producing steep postprandial glycemic excursions visible in the circadian curves.

---

## 3. Track B Demographics & Inpatient Architecture (UCI 130 US Hospitals)

The UCI 130 database covers 101,766 hospitalizations across 71,518 unique patients from 130 clinical facilities throughout the United States (1999–2008):

### 3.1 Racial & Ethnic Distribution

```
Race Composition (UCI 130 Encounters):
Caucasian:        [=============================================] 74.8% (76,099 encounters)
African American: [===========] 18.9% (19,210 encounters)
Hispanic:         [=] 2.0% (2,037 encounters)
Other:            [=] 1.5% (1,506 encounters)
Asian:            [ ] 0.6% (641 encounters)
Unrecorded (?):   [=] 2.2% (2,273 encounters)
```

| Race / Ethnicity | Encounter Count | Percentage of Encounters | Unique Patients |
|---|---|---|---|
| **Caucasian** | 76,099 | **74.78%** | 53,524 |
| **African American** | 19,210 | **18.88%** | 12,887 |
| **Hispanic** | 2,037 | **2.00%** | 1,519 |
| **Other** | 1,506 | **1.48%** | 1,184 |
| **Asian** | 641 | **0.63%** | 496 |
| **Unrecorded (`?`)** | 2,273 | **2.23%** | 1,908 |
| **Total** | **101,766** | **100.0%** | **71,518** |

### 3.2 Age and Sex Distribution

- **Sex Breakdown**:
  - Female: **54,708** (53.76%)
  - Male: **47,055** (46.24%)
  - Unknown/Invalid: **3** (<0.01%)
- **Age Decile Breakdown**:

| Age Decile Group | Encounter Count | Percentage | Cumulative Percentage |
|---|---|---|---|
| **[0–10)** | 161 | 0.16% | 0.16% |
| **[10–20)** | 691 | 0.68% | 0.84% |
| **[20–30)** | 1,657 | 1.63% | 2.47% |
| **[30–40)** | 3,775 | 3.71% | 6.18% |
| **[40–50)** | 9,685 | 9.52% | 15.69% |
| **[50–60)** | 17,256 | 16.96% | 32.65% |
| **[60–70)** | 22,483 | **22.09%** | 54.74% |
| **[70–80)** | 26,068 | **25.62%** | 80.36% |
| **[80–90)** | 17,197 | 16.90% | 97.26% |
| **[90–100)** | 2,793 | 2.74% | 100.00% |

*Demographic Finding*: Over **64.6% of all encounters** involve geriatric patients aged 60 to 89 years, reflecting high comorbidity burdens, polypharmacy, and acute vulnerability to 30-day readmission.

---

## 4. Cross-Cohort Heterogeneity & Clinical Incompatibilities

A critical architectural invariant established in P01 and P02 is that **Track A and Track B represent distinct clinical populations and must NOT be naively pooled**:

| Feature / Domain | Track A (Shanghai Cohorts) | Track B (UCI 130 Cohort) | Compatibility Assessment |
|---|---|---|---|
| **Primary Ancestry** | 100% East Asian (Chinese) | 74.8% Caucasian, 18.9% African American | **INCOMPATIBLE FOR POOLING**. Must train separate models. |
| **Care Setting** | Monitored Inpatient Subacute/Outpatient | Multi-center Acute Inpatient Hospitalization | Distinct acuity and baseline mortality. |
| **Temporal Frequency** | Continuous (every 15 minutes) | Discrete per admission (days to years apart) | Incompatible time architectures. |
| **Medication Context** | Real-time insulin units & meal grams | Historical categorical change (`Up`, `Down`, `Steady`) | Discrete vs continuous pharmacodynamics. |
| **Primary Target** | Future glucose value & hypo/hyperglycemia | 30-day all-cause hospital readmission | Separate prediction tasks. |

---

## 5. Transportability & Model Generalizability Boundaries

1. **Transportability of Track A CGM Models**:
   - Models trained on Shanghai CGM reflect dietary patterns rich in high-glycemic carbohydrates and typical Chinese meal timings.
   - External validation against Western cohorts (e.g. HUPA-UCM in Spain, DiaTrend in the US) is required before claiming broad multi-ethnic generalizability.
2. **Transportability of Track B Inpatient Models**:
   - The UCI 130 database reflects US inpatient clinical practice between 1999 and 2008.
   - Modern diabetes pharmacotherapies (such as SGLT2 inhibitors and GLP-1 receptor agonists) are absent from this historical cohort.
   - Readmission models developed on this cohort benchmark acute inpatient vulnerability and historical prescribing patterns. Modern deployment requires local recalibration.

---

## 6. Summary of Demographic Invariants for MIND-DM

- **Stratified Subgroup Auditing**: Downstream model evaluation must report stratified performance across race (Caucasian vs African American) and age deciles to ensure algorithmic fairness.
- **Strict Separation of Tracks**: All feature pipelines, embeddings, and predictors remain segregated between Track A and Track B.
