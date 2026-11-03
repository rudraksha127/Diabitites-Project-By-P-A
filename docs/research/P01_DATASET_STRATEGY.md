# MIND-DM: Candidate Dataset Strategy & Harmonization Matrix
## Document ID: `P01_DATASET_STRATEGY.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management System)  
**Programme Stage:** Prompt 01 of 54 — Research Scope, Objectives & Experimental Boundaries  
**Document Version:** 1.0.0  
**Status:** Approved Scientific Foundation  
**Companion Documents:** [P01_RESEARCH_SCOPE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_SCOPE.md) | [P01_RESEARCH_QUESTIONS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_RESEARCH_QUESTIONS.md) | [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md) | [P01_DECISION_LOG.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DECISION_LOG.md) | [P01_ACCEPTANCE_CRITERIA.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_ACCEPTANCE_CRITERIA.md)

---

## 1. Candidate Dataset Evaluation Matrix

The research programme evaluates nine candidate datasets across Track A (CGM Time-Series) and Track B (Longitudinal EHR). Under no circumstances are datasets assumed to share demographic, clinical, or temporal compatibility without verified harmonization protocols.

| Dataset Name | Track | Disease Cohort | Clinical Setting | Temporal Granularity | Patient Count / Size | Primary Modalities | Access Governance Tier |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **ShanghaiT1DM** | Track A | Type 1 Diabetes | Inpatient & Outpatient | 5-minute CGM | 12 patients (14-day CGM) | FreeStyle Libre CGM, insulin logs, meal logs | Open Research (PhysioNet / Sci Data) |
| **ShanghaiT2DM** | Track A | Type 2 Diabetes | Inpatient & Outpatient | 5-minute CGM | 100+ patients (14-day CGM) | FreeStyle Libre CGM, medication, meals | Open Research (PhysioNet / Sci Data) |
| **DiaTrend** | Track A | Type 1 Diabetes | Ambulatory / Real-world | 5-minute CGM + Wearables | 54 patients (~27,000 days) | Dexcom G6 CGM, Empatica wristband | Controlled Research (PhysioNet / Nature) |
| **Glucose-ML** | Track A | Mixed T1D / T2D | Ambulatory / Monitored | 5-minute CGM | Variable benchmark cohorts | CGM time-series, clinical covariates | Open Benchmark Repository |
| **HUPA-UCM** | Track A | Type 1 Diabetes | Outpatient / University Hosp | 5-minute CGM | Monitored clinical cohort | CGM, basal/bolus insulin, meal tags | Institutional / Academic Request |
| **UCI 130-US Hospitals** | Track B | T1D / T2D (T2D majority) | Inpatient Acute Care | Encounter-level (1999–2008) | 101,766 hospital encounters | Demographics, 23 medications, HbA1c, Readmission | Open Access (UCI ML Repository) |
| **MIMIC-IV** | Track B | High-Acuity T2D/T1D | Inpatient ICU & Emergency | Irregular hours/days | ~50,000+ ICU stays | Bedside glucose, labs, IV insulin, vital signs | Credentialed Access (PhysioNet CITI) |
| **SIDIAP** | Track B | Type 2 Diabetes | Primary Care / Outpatient | Longitudinal multi-year | Multi-million primary care pop | Longitudinal HbA1c, ATC drugs, complications | Controlled Access (Institutional DUA / IRB) |
| **DIAMOND** | Track B (A) | T1D / T2D RCT Cohorts | Ambulatory Clinical Trial | Weekly to monthly + CGM | Multi-center RCT patients | Longitudinal HbA1c, CGM, SMBG, titration | Controlled Trial Archive (Vivli / JDRF) |

---

## 2. Detailed Dataset Profiles & Limitations

### 2.1 Track A Candidates (Continuous Glucose Monitoring)

#### 1. ShanghaiT1DM & ShanghaiT2DM
- **Origin & Publication:** Shanghai Jiao Tong University Affiliated Sixth People's Hospital (Published in *Scientific Data*, Nature Publishing Group, 2023).
- **Cohort Structure:**
  - *ShanghaiT1DM:* Confirmed Type 1 Diabetes patients undergoing intensive management.
  - *ShanghaiT2DM:* Confirmed Type 2 Diabetes patients exhibiting varied medication regimens (metformin, sulfonylureas, insulin).
- **Sensor Hardware:** Abbott FreeStyle Libre Flash Glucose Monitoring System (factory-calibrated, 15-minute raw interval interpolated/stored at 5-minute regular grids).
- **Clinical Metadata:** Recorded meal timestamps and carbohydrate grams, subcutaneous insulin injection dosages and times (basal vs. bolus).
- **Known Quality Limitations:**
  - Abbott sensor warmup period (first 12 hours) exhibits elevated Mean Absolute Relative Difference (MARD).
  - Compression artefacts during sleep (PISA) are present in unsupervised ambulatory recordings.
  - Small patient sample in T1DM cohort ($N=12$) requires caution regarding patient-level cross-validation generalizability.
- **Verification Required in Prompt 02:** Confirm raw timestamp formats, whether timestamps represent local China Standard Time (UTC+8), exact missingness percentages across patient files, and whether meal/insulin logs are uniformly populated.

#### 2. DiaTrend
- **Origin & Publication:** Developed as an open-access multimodal dataset for diabetes research (*Scientific Data*, 2023).
- **Cohort Structure:** 54 individuals with Type 1 Diabetes monitored continuously in free-living conditions over extended periods.
- **Sensor Hardware:** Dexcom G6 CGM paired with Empatica E4 wristband (photoplethysmography heart rate, electrodermal activity, skin temperature, accelerometer).
- **Clinical Metadata:** Rich real-world continuous lifestyle telemetry.
- **Known Quality Limitations:**
  - Severe wearable dropout and sensor detachment during vigorous physical activity and water contact.
  - Asynchronous sampling rates (CGM at 5 min, PPG at 64 Hz, EDA at 4 Hz) requiring rigorous time-alignment.
- **Verification Required in Prompt 02:** Precise data usage agreement terms, patient-level split feasibility, and exact alignment integrity between CGM and wearable streams.

#### 3. Glucose-ML & HUPA-UCM
- **Origin & Clinical Setting:**
  - *Glucose-ML:* Curated machine learning benchmark repositories for blood glucose prediction.
  - *HUPA-UCM:* Hospital Universitario Príncipe de Asturias and Universidad Complutense de Madrid (Spain); real-world outpatient T1D recordings.
- **Strengths:** Standardized baseline comparisons in existing predictive literature.
- **Known Quality Limitations:**
  - Inconsistent preprocessing across repository forks; potential undocumented data interpolation or leakage in derived versions.
- **Verification Required in Prompt 02:** Inspect original raw files to ensure no unrecorded pre-filtering, spline smoothing, or test-set leakage has occurred.

---

### 2.2 Track B Candidates (Longitudinal EHR & Medication History)

#### 1. UCI Diabetes 130-US Hospitals (1999–2008)
- **Origin & Publication:** Strack et al., *Computers in Biology and Medicine*, 2014.
- **Cohort Structure:** 101,766 inpatient admissions across 130 US hospitals representing diabetic patients admitted for acute care.
- **Variables & Structure:**
  - 50 features including patient demographics, admission source, discharge disposition, medical specialty.
  - 23 specific anti-diabetic medications tracked by dynamic status: `No`, `Steady`, `Up`, `Down`.
  - Laboratory HbA1c result: Categorical (`>8`, `>7`, `Norm`, `None` [not tested]).
  - Primary Clinical Endpoint: 30-day hospital readmission (`<30 days`, `>30 days`, `NO`).
- **Known Quality Limitations & Incompatibilities:**
  > [!WARNING]
  > **Clinical Setting Warning:** UCI 130-US Hospitals is strictly an **inpatient hospital readmission** dataset, NOT an outpatient chronic glycemic trajectory dataset.
  - $\text{HbA}_{1c}$ is recorded only as a coarse categorical variable, not a continuous percentage.
  - $\text{HbA}_{1c}$ was not tested in over $80\%$ of encounters (informative missingness reflecting hospital testing practices in 1999–2008).
  - Outpatient longitudinal follow-up after 30 days is absent.
- **MIND-DM Role:** Benchmarking inpatient medication change associations and readmission risk models; explicitly segregated from outpatient deterioration tasks.

#### 2. MIMIC-IV (v2.x / v3.x)
- **Origin & Governance:** Beth Israel Deaconess Medical Center, Boston MA; PhysioNet. Requires human subjects CITI training and formal PhysioNet Data Use Agreement (DUA).
- **Cohort Structure:** High-acuity ICU and Emergency Department patients.
- **Variables & Modalities:**
  - Bedside point-of-care capillary glucose (fingerstick) and laboratory arterial/venous blood chemistry.
  - High-resolution medication administration records (eMAR): Intravenous regular insulin infusions, sliding scale subcutaneous boluses, oral agents.
  - High-frequency physiologic telemetry (heart rate, invasive arterial pressure, oxygen saturation).
- **Known Quality Limitations:**
  - Extreme acute illness confounding: Sepsis, surgical trauma, vasopressor administration, and parenteral nutrition severely distort glucose homeostasis.
  - Post-discharge outpatient follow-up is sparse.
- **MIND-DM Role:** In-hospital acute glycemic instability, intravenous insulin response dynamics, and critical care risk stratification.

#### 3. SIDIAP (Information System for Research in Primary Care)
- **Origin & Governance:** Primary care EHR database covering 80% of the population of Catalonia (Spain). Highly controlled access governed by the IDIAP Jordi Gol ethics committee.
- **Cohort Structure:** Real-world longitudinal primary care T2D cohort followed over decades.
- **Variables & Modalities:** Serial outpatient laboratory $\text{HbA}_{1c}$, serum creatinine, eGFR, lipid panels, prescription and pharmacy dispensing (ATC codes), ICD-10 diagnostic codes, microvascular and macrovascular complications.
- **MIND-DM Role:** The gold-standard clinical reference for Track B Tasks C (Longitudinal Deterioration) and Task D (Long-Term Complications). Subject to external protocol approval.

#### 4. DIAMOND Randomized Controlled Trial
- **Origin & Governance:** Beck et al., *JAMA* 2017. Clinical trial evaluating CGM versus standard blood glucose monitoring in adults with T1D/T2D receiving multiple daily injections.
- **Structure:** Multi-center randomized trial with both longitudinal clinical outcomes (HbA1c change at 24 weeks) and dense CGM recordings.
- **MIND-DM Role:** Candidate bridging dataset for late-stage hierarchical validation.

---

## 3. Data Harmonization & Standardization Principles

To ensure scientific validity across disparate data sources, the following harmonization rules are strictly enforced:

### 3.1 Unit Normalization
- All glucose concentrations must be harmonized to milligrams per deciliter ($\text{mg/dL}$):
  $$\text{Glucose (mg/dL)} = \text{Glucose (mmol/L)} \times 18.0182$$
- All glycated hemoglobin values must support dual-reporting in DCCT percentage ($\%$) and IFCC units ($\text{mmol/mol}$):
  $$\text{HbA}_{1c}\text{ (mmol/mol)} = (\text{HbA}_{1c}\text{ [\%]} - 2.15) \times 10.929$$

### 3.2 Common Data Models (CDM) & Ontologies
For longitudinal Track B data:
- **Laboratory Tests:** Standardized to Logical Observation Identifiers Names and Codes (LOINC) (e.g., LOINC 4548-4 for $\text{HbA}_{1c}$).
- **Medications:** Standardized to WHO Anatomical Therapeutic Chemical (ATC) classification or RxNorm ingredient concepts:
  - Biguanides (Metformin): ATC `A10BA02`
  - SGLT2 Inhibitors: ATC `A10BK`
  - GLP-1 Receptor Agonists: ATC `A10BJ`
  - DPP-4 Inhibitors: ATC `A10BH`
  - Sulfonylureas: ATC `A10BB`
  - Insulins: ATC `A10A`
- **Clinical Diagnoses:** Standardized to ICD-10-CM codes.

### 3.3 The Prohibition of Cross-Cohort Pooling
> [!CAUTION]
> **Strict Prohibition of Direct Dataset Concatenation:**  
> Candidate datasets cannot be concatenated into pooled training sets without prior:
> 1. Formal demographic and clinical covariate balance testing.
> 2. Verification of identical outcome definitions and sampling mechanics.
> 3. Empirical measurement of cross-dataset domain shift.
> 4. Explicit architectural support for multi-task or domain-adversarial representations.

---

## 4. Verification Checklist for Subsequent Prompts

Prior to data ingestion in Prompt 02 and Prompt 03, the following technical and legal parameters must be verified for each candidate dataset:

- [ ] Confirm exact licensing terms (e.g., ODC-BY, PhysioNet Credentialed DUA, CC-BY 4.0).
- [ ] Verify timestamp conventions (UTC vs. local timezone, daylight saving offsets).
- [ ] Verify exact device models and hardware firmware versions where available.
- [ ] Determine patient-level identifier integrity (ensuring no re-used or shared IDs).
- [ ] Audit raw files for corrupted lines, missing header rows, and encoding discrepancies (UTF-8 vs Latin-1).
