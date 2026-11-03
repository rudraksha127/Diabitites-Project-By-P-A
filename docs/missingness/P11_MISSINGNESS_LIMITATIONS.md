# P11: Methodological Limitations, Epidemiological Biases & Epistemic Boundaries

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 11/54 — Deep Missingness Analysis & Representation Engine  
> **Role:** Research Methodologist & Clinical Epidemiologist  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

Transparent acknowledgment of methodological limitations and observational biases is a cornerstone of scientific rigor. In clinical machine learning, over-confidence regarding missing-data mechanisms leads to brittle models that fail when deployed in different hospital settings or patient populations.

This document systematically catalogues the known limitations, biases, and epistemic boundaries governing the MIND-DM missingness representation engine.

---

## 2. Theoretical & Methodological Limitations

```mermaid
flowchart TD
    Limitation[Epistemic Limitations in Missingness Analysis]
    
    Limitation --> L1["1. Unverifiability of MNAR from Observed Data Alone"]
    Limitation --> L2["2. Confounding by Indication in Inpatient Lab Testing"]
    Limitation --> L3["3. Nocturnal Hypoglycemia vs Sensor Disconnection Ambiguity"]
    Limitation --> L4["4. Billing Code Omission vs True Comorbidity Absence"]
    Limitation --> L5["5. Lack of Ambulatory Context Between Hospital Visits"]
```

### 2.1 The Fundamental Identification Problem (Rubin's Dilemma)
- Observational tests (such as our $\chi^2$ and logistic regressions) can readily reject MCAR by identifying associations between missingness and observed variables.
- However, **no mathematical test can distinguish between MAR and MNAR** without collecting ground truth on the missing points. If unmeasured glucose levels differ systematically from measured ones even after conditioning on all available covariates, the process is MNAR.
- **Action in MIND-DM**: We reject claims of definitive MAR/MNAR proof and treat mechanism classifications strictly as testable working hypotheses.

### 2.2 Confounding by Indication in EHR Data
- In Track B, HbA1c is unmeasured in 83.28% of encounters. Clinicians order HbA1c when:
  1. A patient with known diabetes has not had outpatient testing within 90 days.
  2. Severe glycemic dysregulation (e.g. blood glucose $>300\text{ mg/dL}$) is observed on acute admission.
- Consequently, patients with documented HbA1c results are selected for clinical instability. Evaluating predictive models on the tested sub-cohort alone introduces severe selection bias.

### 2.3 Nocturnal Hypoglycemia vs Mechanical Dropout Ambiguity
- When a CGM sensor terminates transmission at 03:00 AM, two mutually plausible explanations exist:
  - *Hypothesis A (Benign Mechanical)*: The adhesive tape peeled or the transmitter battery suffered transient voltage drop.
  - *Hypothesis B (Pathophysiological MNAR)*: The patient experienced profound neuroglycopenia, rolled onto their arm causing pressure-induced sensor attenuation (PISA), or stripped the sensor off during nocturnal confusion.
- Without concurrent polysomnography, these two states cannot be disentangled.

---

## 3. Data Source & Operational Limitations

### 3.1 Legacy Administrative Coding (UCI 130)
- Encounters in UCI 130 span 1999–2008 and rely on ICD-9-CM discharge diagnostic codes.
- Up to three secondary diagnoses are captured per encounter. Mild, asymptomatic conditions (e.g. diet-controlled dyslipidemia) are frequently omitted from secondary fields.
- Demographic fields (e.g. `weight` missing in 96.86% of encounters) reflect billing extract constraints rather than clinical scale failures.

### 3.2 Ambulatory Inter-Visit Gaps (Shanghai T1D)
- Multi-day intervals between spreadsheet recordings reflect clinic visit separations.
- The system does not capture continuous home therapy between these structured clinical sessions.

---

## 4. Boundaries of the Prompt 11 Engine

1. **Non-Imputation Boundary**: In accordance with Section 16 instructions, Prompt 11 does not impute missing values. Models requiring complete, dense matrices without NaNs cannot be trained until formal imputation experiments are conducted in subsequent stages.
2. **Robustness Benchmarking Postponement**: Artificially injected missingness stress tests (simulating MCAR, MAR, and MNAR dropouts) are strictly reserved for the approved robustness benchmarking phase at **Prompt 34**.
