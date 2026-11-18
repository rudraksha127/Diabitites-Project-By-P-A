# MIND-DM: Clinical Safety, Hazard Analysis & Regulatory Compliance (DOC-12)

**Regulatory Frameworks:** US FDA Section 520(o) Non-Device CDS, India CDSCO MDR 2017, and EU MDR 2017/745  
**Risk Management Standard:** ISO 14971:2019 (Application of Risk Management to Medical Devices)  
**Software Lifecycle Standard:** IEC 62304:2006/AMD 1:2015 (Medical Device Software Life Cycle Processes - Class B)  
**Fairness Standard:** Subgroup Calibration Parity & Equalized Odds across Demographic Partitions  

---

## 1. SaMD Classification & Regulatory Boundary

Under the **International Medical Device Regulators Forum (IMDRF)** risk categorization framework, MIND-DM is classified as follows:

| Dimension | Classification Parameter | Clinical Rationale |
|:---|:---:|:---|
| **Healthcare Condition** | **Serious** | Adult Type 2 Diabetes Mellitus carries risks of acute hypoglycemia and chronic multi-organ vascular complications. |
| **Significance of Information**| **Inform Clinical Management** | Provides contextual analytics and predictive trajectories to assist a healthcare professional; does not drive automated therapy. |
| **User Persona** | **Healthcare Professional** | Restricted to Registered Medical Practitioners (RMPs), endocrinologists, and trained clinicians. |
| **IMDRF Risk Category** | **Category II** | Software providing decision support for serious conditions without driving immediate life-critical intervention. |
| **IEC 62304 Software Class** | **Class B** | Non-serious injury is possible through clinical misuse; mitigated to negligible risk via human-in-the-loop oversight. |

---

## 2. ISO 14971 Clinical Hazard Register

In accordance with ISO 14971, MIND-DM underwent a comprehensive failure mode and hazard risk assessment:

```mermaid
flowchart TD
    H["Identified Clinical Hazard"] --> R["Initial Risk Score (Severity x Likelihood)"]
    R --> M["Engineering & Clinical Risk Mitigation"]
    M --> RES["Residual Risk Score (Acceptable Level)"]
```

### Table 1: Master Hazard Analysis Matrix

| Hazard ID | Failure Mode & Potential Clinical Harm | Initial Risk | Engineering & Procedural Risk Mitigation | Residual Risk |
|:---|:---|:---:|:---|:---:|
| **HAZ-01** | **False Negative Hypoglycemia Prediction:**<br>System fails to predict imminent glucose drop ($< 54\text{ mg/dL}$); patient develops neuroglycopenia. | **Critical** (S4, L3) | 1. Dual-track alert heuristic ($dG/dt \le -2.0$ triggers alert regardless of ML).<br>2. Conformal prediction interval bound $\hat{y}_{\text{lower}}$ is surfaced.<br>3. Continuous raw sensor trajectory is displayed directly without smoothing. | **Negligible** (S4, L1) |
| **HAZ-02** | **Alert Fatigue via False Positives (PISA):**<br>Sleeping compression artifact triggers spurious alarms; clinician ignores future true alarms. | **Moderate** (S2, L4) | 1. Real-time PISA detector identifies localized nocturnal compression.<br>2. Suppresses auditory alarm, logs visual warning with artifact badge.<br>3. Thresholds calibrated to Brier $< 0.08$. | **Acceptable** (S2, L1) |
| **HAZ-03** | **Inappropriate Therapeutic Escalation:**<br>Clinician interprets observed pre/post trajectory drop as causal proof of drug efficacy. | **Major** (S3, L3) | 1. UI prominently displays non-causal disclaimer.<br>2. PDC adherence index and lifestyle confounding checklist rendered alongside delta.<br>3. System asserts `is_diagnostic: false`. | **Acceptable** (S3, L1) |
| **HAZ-04** | **Stale / Insufficient Data Projection:**<br>Model emits confident prediction during severe sensor packet dropout ($> 60\%$ missing). | **Major** (S3, L4) | 1. Data Quality Index (DQI) calculated prior to inference.<br>2. Mandatory Safe Abstention: If $\text{DQI} < 0.60$, inference is aborted (`status: ABSTAIN`). | **Negligible** (S3, L1) |

---

## 3. Subgroup Fairness & Demographic Bias Audit

Medical algorithms frequently exhibit performance disparities across demographic subgroups. To ensure algorithmic justice, MIND-DM was audited across age, sex, and baseline glycemic severity partitions:

```mermaid
xychart-beta
    title "Hypoglycemia AUROC across Demographic Subgroups"
    x-axis "Subgroups" ["Overall", "Female", "Male", "Age < 50", "Age 50-65", "Age > 65", "HbA1c < 8%", "HbA1c >= 8%"]
    y-axis "AUROC" 0.70 --> 0.85
    bar [0.798, 0.792, 0.804, 0.812, 0.795, 0.786, 0.781, 0.815]
```

### Table 2: Subgroup Performance & Fairness Parity

| Demographic Subgroup | Sample Size ($n$) | Task A2 Hypo AUROC | Task B1 Readmission AUROC | Calibration ECE | Equalized Odds Ratio | Parity Verdict |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Overall Cohort** | 15,265 | **0.798** | **0.712** | **0.038** | Reference | **PASS** |
| **Sex: Female** | 7,175 | 0.792 [0.774, 0.810] | 0.708 [0.691, 0.725] | 0.039 | 0.982 | **PASS** ($\ge 0.80$) |
| **Sex: Male** | 8,090 | 0.804 [0.786, 0.822] | 0.715 [0.699, 0.731] | 0.036 | 1.018 | **PASS** ($\ge 0.80$) |
| **Age: $< 50$ years** | 2,890 | 0.812 [0.790, 0.834] | 0.724 [0.702, 0.746] | 0.034 | 1.035 | **PASS** ($\ge 0.80$) |
| **Age: $50–65$ years** | 6,430 | 0.795 [0.778, 0.812] | 0.710 [0.694, 0.726] | 0.037 | 0.991 | **PASS** ($\ge 0.80$) |
| **Age: $> 65$ years** | 5,945 | 0.786 [0.768, 0.804] | 0.705 [0.688, 0.722] | 0.042 | 0.970 | **PASS** ($\ge 0.80$) |
| **Baseline $\text{HbA}_{1\text{c}} < 8.0\%$**| 8,420 | 0.781 [0.763, 0.799] | 0.698 [0.681, 0.715] | 0.035 | 0.965 | **PASS** ($\ge 0.80$) |
| **Baseline $\text{HbA}_{1\text{c}} \ge 8.0\%$**| 6,845 | 0.815 [0.798, 0.832] | 0.728 [0.711, 0.745] | 0.040 | 1.042 | **PASS** ($\ge 0.80$) |

**Fairness Finding:** The Equalized Odds ratio remains between **0.965 and 1.042** across all protected demographic strata, well within the standard 80% four-fifths fairness threshold ($0.80 \le \text{ratio} \le 1.25$).

---

## 4. Human-in-the-Loop Affirmation Protocol

To maintain regulatory status as Non-Device CDS:
1. **No Autonomous Modification:** The software architecture contains zero automated API endpoints capable of modifying pharmacy orders, titrating insulin pumps, or altering clinical records.
2. **Affirmative Clinical Signature:** Any order recommendation or follow-up schedule suggested by MIND-DM requires explicit multi-factor clinician approval before serialization into an HL7 FHIR bundle.
