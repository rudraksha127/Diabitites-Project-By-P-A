# MIND-DM — Falsifiable Product Hypotheses

**Document Identifier:** `V2-P02-HYP-01`  
**Phase:** Discovery & Validation  
**Methodological Requirement:** Every hypothesis must be empirical, quantifiable, and falsifiable with a documented failure threshold.

---

## 1. Product & Clinical Hypotheses Matrix

| ID | Domain | Falsifiable Hypothesis Statement | Validation Metric & Method | Falsification Threshold (Reject if...) | Status |
|:---|:---|:---|:---|:---|:---:|
| **H-01** | Value Proposition | **We believe** outpatient endocrinologists spend >30% of follow-up consultation time reconstructing historical lab and medication records from paper files, **and that** providing an automated longitudinal timeline will reduce pre-consultation review time to <60 seconds. | Time-motion analysis across 50 observed consultations. | Average pre-consultation review time with MIND-DM exceeds **90 seconds**, or time savings is **<40%** over baseline paper review. | **HYPOTHESIS** |
| **H-02** | Usability & Cognition | **We believe** clinicians will assimilate a patient's 24-month HbA1c trajectory, eGFR stability, and current medication regimen within **30 seconds** on the MIND-DM dashboard without requiring navigation training. | First-time usability test with 10 practicing diabetologists using synthetic patient records. | >20% of participants fail to identify glycemic deterioration or dose gaps within **45 seconds** of viewing the dashboard. | **HYPOTHESIS** |
| **H-03** | Clinical Value | **We believe** surfacing objective Proportion of Days Covered (PDC) and refill gap indicators will alter clinician therapy decisions in at least 15% of uncontrolled T2DM visits (preventing premature drug intensification when non-adherence is the true cause). | Simulated vignette study with 20 endocrinologists comparing decisions with vs without adherence ledgers. | Change in therapeutic decision observed in **<8%** of discordant case vignettes. | **HYPOTHESIS** |
| **H-04** | Medication Intelligence | **We believe** standardizing Indian commercial brand names into a 5-tier semantic model (Prescription $\neq$ Dispensing $\neq$ Ingestion) will eliminate clinical ambiguity regarding active generic molecules in >95% of consultations. | Brand-to-generic mapping audit across 500 real outpatient prescription records from partner clinics. | Mapping error rate or unmapped commercial Indian diabetes brand rate exceeds **5%**. | **HYPOTHESIS** |
| **H-05** | Safety & Trust | **We believe** clinicians will reject any decision support system that produces more than **1.5 false-positive deterioration alerts per day**, and that conformal prediction uncertainty gating will keep alert density below 1.0 alert per 20 consultations. | 14-day shadow-mode alert monitoring in an active outpatient clinic. | Alert frequency exceeds **2.0 alerts per day**, or clinician survey reports perceived alert fatigue score **>3/5**. | **HYPOTHESIS** |
| **H-06** | Regulatory & Legal | **We believe** positioning MIND-DM strictly as Non-Device Clinical Decision Support (CDS) with full provenance citations and transparent rationales will meet regulatory approval thresholds for deployment without formal premarket SaMD clearance. | Independent regulatory legal audit under CDSCO MDR 2017 & US FDA Section 520(o). | Legal counsel concludes product constitutes a regulated Medical Device Software requiring clinical trial clearance. | **HYPOTHESIS** |
| **H-07** | Integration Friction | **We believe** clinic owners will reject standalone software that requires manual duplicate data entry, but will adopt a browser-extension overlay or lightweight FHIR connector that synchronizes with their existing EMR in <3 seconds. | Clinic administrator interview responses and technical pilot onboarding logs. | >30% of clinic owners decline pilot due to integration complexity or duplicate entry friction. | **HYPOTHESIS** |
| **H-08** | Commercial Willingness-to-Pay | **We believe** independent diabetes clinic owners are willing to pay between **₹3,000 and ₹5,000 per doctor per month** for software that saves 1 hour/day of documentation and improves patient retention. | Discovery interview willingness-to-pay testing using the Van Westendorp Price Sensitivity Meter. | Median acceptable price point falls below **₹1,500/month**, indicating insufficient commercial viability. | **HYPOTHESIS** |
| **H-09** | Patient Retention Impact | **We believe** clinics using automated longitudinal follow-up tracking will reduce 12-month outpatient drop-out rates from the industry baseline of ~40% to below 25%. | 6-month prospective cohort follow-up audit at partner pilot clinic. | Reduction in 12-month patient drop-out is **<10% relative delta**. | **HYPOTHESIS** |
| **H-10** | Algorithmic Transportability | **We believe** baseline gradient boosted tree models trained on canonical EHR features will maintain calibration (ECE < 0.08) when evaluated on new clinic sites without requiring retraining. | Multi-site cross-validation on synthetic stratified outpatient cohorts. | Calibration error on unseen clinic cluster exceeds **ECE = 0.12** or AUPRC drops by **>20%**. | **HYPOTHESIS** |

---

## 2. Hypothesis Testing Schedule & Gate Alignment

- **Phase 1 (Discovery & Strategy):** Hypotheses H-01, H-02, H-06, H-07, and H-08 evaluated through clinician research interviews and regulatory legal briefs.
- **Phase 2 (Data Platform & Architecture):** Hypothesis H-04 validated during Canonical Schema (V2-P10) and Medication Semantics (V2-P12).
- **Phase 3 (Modeling & Evaluation):** Hypotheses H-05 and H-10 validated during Baseline Modeling (V2-P24–P25) and Calibration Audits (V2-P31–P32).
- **Phase 4 (Clinical Pilot & Trial):** Hypotheses H-03 and H-09 validated during prospective shadow-mode pilot deployment.
