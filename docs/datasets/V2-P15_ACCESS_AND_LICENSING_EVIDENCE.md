# MIND-DM — Dataset Access, Licensing & Legal Compliance Evidence

**Document Identifier:** `V2-P15-LIC-01`  
**Classification:** Legal & Data Governance Documentation  
**Frameworks:** Creative Commons (CC BY 4.0), PhysioNet DUA, EU GDPR, Indian DPDP Act 2023  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Executive Summary & Legal Principles

The ingestion and utilization of biomedical datasets in MIND-DM are governed by four inviolable legal principles:
1. **Zero Unlicensed Data Ingestion:** No dataset may be pulled, preprocessed, or used for model training without documented verification of its license terms and data use conditions.
2. **Strict Credentialing Boundaries (BLOCKED-HUMAN Gate):** Autonomous AI agents must never attempt to bypass, forge, or impersonate human credentials for restricted repositories (e.g. CITI training on PhysioNet). Restricted datasets remain blocked until an authorized human investigator executes the formal agreement.
3. **Data Sovereignty Compliance (DPDP Act 2023):** Primary datasets and derived feature matrices must reside within sovereign infrastructure in AWS Mumbai (`ap-south-1`).
4. **Prohibition on Re-Identification:** In accordance with PhysioNet and open-access ethical covenants, any attempt to link de-identified subjects to real-world identities or external databases is strictly prohibited.

---

## 2. Dataset Licensing & Access Evidence Audit

### 2.1 Shanghai Continuous Glucose Monitoring Datasets (`SHANGHAI_T2DM` & `SHANGHAI_T1DM`)
- **Accession URL:** [Figshare Accession 22091498](https://doi.org/10.6084/m9.figshare.22091498) / Nature Scientific Data (2023).
- **License Type:** **Creative Commons Attribution 4.0 International (CC BY 4.0)**.
- **Commercial & Research Permissions:**
  - Share (copy and redistribute in any medium or format).
  - Adapt (remix, transform, and build upon the material for any purpose, even commercially).
  - Attribution: Must give appropriate credit to original authors (*Wang, J., et al., Scientific Data 10, 515 (2023)*).
- **Credentialing Gate:** None. Open direct public HTTP download.
- **De-Identification Status:** Fully de-identified; patient IDs replaced with anonymous identifiers (`Patient_01` to `Patient_105`).
- **MIND-DM Legal Clearance:** **APPROVED & CLEARED FOR USE**.

### 2.2 Diabetes 130-US Hospitals (`UCI_130_HOSPITALS`)
- **Accession URL:** [UCI Machine Learning Repository: Diabetes 130-US Hospitals](https://archive.ics.uci.edu/dataset/296/)
- **Original Source:** Strack, B., et al. *"Impact of HbA1c Measurement on Hospital Readmission Rates: Analysis of 70,000 Clinical Database Records."* *BioMed Research International* (2014).
- **License Type:** **Creative Commons Attribution 4.0 International (CC BY 4.0)**.
- **Commercial & Research Permissions:** Open academic and commercial reuse with standard citation.
- **Credentialing Gate:** None. Open public download.
- **De-Identification Status:** Fully de-identified under HIPAA Safe Harbor; patient and encounter numbers are cryptographic surrogate keys.
- **MIND-DM Legal Clearance:** **APPROVED & CLEARED FOR USE**.

### 2.3 MIND-DM Synthetic Indian Outpatient Cohort (`SYNTH_INDIA_T2D`)
- **Provenance:** Internally generated synthetic cohort designed by the MIND-DM engineering team.
- **License Type:** **Proprietary & Open Source Dual License (Apache 2.0 / MIND-DM IP)**.
- **Privacy & Regulatory Status:** Contains **zero real patient PHI**. Constructed using published Indian epidemiological parameters (ICMR-INDIAB study). Fully compliant with Indian DPDP Act 2023.
- **MIND-DM Legal Clearance:** **APPROVED & CLEARED FOR USE (PRIMARY OUTPATIENT TARGET)**.

### 2.4 HUPA-UCM Type 1 Diabetes Dataset (`HUPA_UCM`)
- **Accession URL:** [Zenodo Accession 7733470](https://doi.org/10.5281/zenodo.7733470)
- **Primary Citation:** Martin-Ramos, M. et al., Universidad Complutense de Madrid / Hospital Universitario Príncipe de Asturias (2023).
- **License Type:** **Creative Commons Attribution 4.0 International (CC BY 4.0)**.
- **Credentialing Gate:** None. Direct open access.
- **MIND-DM Legal Clearance:** **APPROVED FOR SECONDARY BENCHMARK EVALUATION**.

---

## 3. Blocked & Excluded Dataset Audit (Gated by Human Ethics & DUA)

### 3.1 MIMIC-IV Clinical Database (`MIMIC_IV_CLINICAL`)
- **Repository:** PhysioNet / Beth Israel Deaconess Medical Center.
- **License Type:** **PhysioNet Credentialed Data Use Agreement (v1.5.0)**.
- **Mandatory Credentialing Conditions:**
  1. Completion of CITI program course *"Data or Specimens Only Research"*.
  2. Submission of professional reference and formal identity verification.
  3. Digital signature on strict DUA prohibiting data re-distribution, re-identification, and unapproved secondary project use.
- **Agent Policy Compliance:** Under the MIND-DM Engineering Constitution, the AI agent **cannot and will not** fabricate a CITI certificate or sign a DUA.
- **Current Legal Status:** **BLOCKED-HUMAN** (Pending human researcher credential verification).

### 3.2 DiaTrend Continuous Telemetry (`DIATREND`)
- **Repository:** PhysioNet.
- **License Type:** PhysioNet Restricted Access DUA.
- **Mandatory Credentialing Conditions:** Requires PhysioNet credentialed access and DUA execution.
- **Current Legal Status:** **BLOCKED-HUMAN** (Pending human researcher credential verification).

### 3.3 SIDIAP Longitudinal Primary Care (`SIDIAP`)
- **Repository:** Institut d’Investigació en Atenció Primària Jordi Gol (IDIAPJGol), Barcelona, Spain.
- **Legal Impediments:** Requires formal protocol submission to the CEIC Ethical Committee, European institutional sponsorship, and cross-border transfer agreements under EU GDPR Chapter V.
- **Current Legal Status:** **EXCLUDED** (Prohibitive 9-month administrative lead time; incompatible with early MVP timelines).

### 3.4 DIAMOND RCT Cohort (`DIAMOND_RCT`)
- **Repository:** Vivli Center for Global Clinical Research Data.
- **Legal Impediments:** Requires Vivli Independent Review Panel (IRP) approval and signed Data Use Agreement with study sponsor.
- **Current Legal Status:** **EXCLUDED** (Restricted trial data governance).

---

## 4. Legal Compliance Matrix Summary

| Dataset ID | License / Agreement | Commercial Allowed? | Research Allowed? | Credential Required? | Ingestion Status |
|:---|:---|:---:|:---:|:---:|:---:|
| **`SHANGHAI_T2DM`** | CC BY 4.0 | Yes | Yes | No | **CLEARED (FROZEN)** |
| **`SHANGHAI_T1DM`** | CC BY 4.0 | Yes | Yes | No | **CLEARED (FROZEN)** |
| **`UCI_130_HOSPITALS`**| CC BY 4.0 | Yes | Yes | No | **CLEARED (FROZEN)** |
| **`SYNTH_INDIA_T2D`** | Internal / Apache 2.0 | Yes | Yes | No | **CLEARED (FROZEN)** |
| **`HUPA_UCM`** | CC BY 4.0 | Yes | Yes | No | **CLEARED (APPROVED)** |
| **`MIMIC_IV_CLINICAL`** | PhysioNet DUA | Conditional | Yes | **YES (CITI)** | **BLOCKED-HUMAN** |
| **`DIATREND`** | PhysioNet DUA | Conditional | Yes | **YES (CITI)** | **BLOCKED-HUMAN** |
| **`SIDIAP`** | CEIC / GDPR | No | Conditional | **YES (CEIC)** | **EXCLUDED** |
| **`DIAMOND_RCT`** | Vivli DUA | No | Conditional | **YES (IRP)** | **EXCLUDED** |
