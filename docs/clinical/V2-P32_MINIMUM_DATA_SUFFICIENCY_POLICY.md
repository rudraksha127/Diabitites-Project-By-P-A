# MIND-DM Clinical Policy: Minimum Data Sufficiency, Temporal Freshness & Algorithmic Abstention (V2-P32)

**Document ID:** `POL-CLIN-002`  
**Version:** 1.0 (Frozen Clinical Policy)  
**Effective Date:** November 2026  
**Target Audience:** Treating Physicians (RMPs), Diabetes Educators, Care Coordinators, Medical Directors  
**Cross-References:** `PRD-REQ-002`, `INV-04`, `BR-CDS-002`, `BR-CDS-003`, `ADR-016`, `V2-P32_UNCERTAINTY_AND_ABSTENTION_REPORT.md`  
**Regulatory Notice:** Non-Device Clinical Decision Support (CDS) under US FDA 520(o) and CDSCO Medical Device Rules 2017 (`is_diagnostic: false`).  

---

## 1. Clinical Context and Problem Statement

A paramount hazard in clinical machine learning is **false precision**—generating numerical risk probabilities and alerts when patient data is sparse, temporally stale, or outside biologically plausible boundaries. 

In Indian outpatient diabetes clinics:
1. **The Single-Visit Trap:** Patients frequently seek second opinions with an isolated laboratory slip. Computing longitudinal deterioration risk from a single encounter snapshot introduces severe confounding and extrapolation error.
2. **The Stale Record Fallacy:** A patient returning after an 18-month lapse may have experienced unrecorded medication changes, acute illnesses, or lifestyle shifts. Generating a "current" risk assessment based on 2-year-old labs misleads the physician.
3. **Extreme Laboratory Outliers:** Uncalibrated lab equipment, specimen hemolysis, or severe comorbidities can yield extreme laboratory values (e.g., HbA1c $19.5\%$ or fasting glucose $> 500\text{ mg/dL}$) that lie far outside trained model distributions.

Under the MIND-DM Master Blueprint (`V2-P32`), the system enforces strict algorithmic abstention and qualified reporting to guarantee that physicians are never presented with ungrounded, spurious predictions.

---

## 2. Inviolable Acceptance Gate

> **Acceptance Gate (`INV-04`):**  
> *"No false precision; system suppresses/qualifies output when evidence is insufficient or stale."*

When evidence fails minimum sufficiency or freshness gates, MIND-DM **ABSTAINS** from calculating prospective deterioration probabilities. The system suppresses decision support cards, renders neutral longitudinal trajectory canvases, and explicitly informs the treating physician why prediction is deferred.

---

## 3. Minimum Longitudinal Data Sufficiency Criteria (`BR-CDS-003`)

A patient trajectory must satisfy four mandatory criteria before algorithmic risk evaluation is permitted:

| Criterion ID | Clinical Rule Parameter | Threshold Value | Rationale | Rejection Status |
|:---|:---|:---:|:---|:---|
| **CRIT-SUFF-01** | **Minimum Distinct Encounters** | $\ge 2$ visits | Longitudinal slope and clinical drift cannot be computed from a single encounter. | `ABSTAINED_SPARSE_DATA` |
| **CRIT-SUFF-02** | **Maximum Observation Recency** | $\le 540\text{ days}$ (18 months) | Records older than 18 months fail temporal freshness standards and represent obsolete physiology. | `ABSTAINED_STALE_DATA` |
| **CRIT-SUFF-03** | **Minimum History Span** | $\ge 60\text{ days}$ | Encounters separated by $< 60$ days reflect acute re-tests rather than chronic longitudinal trends. | `ABSTAINED_INSUFFICIENT_SPAN` |
| **CRIT-SUFF-04** | **Baseline Critical Lab** | Baseline HbA1c Present | HbA1c is the statutory cornerstone of outpatient glycemic monitoring. | `ABSTAINED_MISSING_CRITICAL_LABS` |

---

## 4. Conformal Epistemic Uncertainty & Qualified Warning States

When data is sufficient, the system evaluates prediction certainty using **Split Conformal Classification** ($\alpha = 0.10$, guaranteed $\ge 90\%$ coverage):

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                              MIND-DM DELIVERY STATUS TAXONOMY                                    │
├────────────────────────┬──────────────────────┬──────────────────┬───────────────────────────────┤
│ Delivery Status        │ Conformal Set C(x)   │ Risk Probability │ Clinical UI Presentation      │
├────────────────────────┼──────────────────────┼──────────────────┼───────────────────────────────┤
│ **EVALUATED**          │ Singleton $\{1\}$ or │ Displayed        │ Full CDS warning card with    │
│                        │ Singleton $\{0\}$    │ $(\hat{p})$      │ Green, Amber, or Red badge.   │
├────────────────────────┼──────────────────────┼──────────────────┼───────────────────────────────┤
│ **QUALIFIED_UNCERTAIN**│ Doubleton $\{0, 1\}$ │ Displayed        │ Qualified CDS warning card:   │
│                        │                      │ $(\hat{p})$      │ "Epistemic Ambiguity: Model   │
│                        │                      │                  │ cannot exclude either class." │
├────────────────────────┼──────────────────────┼──────────────────┼───────────────────────────────┤
│ **QUALIFIED_OOD**      │ Boundary Violation   │ Qualified        │ "CDS Qualified: Extreme       │
│                        │                      │ (Displayed w/ !) │ Feature Boundary Exceeded."   │
├────────────────────────┼──────────────────────┼──────────────────┼───────────────────────────────┤
│ **ABSTAINED_SPARSE**   │ Suppressed           │ Suppressed       │ Neutral timeline notice:      │
│                        │                      │ (Null)           │ "CDS Abstained: Sparse Data." │
├────────────────────────┼──────────────────────┼──────────────────┼───────────────────────────────┤
│ **ABSTAINED_STALE**    │ Suppressed           │ Suppressed       │ Neutral timeline notice:      │
│                        │                      │ (Null)           │ "CDS Abstained: Stale Data."  │
└────────────────────────┴──────────────────────┴──────────────────┴───────────────────────────────┘
```

---

## 5. Clinical Operational Protocols by Delivery Status

### 5.1 Protocol for `ABSTAINED_SPARSE_DATA`
- **Clinical Display:** Decision support card is suppressed. The dashboard presents the raw historical lab table and SVG timeline with a neutral banner:
  > *"CDS Abstained: Patient has only 1 recorded encounter. Minimum 2 distinct longitudinal visits required for glycemic trajectory prediction."*
- **Action for Treating Physician:** Conduct routine clinical history; review available lab slips; schedule standard 3-month follow-up visit. The system will activate predictive decision support on the second recorded visit.

### 5.2 Protocol for `ABSTAINED_STALE_DATA`
- **Clinical Display:** Neutral banner displaying data freshness:
  > *"CDS Abstained: Most recent laboratory observation is 580 days old (> 18 months). Prediction deferred due to stale data."*
- **Action for Treating Physician:** Order a fresh diagnostic panel (Fasting Blood Glucose + HbA1c + Renal Function). Once fresh lab results are ingested, the CDS engine immediately calculates current deterioration risk.

### 5.3 Protocol for `QUALIFIED_UNCERTAIN` (Conformal Doubleton $\{0, 1\}$)
- **Clinical Display:** Displays calibrated risk probability alongside an epistemic uncertainty watermark:
  > *"CDS Qualified: Epistemic Uncertainty. Calibrated risk is 50.4%, but statistical prediction set is {0, 1}. The model cannot exclude either stable control or rapid deterioration with 90% confidence."*
- **Action for Treating Physician:** Do not rely on algorithmic stratification. Correlate with recent clinical notes, review self-monitored blood glucose (SMBG) logs, and exercise independent clinical judgment.

### 5.4 Protocol for `QUALIFIED_OOD` (Out-of-Distribution Feature Values)
- **Clinical Display:** Amber caution badge:
  > *"CDS Qualified: Patient feature profile violates validated physiological bounds (e.g. HbA1c 19.5% or Fasting Glucose 550 mg/dL)."*
- **Action for Treating Physician:** Audit laboratory specimen integrity (rule out analytical interference, hemoglobinopathies, or sample mix-up). Re-test if laboratory artifact is suspected.

---

## 6. Statutory Non-Device CDS Assertions

In compliance with US FDA Section 520(o) and CDSCO Medical Device Rules 2017:
1. `is_diagnostic: false` is permanently asserted across all API responses.
2. The platform never outputs autonomous drug dosing, insulin titrations, or medical prescriptions.
3. Registered Medical Practitioners retain complete clinical autonomy and responsibility for patient treatment.
