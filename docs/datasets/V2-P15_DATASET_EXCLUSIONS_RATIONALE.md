# MIND-DM — Dataset Exclusions & Clinical Confounding Rationale

**Document Identifier:** `V2-P15-EXC-01`  
**Classification:** Biomedical Informatics & Scientific Research Rationale  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Executive Summary & Exclusion Principles

A foundational principle of trustworthy clinical artificial intelligence is **population and setting alignment**. Training a machine learning model on data from an inappropriate clinical context—such as using intensive care unit (ICU) hemodynamics to predict outpatient chronic diabetes progression—creates severe inductive bias, algorithmic confounding, and dangerous clinical recommendations.

This document records the rigorous scientific, clinical, and regulatory justifications for excluding or gating specific high-profile biomedical datasets from the primary MIND-DM development pipeline.

---

## 2. Detailed Exclusion & Gating Rationales

### 2.1 MIMIC-IV Clinical Database (`MIMIC_IV_CLINICAL`)
- **Setting:** Intensive Care Units (ICU) and Emergency Departments at Beth Israel Deaconess Medical Center, Boston, USA.
- **Disposition:** **BLOCKED-HUMAN & EXCLUDED FROM PRIMARY OUTPATIENT MODELING**.
- **Clinical & Scientific Rationale:**
  1. *Acuity Confounding:* ICU patients experience acute critical illness (septic shock, acute myocardial infarction, ketoacidosis, acute kidney injury) requiring mechanical ventilation, intravenous vasopressors, and continuous intravenous insulin titrations. 
  2. *Physiological Distortion:* Blood glucose dynamics in critically ill ICU patients are dominated by stress-induced hyperglycemia, severe systemic inflammatory response syndrome (SIRS), and erratic enteral/parenteral nutrition. These dynamics bear zero resemblance to chronic, stable ambulatory outpatient T2DM follow-up.
  3. *Medication Misalignment:* Intravenous insulin drip rates cannot be translated into outpatient oral antidiabetic therapy (e.g. Metformin, SGLT2i, DPP-4i) or subcutaneous basal regimens.
  4. *Legal / Credentialing Gate:* Access requires CITI Program training and institutional PhysioNet DUA execution, which cannot be executed autonomously by an AI agent.

### 2.2 DiaTrend Continuous Telemetry (`DIATREND`)
- **Setting:** Ambulatory outpatient monitoring with Dexcom G6 CGM and Empatica E4 wristbands ($N=54$).
- **Disposition:** **BLOCKED-HUMAN (PENDING HUMAN CREDENTIALING)**.
- **Scientific Rationale:**
  1. *Clinical Quality:* Highly valuable high-density telemetry dataset capturing interstitial glucose, electrodermal activity (EDA), skin temperature, and pulse rate.
  2. *Access Impediment:* Hosted on PhysioNet under Restricted Access. Requires human investigator credentialing and project proposal sign-off.
  3. *Project Action:* Marked as `BLOCKED-HUMAN`. Preserved as a candidate for secondary multi-modal sensor fusion once human institutional access is approved.

### 2.3 SIDIAP Primary Care Database (`SIDIAP`)
- **Setting:** Catalonia (Spain) Public Healthcare System Primary Care EHR ($N > 300,000$ T2D patients).
- **Disposition:** **EXCLUDED FOR INITIAL MVP ROADMAP**.
- **Scientific & Administrative Rationale:**
  1. *High Clinical Suitability vs. Prohibitive Access Barrier:* SIDIAP is an ideal longitudinal outpatient primary care dataset capturing 5–10 years of general practitioner visits, electronic prescriptions, and community pharmacy dispensing.
  2. *Administrative Lead Time:* Access requires a formal research protocol submission to the CEIC Ethical Committee (IDIAPJGol), Spanish academic co-investigators, and bilateral cross-border data transfer agreements under European Union General Data Protection Regulation (EU GDPR) Chapter V. Typical lead times exceed 9 to 12 months.
  3. *Decision:* Incompatible with early MVP validation timelines. Excluded from primary pipeline; deferred to Phase 6 international expansion.

### 2.4 DIAMOND Randomized Controlled Trial (`DIAMOND_RCT`)
- **Setting:** Multi-center randomized controlled trial comparing CGM to self-monitoring of blood glucose (SMBG) in adults with T2D on multiple daily injections ($N=158$).
- **Disposition:** **EXCLUDED FOR INITIAL MVP ROADMAP**.
- **Scientific & Legal Rationale:**
  1. *Trial Protocol Bias:* Patients in clinical trials follow rigid study visit schedules, frequent study-nurse check-ins, and mandatory device calibrations that do not reflect routine real-world outpatient practice in India.
  2. *Data Governance Barrier:* Data is hosted in the Vivli clinical trial data repository, requiring Independent Review Panel (IRP) approval, formal Statistical Analysis Plan (SAP) submission, and sponsor contract negotiation.

### 2.5 Real Indian Outpatient Partner Clinical EHR (D-016 Context)
- **Setting:** Private outpatient diabetes clinics and polyclinics in Tier-1/Tier-2 Indian cities.
- **Disposition:** **PENDING HUMAN PARTNERSHIP SIGN-OFF (D-016)**.
- **Context & Operational Reality:**
  1. *No Fabricated Clinical Data:* Real outpatient EHR records from Indian clinics cannot be accessed until formal institutional partnerships, Data Processing Agreements (DPA), and patient consent protocols are signed by authorized clinic management.
  2. *Engineering Mitigation:* In accordance with Decisions D-003, D-004, and D-016, primary architecture validation proceeds using high-fidelity **Synthetic Indian Outpatient Cohort Fixtures (`SYNTH_INDIA_T2D`)** built on published Indian epidemiological parameters (ICMR-INDIAB), while algorithmic time-series benchmarks are validated on frozen open datasets (`SHANGHAI_T2DM`, `UCI_130_HOSPITALS`).

---

## 3. Summary of Exclusion Classifications

| Dataset ID | Primary Reason for Exclusion / Gating | Operational Gate Type |
|:---|:---|:---:|
| **`MIMIC_IV_CLINICAL`** | Acute ICU confounding & stress hyperglycemia; PhysioNet CITI gate | **BLOCKED-HUMAN** |
| **`DIATREND`** | PhysioNet Restricted Access DUA credentialing gate | **BLOCKED-HUMAN** |
| **`SIDIAP`** | 9–12 month CEIC ethics lead time & EU GDPR transfer barriers | **EXCLUDED** |
| **`DIAMOND_RCT`** | Rigid trial protocol bias & Vivli IRP review gate | **EXCLUDED** |
| **Real Indian Clinic EHR** | Pending institutional clinical partnership execution (D-016) | **BLOCKED-HUMAN (D-016)** |
