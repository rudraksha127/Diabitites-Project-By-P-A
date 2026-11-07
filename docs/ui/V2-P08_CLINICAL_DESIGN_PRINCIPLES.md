# MIND-DM — Clinical Design Principles & Visual System

**Document Identifier:** `V2-P08-DES-01`  
**Version:** 1.0 (Authoritative Clinical UX Standard)  
**Target Users:** Consultant Diabetologists, Endocrinologists (MD/DM), Clinic Nurses  
**Status:** Approved for Design System Implementation  

---

## 1. Executive Design Philosophy

Healthcare software is notorious for cluttered interfaces, alert fatigue, and administrative overhead that exacerbates physician burnout. In Indian private and hospital outpatient clinics, a specialist evaluates **35 to 60 patients in a 4-hour morning session**, leaving an average consultation window of **6 to 10 minutes per patient**.

MIND-DM's design system is engineered around a singular mission:  
**Empower the physician with complete longitudinal clarity in under 30 seconds, eliminating manual paper hunting while never encroaching on their medical authority.**

```
+-----------------------------------------------------------------------------------+
| THE 30-SECOND GLANCEABILITY TARGET                                                |
|                                                                                   |
|  [Second 0-5]    Patient Master Check: Age, Sex, BMI, Baseline vs Current HbA1c    |
|  [Second 5-15]   Longitudinal Trajectory: 24-month HbA1c slope & Renal eGFR trend  |
|  [Second 15-25]  Medication Reality: Active Regimen vs 180-day Refill Gaps (PDC)  |
|  [Second 25-30]  Conformal Safety Context: Calibrated Interval (Non-Device CDS)   |
|                                                                                   |
|  ==> Clinician spends remaining 5.5 to 9.5 minutes communicating with patient     |
+-----------------------------------------------------------------------------------+
```

---

## 2. Core Clinical Design Principles

### Principle 1: Never Rely on Alarmist Red-Only Presentation
- **The Problem:** Generic AI dashboards plaster red banners across the screen for any abnormal test value. In diabetes care, $80\%$ of outpatient lab values are technically "abnormal" (e.g. HbA1c $8.2\%$). Excessive red triggers **alert desensitization**, causing doctors to ignore genuine life-threatening emergencies.
- **The MIND-DM Standard:** 
  - Subdued, muted status palettes (Soft amber `#FEF7E0` with dark amber text `#B06000` for reviews; Soft green `#E6F4EA` for stability).
  - High-intensity red (`#C5221F`) is strictly reserved for acute safety boundaries (severe hypoglycemia $<50\text{ mg/dL}$, sudden acute kidney injury with eGFR drop $>30\%$, or malignant hypertension $\text{SBP} > 180\text{ mmHg}$).
  - Every status badge must combine **Color + Distinct Icon + Clear Text Label** (WCAG 2.2 Level AA requirement).

### Principle 2: Zero Decorative Deception (Authentic Interactivity)
- Every visual card, chip, button, or graph node must either be genuinely interactive or render in a clearly distinct, non-clickable state.
- Hover states and shadow elevations are forbidden on static display containers.
- If a data point appears on a trajectory chart, clicking it MUST open the underlying provenance modal showing the original laboratory PDF and reporting pathologist.

### Principle 3: Preserving Time Semantics & Dual Representation
- In outpatient care, external lab tests are frequently performed days or weeks before consultation.
- The interface must prominently display the **Specimen Collection Date** (clinical event time) rather than the date the file was uploaded into the software.
- All lab values must offer **Dual Representation**: displaying both the standard clinical unit (e.g., Fasting Glucose in $\text{mg/dL}$) and the normalized SI / IFCC unit (e.g., $\text{mmol/L}$, $\text{mmol/mol}$).

### Principle 4: Explicit Clinical Uncertainty (Conformal Interval Presentation)
- Deterministic point predictions (e.g. *"Patient HbA1c will be 8.8% in 90 days"*) foster false certainty and mislead clinicians.
- MIND-DM displays calibrated **Conformal Prediction Intervals** with guaranteed marginal coverage ($\ge 90\%$): e.g. *"Projected 90-day HbA1c: 8.9% (90% Conformal Interval: 8.6% - 9.3%)"*.
- If historical data is sparse ($<2$ HbA1c values in 12 months), the system explicitly **abstains** with neutral copy: *"Prediction Abstained: Longitudinal data sparse."*

### Principle 5: Strict Non-Device CDS Copy (Zero Directive Prescribing)
- System copy must NEVER output prescriptive or imperative treatment directives (e.g., *"Prescribe Metformin 1000mg"*, *"Titrate Insulin by 4 units"*, *"Diagnose Diabetic Nephropathy"*).
- Permitted copy is strictly descriptive and longitudinal: *"Trajectory indicates upward drift over 180 days concurrent with medication refill gap (PDC: 64%)."*
- Every view displays the non-device statutory watermark: *"Informational Decision Support Only. Treat the Patient, Not the Prediction."*

---

## 3. High-Density Information Layout Hierarchy

```
+---------------------------------------------------------------------------------------+
| GLOBAL SHELL: Clinic Tenant Name | Patient Search (Cmd+K) | User Profile | Logout     |
+---------------------------------------------------------------------------------------+
| PATIENT BANNER: Ananya Sen, 52F | YOB: 1974 | Masked ID: P-402 | BMI: 28.4 (Overweight)|
+---------------------------------------------------------------------------------------+
| 30-SECOND GLANCEABLE SUMMARY (4 High-Density Cards)                                   |
| [Latest HbA1c: 8.4% (Δ +0.6)] | [eGFR: 64 mL/min (CKD G2)] | [BP: 136/84] | [PDC: 68%]|
+---------------------------------------------------------------------------------------+
| INTERACTIVE LONGITUDINAL TRAJECTORY CANVAS (24-Month Multi-Track Canvas)              |
| Track 1: HbA1c Trendline (%) with Conformal Projection Range                          |
| Track 2: eGFR Slope Line (CKD-EPI 2021) with Clinical Stage Bands                      |
| Track 3: 5-Tier Medication Swimlanes (Prescriptions vs Actual Refill Bars)            |
+---------------------------------------------------------------------------------------+
| CONSULTATION ACTION DOCK (Collapsible Bottom / Right Drawer)                          |
| - Pre-Consultation Summary | - Encounter Notes & Impression | - [Sign Encounter Note]  |
+---------------------------------------------------------------------------------------+
| STATUTORY WATERMARK: Informational Decision Support Only. Treat the Patient.          |
+---------------------------------------------------------------------------------------+
```
