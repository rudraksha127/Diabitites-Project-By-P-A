# MIND-DM: Unresolved Data Access Blockers & Capability Audit (Prompt 08)

**Document ID:** `MIND-DM-DOC-P08-008`  
**Stage:** Prompt 08 of 54 — Cohort Selection, Dataset Prioritization & Experimental Freeze  
**Subject:** Formal Ledger of Unresolved Regulatory, Licensing, and Clinical Capability Blockers  
**Date:** 2026-11-03  
**Status:** APPROVED / FROZEN  
**Traceability:** Implements findings from [P04_ACCESS_FEASIBILITY.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P04_ACCESS_FEASIBILITY.md) and [P05_ACCESS_BLOCKERS_REPORT.md](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/docs/datasets/P05_ACCESS_BLOCKERS_REPORT.md).

---

## 1. Executive Summary & Purpose

A cornerstone of the **GRAVITAS Invariants** and rigorous scientific methodology is the truthful reporting of scientific limitations:
$$\mathbf{Report\ truth\ over\ intent;\ mark\ uncertain\ or\ unverifiable\ claims\ explicitly.}$$

While MIND-DM possesses complete, high-quality empirical data to execute fast-scale CGM forecasting (Track A) and acute inpatient hospital readmission modeling (Track B), several long-term research ambitions outlined in initial concept proposals cannot be executed using the currently acquired data.

This document formally records:
1. Blocked candidate datasets and their specific administrative/legal obstacles.
2. Blocked clinical prediction tasks and their underlying data limitations.
3. The mitigation roadmap for future project extensions.

---

## 2. Blocked Candidate Dataset Ledger

| Candidate Dataset | Host / Platform | Research Track | Primary Regulatory / Access Blocker | Unblocking Requirement | Impact on Core MIND-DM Programme |
|---|---|---|---|---|---|
| **`DIATREND`** | PhysioNet | Track A (CGM) | Credentialed Data Use Agreement (DUA) required. Restricts automated download. | Completion of CITI Human Subjects Training, institutional affiliation, and manual PhysioNet approval. | **LOW**: Shanghai cohorts provide 127,982 complete CGM readings; HUPA-UCM provides independent external validation. |
| **`MIMIC_IV`** | PhysioNet | Track B (T2D) | Credentialed DUA, human subjects certification, and faculty sponsorship required. | Institutional credentialing and PhysioNet research proposal sign-off. | **LOW**: UCI 130 provides 101,766 multi-center acute inpatient admissions. |
| **`SIDIAP`** | IDIAP Jordi Gol (Catalonia, Spain)| Track B (T2D) | Restricted European primary care registry. Governed by GDPR Article 9. | Formal clinical protocol submission, CEIC ethical review board approval in Barcelona, and data extraction contract. | **HIGH FOR CHRONIC TASKS**: Blocks outpatient multi-year microvascular complication incidence modeling. |
| **`DIAMOND`** | Vivli Global Data Sharing | Track B (T2D) | Clinical trial repository; requires formal Statistical Analysis Plan (SAP) review. | Independent Review Panel (IRP) protocol approval and institutional data governance signature. | **MODERATE**: Blocks randomized trial comparison between CGM and SMBG. |

---

## 3. Blocked Clinical Research Objectives

The table below delineates the clinical objectives originally hypothesized in P01 that are **formally BLOCKED** due to data availability constraints:

| Research Objective | Hypothesized Scope | Empirical Reality in Acquired Datasets | Resolution / Mitigation |
|---|---|---|---|
| **Outpatient HbA1c Deterioration** | Predicting long-term gradual rise in HbA1c over 1–5 years in ambulatory care. | UCI 130 is an **inpatient hospitalization database**. HbA1c was measured during only 16.72% of acute admissions; zero outpatient follow-up lab dates exist. | **BLOCKED**. Focus Track B strictly on acute 30-day readmission and inpatient medication titration dynamics. |
| **Diabetic Retinopathy Incidence** | Predicting 5-year progression from non-proliferative to proliferative retinopathy. | No fundus imaging or longitudinal ophthalmology exam records exist in acquired cohorts. ICD-9 codes only capture existing baseline diagnosis. | **BLOCKED**. Defer to future imaging/EHR registry extensions (e.g. EyePACS or SIDIAP). |
| **Diabetic Nephropathy / ESRD** | Modeling trajectory of estimated glomerular filtration rate (eGFR) and microalbuminuria. | Inpatient encounters capture acute serum creatinine, which reflects acute kidney injury (AKI) rather than chronic outpatient CKD progression. | **BLOCKED**. Defer to future outpatient nephrology registries. |
| **Major Adverse Cardiovascular Events (MACE)** | 10-year risk of myocardial infarction, stroke, or cardiovascular death. | Survival time-to-event tracking beyond 30 days post-discharge is unavailable in UCI 130. Cause of post-discharge mortality is unrecorded. | **BLOCKED**. Defer to specialized cardiovascular registries. |
| **Outpatient Refill Adherence** | Modeling patient compliance from pharmacy prescription refills (PDC / MPR). | UCI 130 records **inpatient physician orders** during hospitalization, not outpatient pharmacy claims, fill dates, or pill counts. | **BLOCKED**. Reframe medication features as **inpatient regimen titration dynamics** (`change == 'Ch'`). |

---

## 4. Viability of the Core MIND-DM Programme

The existence of blocked long-term objectives **does not impede the scientific validity or completion of the core MIND-DM programme**:

```
MIND-DM CORE FEASIBILITY ENGINE:
┌────────────────────────────────────────────────────────────────────────┐
│ TRACK A: CGM TIME-SERIES INTELLIGENCE (FULLY FEASIBLE & FROZEN)        │
│ ✔ Short-term glucose trajectory forecasting (15, 30, 45, 60 min)       │
│ ✔ Acute hypoglycemia (<70) and severe hypoglycemia (<54) alerts        │
│ ✔ Acute postprandial hyperglycemia (>180, >250) alerts                  │
│ ✔ Missingness and sensor noise robustness simulations                   │
│ ✔ Out-of-distribution external validation via HUPA-UCM                  │
├────────────────────────────────────────────────────────────────────────┤
│ TRACK B: INPATIENT DIABETES INTELLIGENCE (FULLY FEASIBLE & FROZEN)     │
│ ✔ Acute 30-day all-cause hospital readmission prediction (N=101,766)   │
│ ✔ Inpatient antidiabetic medication titration dynamics (23 agents)     │
│ ✔ Glycemic severity triage and laboratory test ordering dynamics       │
│ ✔ Hospital length of stay risk stratification                         │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Summary & Actionable Directives for Prompt 09+

1. **Explicit Negative Scoping**: All future prompts and publications will explicitly define MIND-DM's Track B as an **inpatient acute risk and readmission system**, avoiding inaccurate claims of outpatient chronic disease management.
2. **Protocol Integrity**: No model will attempt to predict unmeasured outpatient endpoints using surrogate variables from inpatient data.
3. **Future Extension Readiness**: If institutional DUA access for PhysioNet (`MIMIC_IV`, `DIAMOND`) or CEIC access for `SIDIAP` is secured in subsequent development cycles, a new dataset freeze version (`v2.0.0`) will be created via standard architectural decision records.
