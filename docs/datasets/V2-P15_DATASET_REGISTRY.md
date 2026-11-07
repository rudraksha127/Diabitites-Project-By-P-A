# MIND-DM — Master Dataset Registry (v2.0 Reassessment)

**Document Identifier:** `V2-P15-REG-01`  
**Classification:** Biomedical Data Platform Specification  
**Focus:** Separate Track A (CGM Telemetry) and Track B (Longitudinal T2DM EHR) Registries  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Registry Purpose & Reassessment Scope

This Master Dataset Registry provides a rigorous, field-verified reassessment of all candidate biomedical datasets for MIND-DM under the **Product v2.0 Scope: Clinician-facing longitudinal clinical intelligence for adult Type 2 Diabetes Mellitus (T2DM) outpatient follow-up in India**.

Every dataset is audited across nine clinical and technical criteria:
1. **Target Population:** Sample size, age, ethnicity, diabetes type, outpatient vs. inpatient setting.
2. **Study Design:** Retrospective EHR, prospective observational, ambulatory telemetry, or randomized trial.
3. **Variables Recorded:** Continuous glucose, intermittent HbA1c, fasting/postprandial glucose, vitals, comorbidities.
4. **Temporal Coverage:** Total duration, observation density, sampling intervals, and longitudinal follow-up depth.
5. **Medication Semantic Hierarchy:** Granularity across the 5-Tier Hierarchy (`1_PRESCRIPTION`, `2_DISPENSING`, `3_ADMINISTRATION`, `4_SELF_REPORT`, `5_VERIFIED_INGESTION`).
6. **Clinical Outcome Labels:** 15m/30m/60m glucose excursions, 90d/180d glycemic deterioration ($\Delta \text{HbA1c} \ge +0.5\%$), treatment transitions, readmissions.
7. **Access & Credentialing:** Open access, credentialed access (PhysioNet CITI), or Data Use Agreement (DUA) gate.
8. **Licensing & Reuse:** Creative Commons (CC BY), ODC-By, PhysioNet Restricted, or proprietary trial data.
9. **Research Role in MIND-DM:** Primary development, benchmark comparison, external validation, or excluded.

---

## 2. Track A: High-Frequency Continuous Glucose Monitoring (CGM) Registry

Track A models short-term glucose dynamics, forecasting future glucose at 15, 30, and 60 minutes and identifying impending acute hypoglycemia ($< 70\text{ mg/dL}$) and severe hypoglycemia ($< 54\text{ mg/dL}$).

| Dataset ID | Official Title & DOI / Landing | Population & Cohort | Sensor Hardware & Sampling | Medication & Meal Data | Verified Clinical Variables | Governance & Role |
|:---|:---|:---|:---|:---|:---|:---:|
| **`SHANGHAI_T2DM`** | Shanghai T2D CGM Dataset<br>[10.1038/s41597-023-02450-0](https://doi.org/10.1038/s41597-023-02450-0) | $N=105$ Chinese adults with T2DM.<br>Age: $59.5 \pm 11.2$ yr.<br>Hospital + ambulatory outpatient. | Abbott FreeStyle Libre.<br>15-minute regularized epochs.<br>14 days per patient ($112,287$ points). | Subcutaneous insulin doses (bolus + basal).<br>Meal carbs (grams).<br>Tier: `3_ADMINISTRATION` | Interstitial glucose, baseline lab panel (HbA1c, FPG, creatinine, lipids, BUN). | **FROZEN**<br>Primary Track A T2D Benchmark |
| **`SHANGHAI_T1DM`** | Shanghai T1D CGM Dataset<br>[10.1038/s41597-023-02450-0](https://doi.org/10.1038/s41597-023-02450-0) | $N=12$ Chinese adults with T1DM.<br>Ambulatory monitoring. | Abbott FreeStyle Libre.<br>15-minute epochs.<br>14 days ($15,695$ points). | Bolus/basal insulin doses.<br>Carbohydrate intake.<br>Tier: `3_ADMINISTRATION` | Interstitial glucose, baseline HbA1c, acute glycemic excursions. | **FROZEN**<br>Track A Cross-Phenotype Benchmark |
| **`HUPA_UCM`** | HUPA-UCM Type 1 Diabetes Dataset<br>[10.5281/zenodo.7733470](https://doi.org/10.5281/zenodo.7733470) | $N=24$ Spanish adults with T1DM.<br>Outpatient free-living setting. | Abbott Libre 2 (15-min) + Fitbit Ionic (HR, steps, sleep).<br>14–30 days. | Self-reported insulin bolus & basal.<br>Self-reported meals.<br>Tier: `4_SELF_REPORT` | Multi-modal: CGM, heart rate, step count, physical sleep stages. | **APPROVED**<br>Secondary Multi-Modal Benchmark |
| **`DIATREND`** | DiaTrend Continuous Telemetry<br>[PhysioNet Accession](https://physionet.org/content/diatrend/1.0.0/) | $N=54$ adults with T1D/T2D.<br>Longitudinal outpatient. | Dexcom G6 (5-min epochs) + Empatica E4 wristband.<br>Up to 60 days. | Self-reported insulin & meals.<br>Tier: `4_SELF_REPORT` | Interstitial glucose, electrodermal activity (EDA), skin temp, pulse rate. | **BLOCKED-HUMAN**<br>(PhysioNet DUA & CITI Gate) |
| **`GLUCOSE_ML`** | Glucose-ML Meta-Repository<br>[PhysioNet / GitHub](https://github.com/irinagain/Glucose-ML) | $N \approx 500$ across 10 consolidated studies.<br>Mixed T1D/T2D/Healthy. | Mixed: Dexcom, Medtronic, Abbott.<br>Variable sampling (5–15 min). | Heterogeneous; variable medication documentation across subsets. | Meta-dataset for cross-cohort algorithm generalizability comparison. | **PROPOSED**<br>Literature Comparison Only |

---

## 3. Track B: Longitudinal Outpatient & Hospital EHR Registry

Track B models multi-month clinical trajectories, glycemic deterioration ($\Delta \text{HbA1c} \ge +0.5\%$), medication transitions, and outpatient appointment follow-up dynamics.

| Dataset ID | Official Title & Landing | Population & Setting | Longitudinal Depth | Medication Semantic Granularity | Verified Clinical Variables | Governance & Role |
|:---|:---|:---|:---|:---|:---|:---:|
| **`SYNTH_INDIA_T2D`** | MIND-DM Synthetic Indian Outpatient Cohort (Internal Fixture) | $N=5,000$ synthetic Indian adults with T2DM.<br>Outpatient clinic follow-up. | 2 to 5 years longitudinal history.<br>Visits every 90–120 days. | Full 5-Tier Hierarchy modeled:<br>Prescription, Dispensing, Admin, Self-Report, Ingestion. | HbA1c (3-monthly), FPG, PPG, BP, BMI, Indian brand names (Metformin, Teneligliptin, Glimepiride). | **FROZEN**<br>Primary Outpatient Architecture Target |
| **`UCI_130_HOSPITALS`** | Diabetes 130-US Hospitals (1999–2008)<br>[UCI ML Repository](https://archive.ics.uci.edu/dataset/296/) | $N=101,766$ inpatient admissions across 130 US hospitals (71,518 unique patients). | Multi-encounter inpatient (1 to 14 days per stay; repeated visits). | 23 antidiabetic medications (No, Steady, Up, Down).<br>Tier: `3_ADMINISTRATION` | Inpatient encounter details, admission type, primary ICD-9 diagnosis, HbA1c result, 30-day readmission. | **FROZEN**<br>Track B Medication Transition Benchmark |
| **`MIMIC_IV_CLINICAL`** | MIMIC-IV Clinical Database v2.2<br>[PhysioNet Accession](https://physionet.org/content/mimiciv/2.2/) | $N \approx 50,000$ ICU and acute hospital admissions (Beth Israel Deaconess). | Longitudinal inpatient stays; high-density ICU telemetry. | Barcode Electronic Medication Administration (eMAR).<br>Tier: `3_ADMINISTRATION` | High-frequency lab chemistry, vitals, microbiology, medications, mortality, readmissions. | **BLOCKED-HUMAN**<br>(PhysioNet Credentialed DUA Gate) |
| **`SIDIAP`** | Information System for Primary Care (Catalonia, Spain)<br>[SIDIAP Registry](https://www.sidiap.net/) | $N > 300,000$ real-world primary care patients with T2D. | 5 to 10 years primary care outpatient EHR. | Electronic prescriptions and community pharmacy dispensing records (Tiers 1 & 2). | Comprehensive outpatient EHR: HbA1c trajectories, micro/macrovascular complications. | **EXCLUDED**<br>(EU GDPR Cross-Border DUA Gated) |
| **`DIAMOND_RCT`** | Multiple Daily Injections and CGM (DIAMOND Trial)<br>[Vivli Accession](https://vivli.org/) | $N=158$ T2D patients on MDI randomized to CGM vs SMBG. | 24-week multi-center clinical trial. | Standardized trial protocol insulin titration and self-monitoring. | HbA1c change at 12 and 24 weeks, severe hypoglycemia incidence. | **EXCLUDED**<br>(Vivli SAP Formal Review Gated) |

---

## 4. Architectural Summary: Selected Dataset Roles

```
+----------------------------------------------------------------------------------------------------+
|                               MIND-DM DATA PLATFORM COHORT SELECTION                               |
+--------------------------------------------------+-------------------------------------------------+
|   TRACK A (CGM TIME-SERIES BENCHMARKS)           |   TRACK B (OUTPATIENT EHR & MEDICATION DYNAMICS)|
+--------------------------------------------------+-------------------------------------------------+
| 1. SHANGHAI_T2DM (Frozen - Primary Benchmark)    | 1. SYNTH_INDIA_T2D (Frozen - Primary Architecture)|
|    • 105 T2D patients, 112k epochs               |    • 5,000 synthetic Indian outpatient patients    |
|    • Validates short-term glucose forecasting    |    • Validates 5-tier med ledger, PDC, & timeline   |
|                                                  |                                                 |
| 2. SHANGHAI_T1DM (Frozen - Sensitivity)          | 2. UCI_130_HOSPITALS (Frozen - Clinical Benchmark)|
|    • 12 T1D patients, 15k epochs                 |    • 101k hospital admissions, 23 med compounds    |
|    • Validates acute hypoglycemia detection      |    • Validates drug transition & readmission risk   |
+--------------------------------------------------+-------------------------------------------------+
```
