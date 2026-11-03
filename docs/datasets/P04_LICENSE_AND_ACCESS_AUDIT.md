# MIND-DM: Dataset Licensing, Governance & Access Audit
## Document ID: `P04_LICENSE_AND_ACCESS_AUDIT.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 04 of 54 — Dataset Discovery, Deep Research & Verification  
**Document Version:** 1.0.0  
**Status:** Approved Dataset Audit & Evidence Registry  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P01_DATASET_STRATEGY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DATASET_STRATEGY.md) | [P02_SECURITY_PRIVACY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md) | [P04_DATASET_MASTER_REGISTRY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_MASTER_REGISTRY.md)  
**Companion Documents:** [P04_DATASET_LITERATURE_MATRIX.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_LITERATURE_MATRIX.md) | [P04_VARIABLE_AVAILABILITY_MATRIX.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_VARIABLE_AVAILABILITY_MATRIX.md) | [P04_DATASET_COMPATIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_COMPATIBILITY.md) | [P04_OVERLAP_AND_LEAKAGE_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_OVERLAP_AND_LEAKAGE_AUDIT.md) | [P04_ACCESS_FEASIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_ACCESS_FEASIBILITY.md) | [P04_DATASET_SELECTION_DECISION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_SELECTION_DECISION.md)

---

## 1. Governance & Licensing Framework

In healthcare and biomedical machine learning, research integrity dictates that data access rights and human subjects protections are formally audited prior to acquisition. The fact that a research paper is published Open Access does **not** imply that patient-level physiological files are public domain or unencumbered.

```
+----------------------------------------------------------------------------------------------------+
|                                    ACCESS TIER CLASSIFICATION                                      |
+----------------------------------------------------------------------------------------------------+
|  TIER A: Open Public Access (Direct download; CC BY 4.0 / Public Domain)                          |
|  TIER B: Public with License Restrictions (Open repository with specific attribution/terms)        |
|  TIER C: Credentialed Research Access (Requires ethics training, CITI completion, signed DUA)      |
|  TIER D: Authorized Institutional Access (Requires IRB protocol approval, formal committee review)|
|  TIER E: Unconfirmed Access (Proprietary, withdrawn, or active litigation/embargo)               |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. Comprehensive Dataset Governance Matrix

The following table documents verified legal and procedural access parameters for all candidate data sources:

| Dataset | Access Tier | License Name | Commercial Use? | Attribution Required? | Redistribution Permitted? | Ethics Approval / IRB | Credentialing Required? | Application / Access Procedure |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **ShanghaiT1DM** | **TIER A** | CC BY 4.0 | Yes | Yes (Cite Wang 2023) | Yes (With attribution) | Ethics Committee of SJTU Sixth Hospital | No | Direct HTTP download from Figshare. |
| **ShanghaiT2DM** | **TIER A** | CC BY 4.0 | Yes | Yes (Cite Wang 2023) | Yes (With attribution) | Ethics Committee of SJTU Sixth Hospital | No | Direct HTTP download from Figshare. |
| **HUPA-UCM** | **TIER A** | CC BY 4.0 | Yes | Yes (Cite Cano 2023) | Yes (With attribution) | CEIm Hospital Universitario Príncipe de Asturias | No | Direct HTTP download from Mendeley Data. |
| **UCI 130-US Hospitals**| **TIER A** | CC BY 4.0 | Yes | Yes (Cite Strack 2014) | Yes (With attribution) | VCU IRB (Exempt de-identified) | No | Direct ZIP download from UCI Repository. |
| **Glucose-ML Framework**| **TIER B** | Mixed / MIT Code | Mixed | Yes (Cite arXiv:2507) | Variable by constituent | Institutional IRB per constituent | Variable | GitHub clone + individual constituent scripts. |
| **DiaTrend** | **TIER C** | PhysioNet Credentialed | No (Research Only) | Yes (Cite Bent 2023) | **NO (Redistribution Prohibited)** | Stanford IRB & Imperial College REC | **YES (CITI Training)** | Register PhysioNet account; complete CITI; sign DUA. |
| **MIMIC-IV (v2.2)** | **TIER C** | PhysioNet Credentialed | No (Research Only) | Yes (Cite Johnson 2023)| **NO (Redistribution Prohibited)** | Beth Israel Deaconess & MIT IRB | **YES (CITI Training)** | Complete "Data or Specimens Only" CITI; submit DUA. |
| **DIAMOND Trial** | **TIER D** | Vivli Controlled DUA | No (Specific Study) | Yes (Cite Beck 2017) | **NO (Redistribution Prohibited)** | Jaeb Center IRB & Multi-Center IRBs | **YES (Formal SAP)** | Submit proposal & SAP on Vivli.org; panel review. |
| **SIDIAP** | **TIER D** | IDIAP Jordi Gol Contract | No (Approved Project) | Yes (Cite Bolíbar 2012) | **NO (Redistribution Prohibited)** | CEIm IDIAP Jordi Gol (Barcelona) | **YES (Institutional PI)** | Submit scientific protocol to SIDIAP Scientific Committee. |

---

## 3. Strict Compliance Directives for MIND-DM

1. **Immediate Execution Scope (Tier A Only):** For Prompt 05 and initial baseline development, the repository will ingest exclusively Tier A and verified Tier B datasets (ShanghaiT1DM, ShanghaiT2DM, HUPA-UCM, UCI 130-US Hospitals) that require zero external credentials or individual credentialing wait-times.
2. **Credentialed Pipeline Isolation (Tier C):** Tier C datasets (DiaTrend, MIMIC-IV) are permitted for pipeline benchmarking only after the executing researcher provides verified PhysioNet credentialing evidence.
3. **Institutional Gating (Tier D):** High-stakes longitudinal primary care data (SIDIAP, DIAMOND) will remain in simulated/schema-mapped state until formal institutional protocol sign-offs are granted.
4. **Redistribution Prohibition:** Under no circumstances will raw files from DiaTrend, MIMIC-IV, DIAMOND, or SIDIAP be committed, mirrored, or redistributed via public repositories.
