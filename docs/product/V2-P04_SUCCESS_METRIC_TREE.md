# MIND-DM — Success Metric Tree & KPI Dashboard

**Document Identifier:** `V2-P04-METR-01`  
**Purpose:** Quantitative measurement framework aligning product development, clinical validation, system reliability, and commercial sustainability.

---

## 1. Metric Hierarchy Overview

```
                                  [ NORTH STAR METRIC ]
               Weekly Active Clinician Longitudinal Consultations (WACLC)
                                            │
        ┌───────────────────────────────────┼──────────────────────────────────┐
        ▼                                   ▼                                  ▼
[ Clinical Efficiency ]            [ Data & Safety Integrity ]         [ Commercial Viability ]
- Pre-consult review time          - Provenance completeness (100%)    - 30-day clinic retention
- Timeline usage % of visits       - 0 unit mismatch errors            - Net promoter score (NPS)
- Cognitive burden rating          - Conformal coverage (≥90%)         - LTV / CAC ratio (>3x)
```

---

## 2. Detailed Metric Specifications & Target Thresholds

### 2.1 The North Star Metric
- **Metric:** **Weekly Active Clinician Longitudinal Consultations (WACLC)**
- **Definition:** The number of unique patient consultations per week where a licensed clinician opens and interacts with the MIND-DM longitudinal timeline for $\ge 15$ seconds.
- **Why It Matters:** Reflects real clinical utility and habit formation. If doctors find value, they open the timeline for every follow-up patient; if it is friction-laden, WACLC drops to zero.
- **MVP Pilot Target:** $\ge 120$ consultations per active clinic per week.

---

### 2.2 Tier 1: Clinical Workflow & Efficiency Metrics

| Metric ID | Metric Name | Definition & Measurement Method | Baseline (Without MIND-DM) | MVP Target (With MIND-DM) |
|:---|:---|:---|:---:|:---:|
| **MET-CLIN-01** | **Pre-Consultation Review Time** | Time spent by physician synthesizing historical records prior to diagnosis. Measured via time-motion video audit. | 3.5 – 5.0 minutes | **$<60$ seconds** (-75% reduction) |
| **MET-CLIN-02** | **Timeline Visit Penetration** | Percentage of total outpatient follow-up encounters utilizing the MIND-DM timeline. | 0% | **$\ge 80\%$** of eligible visits |
| **MET-CLIN-03** | **Medication Brand Disambiguation Time** | Time required to verify active generic molecules from patient verbal report or brand packaging. | 2.0 – 3.0 minutes | **$<30$ seconds** |
| **MET-CLIN-04** | **Clinician Usability Score (SUS)** | Standard System Usability Scale (10 questions, 0–100 score) evaluated post-pilot. | N/A | **$\ge 80$ (Grade A)** |

---

### 2.3 Tier 2: Data Platform & Clinical Safety Metrics

| Metric ID | Metric Name | Definition & Measurement Method | Threshold Criterion (Failure if...) |
|:---|:---|:---|:---:|
| **MET-SAFE-01** | **Provenance Link Completeness** | Percentage of timeline data points linking to verified source records. | Must be **100.0%** (Zero un-sourced data points). |
| **MET-SAFE-02** | **Range & Unit Gating Accuracy** | Percentage of out-of-bound or corrupted units quarantined prior to chart insertion. | Must be **100.0%** (Zero un-harmonized mmol/L leaks). |
| **MET-SAFE-03** | **Batch Rollback Idempotency** | Successful atomic reversal of corrupted batch imports with zero orphaned records. | **100%** transaction success across all rollback tests. |
| **MET-SAFE-04** | **Tenant Isolation Integrity** | Number of cross-tenant data leaks observed in automated penetration tests. | **0 leaks** allowed (Zero tolerance). |

---

### 2.4 Tier 3: Algorithmic Calibration Metrics (Shadow-Mode & Research)

| Metric ID | Metric Name | Definition & Measurement Method | Minimum Acceptance Target |
|:---|:---|:---|:---:|
| **MET-ALGO-01** | **Marginal Conformal Coverage** | Empirical coverage of 90% conformal prediction intervals on holdout test cohorts. | **$89.0\% \le \text{Coverage} \le 92.0\%$** |
| **MET-ALGO-02** | **Expected Calibration Error (ECE)** | Difference between predicted probabilities and observed empirical event frequencies. | **$\text{ECE} \le 0.05$** across all risk deciles |
| **MET-ALGO-03** | **Discriminative Power (AUPRC)** | Area Under Precision-Recall Curve for 90-day glycemic deterioration. | **$\ge 0.15$ delta** over uncalibrated majority baseline |
| **MET-ALGO-04** | **Alert Density Threshold** | Number of clinical alerts generated per 20 outpatient consultations. | **$\le 1.0$ alert** per 20 patient visits |

---

### 2.5 Tier 4: Engineering & Reliability Metrics

| Metric ID | Metric Name | Definition & Measurement Method | Target SLA |
|:---|:---|:---|:---:|
| **MET-ENG-01** | **Timeline Initial Render Latency** | Time to interactive render on standard 4G mobile broadband (client-side trace). | **$<2.0$ seconds** |
| **MET-ENG-02** | **API Response Time ($p95$)** | 95th percentile latency of `/api/v1/patients/{id}/timeline` endpoint under load. | **$<250$ milliseconds** |
| **MET-ENG-03** | **Automated Test Coverage** | Line and branch coverage of core data engineering and business logic packages. | **$\ge 85\%$** automated test coverage |
| **MET-ENG-04** | **System Availability** | Core API availability excluding scheduled maintenance. | **$\ge 99.9\%$** uptime |
