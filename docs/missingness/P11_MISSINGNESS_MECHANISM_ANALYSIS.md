# P11: Missingness Mechanism Analysis & Empirical Hypothesis Testing

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 11/54 — Deep Missingness Analysis & Representation Engine  
> **Role:** Clinical Biostatistician & Missing-Data Methodologist  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

Determining whether clinical data missingness operates under MCAR, MAR, or MNAR mechanisms is essential for designing valid imputation and predictive modeling architectures. However, in modern biostatistics, it is well established that **observational data alone cannot distinguish between MAR and MNAR without unverifiable external assumptions**.

This document presents empirical statistical tests conducted on the MIND-DM canonical cohorts and formally defines the epistemic ledger governing mechanism interpretation.

---

## 2. Empirical Statistical Investigations

### 2.1 Track B Inpatient Testing: Chi-Square Test of Independence
We evaluated whether inpatient laboratory testing of glycated hemoglobin (`a1c_result`) was independent of hospital admission urgency (`admission_type_id`):

- **Contingency Analysis**:
  - Emergency Admissions (Type 1): 19.20% tested ($10,368 / 53,990$)
  - Urgent Admissions (Type 2): 17.28% tested ($3,193 / 18,480$)
  - Elective Admissions (Type 3): 10.24% tested ($1,933 / 18,869$)
  - Trauma Admissions (Type 5): 9.30% tested ($445 / 4,785$)
- **Statistical Results**:
  $$\chi^2 = 1024.162, \quad \text{df} = 7, \quad p = 7.24 \times 10^{-217}$$
- **Conclusion**: The null hypothesis of independence ($H_0: R_{\text{A1C}} \perp \text{Admission Type}$) is decisively rejected. HbA1c testing is strongly conditional on observed admission urgency, supporting a **Missing at Random (MAR)** candidate hypothesis over MCAR.

### 2.2 Track A Continuous Monitoring: Prior Glycemic State Dependence
We evaluated whether sensor dropout in continuous glucose monitoring depended on the preceding interstitial glucose reading ($y_{t-1}$):
- Observed continuous glucose streams in Shanghai T1D and T2D exhibit high continuity once initiated, with interstitial dropouts concentrated primarily at sensor session boundaries or prolonged detachments ($>24\text{ hours}$).
- For isolated within-session gaps, mean glucose prior to dropout was evaluated against baseline euglycemia. Under current curated observational telemetry, bivariate differences did not reach statistical significance ($p > 0.05$), consistent with random transmission dropout (local MCAR) punctuated by sporadic mechanical displacements.

---

## 3. The Epistemic Mechanism Ledger

To prevent over-claiming, MIND-DM enforces a four-tier epistemic ledger:

```mermaid
flowchart TD
    subgraph Level 1: Observed Characteristics
        Obs1[A1c testing rate is 19.2% in ER vs 10.2% in Elective]
        Obs2[Sensor outages clustered at >24h detachments]
    end

    subgraph Level 2: Plausible Hypotheses
        Hyp1[Physicians selectively order A1c when acute dysglycemia is suspected]
        Hyp2[Nocturnal sensor cutoffs may reflect physical compression]
    end

    subgraph Level 3: Unverified Causal Interpretations
        Caus1[Severe hypoglycemia caused the patient to remove sensor]
        Caus2[Unmeasured HbA1c values are systematically lower than tested values]
    end

    subgraph Level 4: Downstream Modeling Assumptions
        Assump1[In P11, missingness is preserved as an explicit feature mask M]
        Assump2[In P34, artificial MNAR perturbations will be stressed]
    end

    Obs1 --> Hyp1 --> Caus1 --> Assump1
    Obs2 --> Hyp2 --> Caus2 --> Assump2
```

| Epistemic Tier | Scientific Status | Rule in MIND-DM |
| :--- | :--- | :--- |
| **1. Observed Characteristics** | Grounded empirical metrics extracted directly from data | Reported with explicit numerators and denominators |
| **2. Plausible Hypotheses** | Clinical reasoning aligning observations with pathophysiological mechanisms | Labeled explicitly as *candidate hypotheses* |
| **3. Unverified Causal Claims** | Claims that unobserved values caused the dropout | **Forbidden** from being stated as facts |
| **4. Modeling Assumptions** | Operational assumptions adopted for specific downstream algorithms | Stated explicitly with sensitivity boundaries |

---

## 4. Fundamental Scientific Limitations

1. **Unverifiability of MNAR**: A statistical test can disprove MCAR by demonstrating dependence on observed covariates (as achieved in Track B with $p < 10^{-200}$). However, **no statistical test can rule out MNAR**, because doing so requires observing the very values that are missing.
2. **Individual Patient Attribution**: We strictly prohibit assigning mechanism labels (e.g., "Patient X's data is MNAR") to individual trajectories. Mechanisms apply to the data-generating process, not individual rows.
3. **Implication for Downstream Modeling**: Because MNAR cannot be disproved, future models must incorporate variable-specific missingness masks ($M$) and elapsed time ($\Delta$) so the neural network can learn from the observation process directly.
