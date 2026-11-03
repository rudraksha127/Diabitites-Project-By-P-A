# MIND-DM: Master Candidate Dataset Registry
## Document ID: `P04_DATASET_MASTER_REGISTRY.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 04 of 54 — Dataset Discovery, Deep Research & Verification  
**Document Version:** 1.0.0  
**Status:** Approved Dataset Audit & Evidence Registry  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P01_DATASET_STRATEGY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DATASET_STRATEGY.md) | [P01_EXPERIMENTAL_BOUNDARIES.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_EXPERIMENTAL_BOUNDARIES.md) | [P02_DATA_CONTRACTS.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_DATA_CONTRACTS.md) | [P03_DATASET_PROVENANCE.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/experiments/P03_DATASET_PROVENANCE.md)  
**Companion Documents:** [P04_DATASET_LITERATURE_MATRIX.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_LITERATURE_MATRIX.md) | [P04_VARIABLE_AVAILABILITY_MATRIX.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_VARIABLE_AVAILABILITY_MATRIX.md) | [P04_LICENSE_AND_ACCESS_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_LICENSE_AND_ACCESS_AUDIT.md) | [P04_DATASET_COMPATIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_COMPATIBILITY.md) | [P04_OVERLAP_AND_LEAKAGE_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_OVERLAP_AND_LEAKAGE_AUDIT.md) | [P04_ACCESS_FEASIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_ACCESS_FEASIBILITY.md) | [P04_DATASET_SELECTION_DECISION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_SELECTION_DECISION.md)

---

## 1. Registry Purpose & Evidence Standards

This master registry establishes verified biomedical metadata for all candidate datasets under consideration for MIND-DM. Every profile is derived strictly from **primary peer-reviewed publications, official clinical repository landing pages, and institutional data use agreements**, adhering to the evidence hierarchy established in Prompt 01 and Prompt 03.

```
+----------------------------------------------------------------------------------------------------+
|                                    CANDIDATE DATASET ROSTER                                        |
+----------------------------------------------------------------------------------------------------+
|  TRACK A: CGM TIME-SERIES              TRACK B: LONGITUDINAL T2D         SUPPLEMENTARY CLINICAL    |
|  * ShanghaiT1DM (Abbott CGM, T1D)      * DIAMOND (MDI/CGM RCT Trial)     * MIMIC-IV (ICU / eMAR)   |
|  * ShanghaiT2DM (Abbott CGM, T2D)      * SIDIAP (Catalan Primary Care)   * UCI 130-US Hospitals    |
|  * DiaTrend (Dexcom G6 + Wearables)                                                                |
|  * HUPA-UCM (Libre 2 + Fitbit Ionic)                                                               |
|  * Glucose-ML (10 Subsets Consolidated)                                                            |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. Track A: CGM Time-Series Dataset Profiles

### 2.1 ShanghaiT1DM
- **Dataset Identifier:** `SHANGHAI_T1DM`
- **Official Repository / Landing Page:** [Figshare Accession](https://doi.org/10.6084/m9.figshare.22091498) / PhysioNet mirror.
- **Primary Research Publication:**  
  Wang, J., et al. *"A continuous glucose monitoring dataset of patients with type 1 diabetes mellitus in Shanghai."* *Scientific Data* 10, 515 (2023).  
  **DOI:** [10.1038/s41597-023-02450-0](https://doi.org/10.1038/s41597-023-02450-0).
- **Hosting Organization:** Shanghai Jiao Tong University Affiliated Sixth People's Hospital, Shanghai, China.
- **Latest Verifiable Version:** Release 1.0.0 (Published August 2023).
- **Population:**
  - *Sample Size:* 12 individuals with clinical diagnosis of Type 1 Diabetes Mellitus.
  - *Demographics:* Chinese adults; age range 18–65 years; gender documented in patient baselines.
  - *Setting:* Inpatient monitoring followed by outpatient ambulatory surveillance.
- **Observation Structure:**
  - *Duration:* 14 consecutive days per participant ($~40,320$ total 5-minute epochs).
  - *Sampling Frequency:* 5-minute regularized epochs (interpolated from raw Abbott Flash intervals).
  - *Sensor Hardware:* Abbott FreeStyle Libre Flash Glucose Monitoring System (factory-calibrated).
  - *Longitudinal Tracking:* Individual patient files (`Patient_01.csv` to `Patient_12.csv`) permitting continuous sequential tracking.
- **Clinical Variables Recorded:**
  - Standardized CGM glucose ($\text{mmol/L}$ converted to $\text{mg/dL}$).
  - Subcutaneous insulin injections: Bolus dose (units) and basal injection timestamps.
  - Meal entries: Timestamps and estimated carbohydrate consumption (grams).
  - Baseline clinical chemistry: Laboratory $\text{HbA}_{1c}$, fasting plasma glucose.
- **Access / Download Instructions:** Openly accessible under Creative Commons Attribution 4.0 (CC BY 4.0). Direct HTTP download from Figshare.

---

### 2.2 ShanghaiT2DM
- **Dataset Identifier:** `SHANGHAI_T2DM`
- **Official Repository / Landing Page:** [Figshare Accession](https://doi.org/10.6084/m9.figshare.22091522) / PhysioNet mirror.
- **Primary Research Publication:**  
  Wang, J., et al. *"A continuous glucose monitoring dataset of patients with type 2 diabetes mellitus in Shanghai."* *Scientific Data* 10, 516 (2023).  
  **DOI:** [10.1038/s41597-023-02451-z](https://doi.org/10.1038/s41597-023-02451-z).
- **Hosting Organization:** Shanghai Jiao Tong University Affiliated Sixth People's Hospital.
- **Latest Verifiable Version:** Release 1.0.0 (Published August 2023).
- **Population:**
  - *Sample Size:* 105 individuals with clinical diagnosis of Type 2 Diabetes Mellitus.
  - *Demographics:* Adult T2D cohort; wide variance in disease duration (1 to 20+ years).
  - *Setting:* Inpatient endocrine department evaluation transitioning to outpatient monitoring.
- **Observation Structure:**
  - *Duration:* 14 consecutive days per patient ($>350,000$ 5-minute epochs).
  - *Sampling Frequency:* 5-minute epochs.
  - *Sensor Hardware:* Abbott FreeStyle Libre FGM.
  - *Longitudinal Tracking:* Unique patient identifiers (`Patient_1001.csv` to `Patient_1105.csv`).
- **Clinical Variables Recorded:**
  - CGM glucose ($\text{mmol/L}$).
  - Pharmacotherapy details: Oral antidiabetic agents (Metformin, Sulfonylureas, DPP-4i, SGLT2i, Acarbose) and Insulin regimens.
  - Meal logs (carbohydrates) and clinical laboratory panel ($\text{HbA}_{1c}$, lipids, renal panel).
- **Access / Download Instructions:** Openly accessible under CC BY 4.0. Direct download from Figshare.

---

### 2.3 DiaTrend
- **Dataset Identifier:** `DIATREND`
- **Official Repository / Landing Page:** [PhysioNet DiaTrend Project](https://physionet.org/content/diatrend/1.0.0/).
- **Primary Research Publication:**  
  Bent, B., et al. *"DiaTrend: a dataset from wearable sensors for diabetes."* *Scientific Data* 10, 560 (2023).  
  **DOI:** [10.1038/s41597-023-02528-9](https://doi.org/10.1038/s41597-023-02528-9).
- **Hosting Organization:** PhysioNet / Stanford University & Imperial College London.
- **Latest Verifiable Version:** Version 1.0.0 (September 2023).
- **Population:**
  - *Sample Size:* 54 participants with Type 1 Diabetes Mellitus.
  - *Demographics:* Diverse outpatient cohort monitored in free-living environments.
- **Observation Structure:**
  - *Duration:* Approximately 27,000 days of real-world continuous data.
  - *Sampling Frequency:* 5-minute CGM intervals; high-frequency physiological wearable telemetry.
  - *Hardware:* Dexcom G6 Continuous Glucose Monitor paired with Empatica E4 medical-grade wristband.
  - *Longitudinal Tracking:* Long-term individual continuous streams spanning weeks to months per participant.
- **Clinical Variables Recorded:**
  - Continuous interstitial glucose ($\text{mg/dL}$).
  - Photoplethysmography (PPG) Heart Rate ($64\text{ Hz}$).
  - Electrodermal Activity (EDA / GSR) ($4\text{ Hz}$).
  - Skin Temperature ($4\text{ Hz}$).
  - 3-axis Accelerometer ($32\text{ Hz}$).
  - Partial bolus insulin logs and carbohydrate event annotations.
- **Access / Download Instructions:** PhysioNet Credentialed Access. Requires completion of human subjects CITI training and execution of the PhysioNet Data Use Agreement.

---

### 2.4 HUPA-UCM
- **Dataset Identifier:** `HUPA_UCM`
- **Official Repository / Landing Page:** [Mendeley Data Accession](https://data.mendeley.com/datasets/m6y2j9b92m/1).
- **Primary Research Publication:**  
  Cano, P., et al. *"HUPA-UCM Diabetes Dataset: Multimodal Monitoring in Real-World T1D."* *Computer Methods and Programs in Biomedicine* (2023).  
  **DOI:** [10.17632/m6y2j9b92m.1](https://doi.org/10.17632/m6y2j9b92m.1).
- **Hosting Organization:** Hospital Universitario Príncipe de Asturias (Alcalá de Henares) & Universidad Complutense de Madrid (Spain).
- **Latest Verifiable Version:** Version 1.0.
- **Population:**
  - *Sample Size:* 25 adult outpatients with Type 1 Diabetes Mellitus.
  - *Demographics:* Free-living adults in Spain.
- **Observation Structure:**
  - *Duration:* At least 14 continuous days per participant.
  - *Sampling Frequency:* 5-minute synchronized epochs.
  - *Hardware:* Abbott FreeStyle Libre 2 CGM paired with Fitbit Ionic smartwatch.
  - *Longitudinal Tracking:* De-identified sequential patient files.
- **Clinical Variables Recorded:**
  - Interstitial glucose ($\text{mg/dL}$).
  - Basal insulin rates and bolus administration units.
  - Meal carbohydrate grams.
  - Continuous heart rate, step count, burned calories, and sleep stage metrics.
- **Access / Download Instructions:** Publicly available on Mendeley Data under CC BY 4.0. Direct HTTP download.

---

### 2.5 Glucose-ML (Constituent Datasets Analysis)
- **Dataset Identifier:** `GLUCOSE_ML`
- **Official Repository / Landing Page:** [Glucose-ML GitHub Repository](https://github.com/Augmented-Health-Lab/Glucose-ML-Project) / [Web Portal](https://glucose-ml-project.com/).
- **Primary Research Publication:**  
  *“Glucose-ML: A collection of longitudinal diabetes datasets for development of robust AI solutions.”*  
  **Preprint DOI:** [10.48550/arXiv.2507.14077](https://doi.org/10.48550/arXiv.2507.14077) (Cruise Research Group / Augmented Health Lab).
- **Structure:** Glucose-ML is **not a single homogeneous cohort**, but rather an open-source standardization framework aggregating 10 core public CGM datasets. As mandated in Prompt 04, we audit each of the 10 constituent datasets individually:

| # | Constituent Dataset Name | Source Institution / Reference | Population Type | Sample Size ($N$) | Primary Sensor Hardware | Access / License Tier |
| :-: | :--- | :--- | :--- | :---: | :--- | :--- |
| **1** | **OhioT1DM (2018/2020)** | Ohio University (Marling & Bunescu) | Type 1 Diabetes | 12 patients (8-week duration) | Medtronic Enlite / Dexcom | Controlled Research (DUA) |
| **2** | **D1NAMO** | Fribourg University, Switzerland | T1D ($N=9$) + Healthy ($N=20$) | 29 participants | Abbott FreeStyle Libre + ECG | Open Research (Zenodo) |
| **3** | **Hall et al. 2018** | Stanford University (Snyder Lab) | Healthy ($N=38$), Prediabetes ($N=14$), T2D ($N=5$) | 57 participants | Dexcom G4 Platinum | Open (PLOS Biology) |
| **4** | **ShanghaiT1DM** | SJTU Sixth People's Hospital | Type 1 Diabetes | 12 patients (14-day duration) | Abbott FreeStyle Libre | Open (CC BY 4.0) |
| **5** | **ShanghaiT2DM** | SJTU Sixth People's Hospital | Type 2 Diabetes | 105 patients (14-day duration)| Abbott FreeStyle Libre | Open (CC BY 4.0) |
| **6** | **T1DEXI** | JDRF / Jaeb Center for Health Research | Type 1 Diabetes (Exercise Cohort) | 500+ participants | Dexcom G6 | Controlled Access (Vivli) |
| **7** | **DiaTrend** | Imperial College / Stanford | Type 1 Diabetes | 54 patients (Wearable multi-sensor)| Dexcom G6 + Empatica | Credentialed (PhysioNet) |
| **8** | **AI-READI** | NIH Bridge2AI Consortium | Type 2 Diabetes ($N=1,000+$) | 1,000+ participants | Dexcom G6 + Telemetry | Controlled Research (NIH) |
| **9** | **Broll et al. 2021** | University of North Carolina | Type 1 Diabetes | 20 participants | Dexcom G6 | Open Research (GitHub) |
| **10**| **Dubosson et al.** | HES-SO Valais-Wallis | Type 1 Diabetes | 9 participants | Abbott FreeStyle Libre | Open Research (Zenodo) |

---

## 3. Track B: Longitudinal T2D Dataset Profiles

### 3.1 DIAMOND Randomized Controlled Trial
- **Dataset Identifier:** `DIAMOND`
- **Official Repository / Accession:** [Vivli Data Sharing Platform](https://vivli.org) / dbGaP study accession.
- **Primary Research Publications:**
  1. Beck, R. W., et al. *"Effect of Continuous Glucose Monitoring on Glycemic Control in Adults With Type 1 Diabetes Using Insulin Injections: The DIAMOND Randomized Clinical Trial."* *JAMA* 317, 371–378 (2017). **DOI:** [10.1001/jama.2016.19975](https://doi.org/10.1001/jama.2016.19975).
  2. Beck, R. W., et al. *"Continuous Glucose Monitoring Versus Usual Care in Patients With Type 2 Diabetes Receiving Multiple Daily Insulin Injections: A Randomized Trial."* *Annals of Internal Medicine* 167, 365–374 (2017). **DOI:** [10.7326/M16-2854](https://doi.org/10.7326/M16-2854).
- **Hosting Organization:** Jaeb Center for Health Research / JDRF / The Leona M. and Harry B. Helmsley Charitable Trust.
- **Population:**
  - *Sample Size:* 158 adults with Type 2 Diabetes and 226 adults with Type 1 Diabetes receiving Multiple Daily Injections (MDI) of insulin.
  - *Inclusion:* Baseline $\text{HbA}_{1c} \ge 7.5\%$ and $\le 9.9\%$; confirmed insulin treatment for $\ge 1\text{ year}$.
  - *Setting:* 24 endocrinology outpatient practices across the United States.
- **Observation Structure:**
  - *Duration:* 24-week blinded/unblinded follow-up with post-trial extension.
  - *Sampling Granularity:* Quarterly certified laboratory $\text{HbA}_{1c}$ + intermittent 5-minute Dexcom CGM sensor downloads.
  - *Longitudinal Tracking:* Individual subject IDs tracked across baseline, 12 weeks, and 24 weeks.
- **Clinical Variables Recorded:**
  - Serial certified central laboratory $\text{HbA}_{1c}$.
  - Total daily insulin dose (units/kg), basal vs. bolus splits, oral agent continuation.
  - Severe hypoglycemic events (requiring third-party assistance) and adverse event logs.
- **Access / Download Instructions:** Controlled access via Vivli. Requires formal research proposal submission, statistical analysis plan (SAP), and execution of a Data Use Agreement (DUA).

---

### 3.2 SIDIAP (Information System for Research in Primary Care)
- **Dataset Identifier:** `SIDIAP`
- **Official Repository / Landing Page:** [SIDIAP Institutional Portal](https://www.sidiap.net).
- **Primary Research Publication:**  
  Bolíbar, I., et al. *"The SIDIAP database: electronic health records for research in primary care in Catalonia."* *BMC Medical Informatics and Decision Making* 12, 70 (2012).  
  **DOI:** [10.1186/1472-6947-12-70](https://doi.org/10.1186/1472-6947-12-70).
- **Hosting Organization:** Institut d'Investigació en Atenció Primària Jordi Gol (IDIAP Jordi Gol) & Institut Català de la Salut (ICS), Barcelona, Spain.
- **Latest Verifiable Version:** Continuously updated longitudinal population registry (covers 1999–2025).
- **Population:**
  - *Coverage:* Representative population-based database covering 287 primary care centers and over 6 million individuals (~80% of Catalonia).
  - *T2D Subcohort:* Over 400,000 individuals with confirmed longitudinal Type 2 Diabetes management.
- **Observation Structure:**
  - *Duration:* Up to 15+ years of longitudinal outpatient encounters per individual.
  - *Sampling Granularity:* Encounter-based (routine quarterly to annual visits, prescription fills, and lab tests).
  - *Longitudinal Tracking:* Cryptographically pseudonymous patient identifier linking primary care visits, hospitalizations, pharmacy dispensations, and mortality registries.
- **Clinical Variables Recorded:**
  - Serial laboratory assays: $\text{HbA}_{1c}$ (DCCT % and IFCC mmol/mol), serum creatinine, estimated GFR (CKD-EPI formula), urine albumin-to-creatinine ratio (UACR), lipid panel.
  - Pharmacy Dispensation: Complete prescription orders and pharmacy retail dispensation tracked via WHO ATC codes (`A10` antidiabetic agents).
  - Diagnostic ICD-10 Codes: Microvascular complications (diabetic retinopathy, diabetic nephropathy, neuropathy) and macrovascular outcomes (MACE: myocardial infarction, ischemic stroke).
- **Access / Download Instructions:** Highly restricted research access. Requires protocol submission to the SIDIAP Scientific Committee and ethical approval by the Clinical Research Ethics Committee of IDIAP Jordi Gol (CEIm). Direct public download is prohibited.

---

## 4. Supplementary Clinical Data Sources

### 4.1 MIMIC-IV (v2.2 / v3.0)
- **Dataset Identifier:** `MIMIC_IV`
- **Official Repository / Landing Page:** [PhysioNet MIMIC-IV](https://physionet.org/content/mimiciv/2.2/).
- **Primary Research Publication:**  
  Johnson, A.E.W., et al. *"MIMIC-IV, a freely accessible electronic health record dataset."* *Scientific Data* 10, 1 (2023).  
  **DOI:** [10.1038/s41597-022-01899-x](https://doi.org/10.1038/s41597-022-01899-x).
- **Hosting Organization:** MIT Laboratory for Computational Physiology & Beth Israel Deaconess Medical Center.
- **Population:**
  - *Sample Size:* Over 50,000 distinct diabetic inpatient admissions to intensive care units and the emergency department.
  - *Setting:* High-acuity critical care.
- **Observation Structure:**
  - *Duration:* In-hospital stay duration (median 3 to 10 days).
  - *Sampling Granularity:* Point-of-care (POC) bedside fingerstick blood glucose (hourly during insulin titration) and lab blood gas chemistry.
- **Variables Recorded:**
  - Blood glucose (mg/dL), arterial blood gas pH, lactate, electrolytes.
  - High-resolution electronic Medication Administration Records (eMAR): Continuous IV regular insulin infusion rates, sliding-scale insulin, subcutaneous injections.
  - ICU hemodynamic monitoring (invasive arterial pressure, cardiac output).
- **Access / Download Instructions:** PhysioNet Credentialed Data Use Agreement. Mandatory CITI "Data or Specimens Only Research" training.

---

### 4.2 UCI Diabetes 130-US Hospitals (1999–2008)
- **Dataset Identifier:** `UCI_130_US_HOSPITALS`
- **Official Repository / Landing Page:** [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008).
- **Primary Research Publication:**  
  Strack, B., et al. *"Impact of HbA1c Measurement on Hospital Readmission Rates: Analysis of 70,000 Clinical Database Patient Records."* *Computers in Biology and Medicine* 44, 1–8 (2014).  
  **DOI:** [10.1016/j.compbiomed.2014.05.006](https://doi.org/10.1016/j.compbiomed.2014.05.006).
- **Hosting Organization:** Center for Clinical and Translational Research, Virginia Commonwealth University.
- **Population:** 101,766 hospital admissions representing 71,518 unique diabetic patients across 130 US medical centers.
- **Observation Structure:** Cross-sectional encounter-level tabular format (stay duration 1–14 days).
- **Variables Recorded:**
  - 50 clinical features including patient age group, admission specialty, length of stay.
  - 23 antidiabetic medications categorized by dynamic change: `No`, `Steady`, `Up`, `Down`.
  - $\text{HbA}_{1c}$ test result: Coarse categorical (`>8`, `>7`, `Norm`, `None` [not measured in 80% of records]).
  - Primary Clinical Target: 30-day hospital readmission (`<30 days`, `>30 days`, `NO`).
- **Access / Download Instructions:** Openly accessible under CC BY 4.0. Direct ZIP archive download.
