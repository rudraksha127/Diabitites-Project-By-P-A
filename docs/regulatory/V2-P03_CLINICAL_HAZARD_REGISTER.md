# MIND-DM — Clinical Hazard Register & Risk Management Matrix

**Document Identifier:** `V2-P03-HAZ-01`  
**Standard Compliance:** ISO 14971:2019 (Medical devices — Application of risk management to medical devices)  
**Clinical Scope:** Outpatient Longitudinal Diabetes Management Decision Support  

---

## 1. Risk Evaluation Criteria & Scales

### 1.1 Severity Categories (S)
- **S5 - Catastrophic:** Permanent severe injury or death (e.g., fatal severe hypoglycemia, untreated fatal ketoacidosis).
- **S4 - Critical:** Serious injury or irreversible health impairment requiring hospitalization (e.g., acute renal failure, severe hypoglycemia requiring IV dextrose).
- **S3 - Serious:** Reversible injury or temporary impairment requiring clinical intervention (e.g., symptomatic hyperglycemia, mild hypoglycemia).
- **S2 - Minor:** Inconvenience, slight temporary discomfort, or temporary delay in routine care without clinical harm.
- **S1 - Negligible:** Inconvenience without injury; no clinical consequences.

### 1.2 Probability Categories (P)
- **P5 - Frequent:** Occurs more than once per week ($>10^{-1}$ per encounter).
- **P4 - Probable:** Occurs once per month to once per week ($10^{-2}$ to $10^{-1}$).
- **P3 - Occasional:** Occurs once a year to once a month ($10^{-3}$ to $10^{-2}$).
- **P2 - Remote:** Rare; occurs once every few years ($10^{-4}$ to $10^{-3}$).
- **P1 - Improbable:** Extremely rare or practically impossible ($<10^{-4}$).

### 1.3 Risk Acceptance Matrix
- **High Risk ($S \times P \ge 15$ or $S=5$):** Unacceptable; design change mandatory.
- **Medium Risk ($8 \le S \times P < 15$):** As Low As Reasonably Practicable (ALARP); requires risk mitigation and clinician warnings.
- **Low Risk ($S \times P < 8$):** Broadly acceptable.

---

## 2. Clinical Hazard Analysis & Mitigation Matrix

| Hazard ID | Category | Hazard / Failure Mode | Hazardous Situation | Potential Harm | Inh S | Inh P | Inh Risk | Risk Control Measure (Mitigation) | Res S | Res P | Res Risk | Verification Method |
|:---|:---|:---|:---|:---|:---:|:---:|:---:|:---|:---:|:---:|:---:|:---|
| **HAZ-01** | Data Engine | **Glucose Unit Mismatch (mmol/L vs mg/dL)** | Ingestion of lab report using mmol/L (e.g. 11.1) parsed as mg/dL, or vice versa (180 mg/dL parsed as 180 mmol/L). | Physician misinterprets extreme hypoglycemia or severe hyperglycemia; inappropriate medication adjustment. | S4 | P3 | **12 (MED)** | Mandatory regex unit verification and range-bound sanity gating ($10 \le \text{mg/dL} \le 1000$; $1.0 \le \text{mmol/L} \le 55.5$). Automatic unit harmonization with explicit original unit badge on UI. | S4 | P1 | **4 (LOW)** | Automated unit conversion test suite (`tests/data_engineering/test_unit_harmonization.py`). |
| **HAZ-02** | Clinical Cognition | **Naive Equivalence of Prescription and Ingestion** | System assumes prescribed medication was actually taken by patient at full dose; fails to detect 90-day non-refill gap. | Doctor escalates to high-dose insulin believing oral therapy failed, causing severe hypoglycemia when patient resumes compliance. | S5 | P3 | **15 (HIGH)** | Implementation of 5-Tier Medication Semantic Model. Display of explicit Proportion of Days Covered (PDC) and refill discontinuity indicator; visual banner highlighting adherence gap. | S5 | P1 | **5 (LOW)** | Adherence simulation test suite and clinician user testing (`tests/labeling/test_track_b_labels.py`). |
| **HAZ-03** | Usability / UI | **Alert Fatigue & Desensitization** | Excessive non-actionable or false-positive alerts overwhelm clinician during busy 8-minute consultation. | Clinician disables or ignores all system alerts, subsequently missing true critical acute deterioration warnings. | S4 | P4 | **16 (HIGH)** | Strict conformal prediction gating (only warnings meeting $\ge 90\%$ calibrated confidence displayed). Maximum alert density capped at $\le 1$ alert per 20 visits; one-click dismissal with audit logging. | S4 | P2 | **8 (LOW)** | Alert density monitoring scripts and clinician cognitive burden audits. |
| **HAZ-04** | Algorithmic | **Conformal Under-Coverage on Demographic Subgroups** | Predictive deterioration model under-covers specific sub-populations (e.g. elderly $>75$ years or patients with chronic kidney disease CKD Stage 4). | Inaccurate risk estimates displayed without warning; delayed intervention for vulnerable demographics. | S4 | P3 | **12 (MED)** | Group-conditional conformal calibration. Explicit visual warning tag displayed whenever a patient belongs to a sparse or high-variance demographic cluster. | S4 | P1 | **4 (LOW)** | Subgroup calibration test suite (`tests/baselines/test_evaluation_metrics_and_ci.py`). |
| **HAZ-05** | Security / Tenant | **Cross-Clinic Data Bleed (Multi-Tenant Leak)** | Software displays longitudinal lab records of Patient A belonging to Clinic X inside Clinic Y's dashboard. | Severe breach of patient confidentiality (DPDP Act violation); incorrect treatment administered to wrong patient. | S4 | P2 | **8 (MED)** | Row-Level Security (RLS) and cryptographic tenant isolation in PostgreSQL. Hard programmatic assertion on `tenant_id` at database, ORM, and API middleware layers. | S4 | P1 | **4 (LOW)** | Multi-tenant security penetration tests and automated isolation test suite (`tests/unit/test_provenance.py`). |
| **HAZ-06** | Usability | **Over-Reliance / Automation Bias** | Junior clinician assumes software prediction curve is an absolute diagnostic fact and ceases independent clinical examination. | Missed atypical medical conditions, unmodeled drug-drug interactions, or secondary diabetes causes. | S4 | P3 | **12 (MED)** | Prominent non-device CDS watermarking on all UI screens: *"Informational Decision Support Only. Treat the Patient, Not the Prediction."* All predictions display transparent wide conformal intervals and link to raw source records. | S4 | P1 | **4 (LOW)** | Human-factors usability evaluation and clinician onboarding training certification. |
| **HAZ-07** | Pipeline | **Temporal Future Leakage during Data Processing** | Future laboratory measurements or diagnosis codes inadvertently included in features computed for a historical prediction index date. | Over-optimistic model performance during development; catastrophic failure and unpredictable predictions in production. | S4 | P3 | **12 (MED)** | Strict immutability and temporal point-in-time joins enforced in feature store. Hard assertions verifying zero events post-dating index date in all preprocessing pipelines. | S4 | P1 | **4 (LOW)** | Automated temporal leakage tests (`tests/preprocessing/test_split_safety_and_leakage.py`). |

---

## 3. Residual Risk Statement & Conclusion

All identified hazards have been subjected to documented risk control measures. Following the implementation of architectural controls (range-bound unit harmonization, 5-tier medication semantics, conformal uncertainty gating, multi-tenant RLS, and temporal leakage guards), all residual risk levels are classified as **LOW** and considered acceptable under ISO 14971 standards for non-device clinical decision support.
