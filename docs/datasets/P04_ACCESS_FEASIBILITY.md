# MIND-DM: Dataset Access Feasibility & Acquisition Pathways
## Document ID: `P04_ACCESS_FEASIBILITY.md`
**Project:** MIND-DM (Medication-Aware Longitudinal Diabetes Management and Risk Intelligence System)  
**Programme Stage:** Prompt 04 of 54 — Dataset Discovery, Deep Research & Verification  
**Document Version:** 1.0.0  
**Status:** Approved Dataset Audit & Evidence Registry  
**Audit Timestamp:** November 2026 (Local: 2026-11-03)  
**Foundation References:** [P01_DATASET_STRATEGY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/research/P01_DATASET_STRATEGY.md) | [P02_SECURITY_PRIVACY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/architecture/P02_SECURITY_PRIVACY.md) | [P04_LICENSE_AND_ACCESS_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_LICENSE_AND_ACCESS_AUDIT.md)  
**Companion Documents:** [P04_DATASET_MASTER_REGISTRY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_MASTER_REGISTRY.md) | [P04_DATASET_LITERATURE_MATRIX.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_LITERATURE_MATRIX.md) | [P04_VARIABLE_AVAILABILITY_MATRIX.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_VARIABLE_AVAILABILITY_MATRIX.md) | [P04_DATASET_COMPATIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_COMPATIBILITY.md) | [P04_OVERLAP_AND_LEAKAGE_AUDIT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_OVERLAP_AND_LEAKAGE_AUDIT.md) | [P04_DATASET_SELECTION_DECISION.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_DATASET_SELECTION_DECISION.md)

---

## 1. Access Feasibility Overview

To ensure that development progresses without regulatory violations, data piracy, or unexpected access delays, this audit evaluates the practical feasibility of acquiring each candidate dataset:

```
+----------------------------------------------------------------------------------------------------+
|                                    FEASIBILITY TIER BREAKDOWN                                      |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|  1. IMMEDIATE EXECUTION (ZERO ACCESS BARRIER):                                                     |
|     * ShanghaiT1DM, ShanghaiT2DM, HUPA-UCM, UCI 130-US Hospitals                                   |
|     * Status: Direct HTTP / Figshare / Mendeley download; CC BY 4.0; 100% immediate feasibility.   |
|                                                                                                    |
|  2. CREDENTIALED RESEARCH ACCESS (1 TO 3 DAYS TURNAROUND):                                         |
|     * DiaTrend, MIMIC-IV (PhysioNet)                                                               |
|     * Status: Requires PhysioNet registration, CITI "Data or Specimens" training certificate,      |
|       and signed DUA. Feasible for certified researchers; blocked for uncredentialed environments.|
|                                                                                                    |
|  3. HIGH-STAKES INSTITUTIONAL ACCESS (WEEKS TO MONTHS TURNAROUND):                                 |
|     * DIAMOND (Vivli DUA), SIDIAP (IDIAP Jordi Gol Ethics Protocol)                                |
|     * Status: Requires formal IRB approval, institutional PI affiliation, and committee review.   |
|       Feasibility for immediate Prompt 05 execution: UNFEASIBLE WITHOUT PRIOR APPROVAL.            |
|                                                                                                    |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. Step-by-Step Acquisition Pathways

### Pathway 1: Tier A Open Public Sources (Immediate for Prompt 05)
- **ShanghaiT1DM & ShanghaiT2DM:**
  1. Access official Figshare repositories: `10.6084/m9.figshare.22091498` and `10.6084/m9.figshare.22091522`.
  2. Download raw archives directly into `data/external/shanghai/` via automated checksum scripts.
  3. Validate file hashes against [`data/manifests/shanghai_manifest.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/data/manifests).
- **HUPA-UCM:**
  1. Access Mendeley Data accession `10.17632/m6y2j9b92m.1`.
  2. Download synchronized FreeStyle Libre 2 and Fitbit Ionic archives into `data/external/hupa_ucm/`.
- **UCI 130-US Hospitals:**
  1. Access UCI ML Repository accession `296`.
  2. Download `dataset_diabetes.zip` directly into `data/external/uci_diabetes/`.

### Pathway 2: Tier C PhysioNet Credentialed Sources (DiaTrend & MIMIC-IV)
1. Complete CITI program course: *"Data or Specimens Only Research"* under institutional affiliation.
2. Submit CITI certificate of completion to PhysioNet profile.
3. Digitally sign the PhysioNet Data Use Agreement (DUA), agreeing never to attempt patient re-identification and never to share raw credentials or data with third parties.
4. Download via PhysioNet authenticated CLI (`wget --user <user> --ask-password https://physionet.org/...`).

### Pathway 3: Tier D Institutional Registries (SIDIAP & DIAMOND)
- **SIDIAP:** Requires protocol submission to IDIAP Jordi Gol Scientific Committee. If institutional approval is not currently held, MIND-DM utilizes **Common Data Model (OMOP CDM) synthetic schemas** to build feature pipelines, ensuring zero delay in architectural readiness while awaiting formal data access.
- **DIAMOND:** Requires formal scientific analysis plan submission via Vivli.org for Helmsley/JDRF committee review.

---

## 3. Strict Compliance Warning

> [!CAUTION]
> **Prohibition of Access Bypass:**  
> The research team will **never** attempt to scrape, pirate, or bypass authentication for credentialed or institutional medical data. Research validity and patient privacy strictly supersede development speed.
