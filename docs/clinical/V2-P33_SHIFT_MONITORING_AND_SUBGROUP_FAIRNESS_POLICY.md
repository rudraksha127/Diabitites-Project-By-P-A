# MIND-DM Clinical Policy: Subgroup Fairness, Continuous Drift Surveillance & Model Re-Qualification (V2-P33)

**Document ID:** `POL-CLIN-003`  
**Version:** 1.0 (Frozen Clinical Policy)  
**Effective Date:** November 2026  
**Target Audience:** Treating Physicians (RMPs), Diabetes Specialists, Clinical Safety Committee, Lead Biostatisticians, Medical Directors  
**Cross-References:** `PRD-REQ-002`, `GATE-FAIR-01`, `GATE-FAIR-02`, `GATE-FAIR-03`, `ADR-017`, `POL-CLIN-001`, `POL-CLIN-002`, `V2-P33_ROBUSTNESS_AND_SUBGROUPS_REPORT.md`  
**Regulatory Notice:** Non-Device Clinical Decision Support (CDS) under US FDA 520(o) and CDSCO Medical Device Rules 2017 (`is_diagnostic: false`).  

---

> [!CAUTION]
> **STATUTORY CLINICAL GOVERNANCE INVARIANT:**  
> **DO NOT INFER REAL-WORLD MNAR FROM SIMULATIONS:** Simulated missingness (MCAR/MAR) and noise tests establish algorithmic stability only. Real-world Missing Not At Random (MNAR) processes—such as patients who miss appointments due to clinical deterioration or financial hardship—must be prospective monitored through clinical site surveillance. MIND-DM strictly asserts `is_diagnostic: false`; clinicians retain independent medical authority.

---

## 1. Clinical Purpose & Regulatory Rationale

Healthcare artificial intelligence systems frequently exhibit insidious performance degradation when deployed into real-world outpatient settings due to:
1. **Demographic Biases & Disparities:** Systematic under-performance in protected demographic groups (e.g. elderly patients or women) leading to undertriage, delayed therapeutic escalation, or clinical harm.
2. **Clinical Practice & Covariate Shift:** Changes in institutional prescribing patterns, laboratory instrumentation, patient demographics, or regional referral networks that shift feature distributions away from the training baseline.
3. **Alert Fatigue:** Rapid inflation of warning alerts caused by population drift, eroding clinician trust and leading doctors to disable or disregard decision support.

Under the MIND-DM Master Blueprint (`V2-P33`), this policy establishes inviolable demographic fairness standards, automated weekly drift surveillance thresholds, and formal re-qualification triggers to ensure patient safety across all partner clinics.

---

## 2. Inviolable Demographic Parity Gates

MIND-DM enforces quantitative parity gates across protected demographic and clinical strata on all held-out evaluation sets before model deployment:

```mermaid
flowchart LR
    A[Cohort Evaluation] --> B{Demographic Fairness Audit}
    B --> C["Gender Parity: |Delta AUC| <= 0.04 & |Delta TPR| <= 0.05"]
    B --> D["Age Parity: |Delta AUC| <= 0.04 & |Delta TPR| <= 0.05"]
    B --> E["Multiplicity: Benjamini-Hochberg FDR alpha=0.05"]
    B --> F["Privacy: Suppress cells where N < 10"]
    
    C --> G[GATE-FAIR-01 & 02 PASS]
    D --> G
    E --> G
    F --> G
```

### 2.1 Demographic Parity Thresholds

| Gate Identifier | Protected Cohort Attribute | Required Parity Bound | Observed Value (V2-P33 Test Split) | Clinical Outcome |
|:---|:---|:---:|:---:|:---:|
| **GATE-FAIR-01** | **Gender AUROC Parity** | $\|\text{AUC}_{\text{male}} - \text{AUC}_{\text{female}}\| \le 0.04$ | **$0.0287$** ($0.9681$ vs $0.9394$) | **PASS** |
| **GATE-FAIR-02** | **Gender Sensitivity (TPR) Parity** | $\|\text{TPR}_{\text{male}} - \text{TPR}_{\text{female}}\| \le 0.05$ | **$0.0433$** ($93.28\%$ vs $88.95\%$) | **PASS** |
| **GATE-FAIR-03** | **Missingness Robustness** | Relative AUROC drop under 30% lab missingness $\le 0.08$ | **$0.0011$ ($0.11\%$)** | **PASS** |
| **GATE-FAIR-04** | **Age AUROC Parity** | $\max \|\text{AUC}_i - \text{AUC}_j\| \le 0.04$ across $<45, 45-65, \ge 65$ | **$0.0109$** | **PASS** |
| **GATE-FAIR-05** | **Age Sensitivity Parity** | $\max \|\text{TPR}_i - \text{TPR}_j\| \le 0.05$ across $<45, 45-65, \ge 65$ | **$0.0434$** | **PASS** |

### 2.2 Subgroup Privacy Safeguards (`BR-REG-002`)
In compliance with the Indian Digital Personal Data Protection Act, 2023 (DPDP Act 2023) and DISHA guidelines:
- Any demographic or clinical subgroup with sample size $N < 10$ must be **automatically suppressed** from clinical dashboards and performance reports.
- Suppressed groups display the statutory label: `[SUPPRESSED: N < 10 FOR PRIVACY COMPLIANCE]`.
- Cross-tabulations that allow deductive re-identification of individual outpatient records are strictly prohibited.

---

## 3. Continuous Covariate Drift Surveillance Protocol

To detect insidious distribution shifts in Indian outpatient clinics, MIND-DM institutes an automated, multi-tiered drift monitoring protocol powered by the **Population Stability Index (PSI)** and **Wasserstein Distance**.

```mermaid
stateDiagram-v2
    [*] --> WeeklySurveillance: Automated Monday Batch Audit
    WeeklySurveillance --> NormalOperation: PSI < 0.10 across all features
    WeeklySurveillance --> ModerateWarning: 0.10 <= PSI < 0.25 on any core lab
    WeeklySurveillance --> CriticalAlert: PSI >= 0.25 on baseline HbA1c or Glucose
    
    NormalOperation --> WeeklySurveillance: Continue standard cadence
    
    ModerateWarning --> IncreasedSurveillance: Elevate audit to twice-weekly
    ModerateWarning --> LeadBiostatisticianReview: Notify clinical data team
    
    CriticalAlert --> AutomaticAbstention: Intercept predictions with QUALIFIED_OOD
    CriticalAlert --> ClinicalSafetyCommittee: Convene emergency review
    ClinicalSafetyCommittee --> RecalibrationProtocol: Retrain & Recalibrate
    RecalibrationProtocol --> WeeklySurveillance: Re-qualify model
```

### 3.1 Population Stability Index (PSI) Action Tiers

$$\text{PSI} = \sum_{b=1}^B (P_b - Q_b) \ln\left(\frac{P_b}{Q_b}\right)$$

| PSI Divergence Tier | Numerical Boundary | System Status | Clinical Action Required | Responsible Owner |
|:---|:---:|:---:|:---|:---|
| **NEGLIGIBLE** | $\text{PSI} < 0.10$ | `NORMAL_OPERATION` | Continue standard weekly batch surveillance. No clinician interruption. | Automated Monitor |
| **MODERATE** | $0.10 \le \text{PSI} < 0.25$ | `ADVISORY_MONITORING` | Notify Lead Biostatistician; increase monitoring cadence to twice-weekly; audit laboratory calibration. | Lead Biostatistician |
| **SIGNIFICANT** | $\text{PSI} \ge 0.25$ | `CRITICAL_ABSTENTION` | **Automatic CDS Interception:** Transition model delivery status to `QUALIFIED_OOD`; display data shift disclaimer to clinicians; initiate emergency re-qualification protocol. | Clinical Safety Committee / CMO |

### 3.2 Monitored Biomarkers & Features
The following core features must be audited weekly against the frozen reference baseline:
1. `baseline_hba1c`: Primary glycemic trajectory anchor (statutory priority).
2. `mean_fasting_glucose`: Fasting plasma glucose longitudinal average.
3. `systolic_bp`: Cardiovascular comorbidity indicator.
4. `pdc_adherence_180d`: Proportion of Days Covered (180-day dispensing adherence).
5. `age`: Patient demographic profile.
6. `mean_inter_visit_days`: Normalized outpatient consultation cadence.

---

## 4. Alert Frequency Ceiling & Clinician Fatigue Prevention

Clinical decision support systems fail when excessive false-positive alarms interrupt outpatient consultations:
1. **Red Alert Ceiling:** High-risk Red warning flags are strictly constrained to $\le 3.0$ alerts per 100 outpatient consultations.
2. **Weekly Alert Volume Audit:**
   - If weekly Red alert volume at any clinic exceeds **$5.0\%$ of consultations**, the system flags potential population drift or uncalibrated shifts.
   - The clinic administrator receives an automated advisory, and the Medical Director investigates potential changes in patient intake case-mix.
3. **Traceable Attributions (SHAP):** 100% of generated alerts must be accompanied by non-diagnostic, plain-language clinical explanations (e.g., *"Elevated HbA1c drift (+0.8%) and declining medication dispensing refill rate (PDC 58%)"*).

---

## 5. Model Re-Qualification & Recalibration Protocol

Before a retrained or recalibrated model may be promoted into clinical serving:
1. **Independent Test Set Isolation:** The recalibrated model must be evaluated on an independent, unseen patient partition with zero data leakage.
2. **Statutory Gate Re-Verification:**
   - Brier Score $\le 0.12$ (`GATE-STA-01`).
   - Expected Calibration Error $\le 0.05$ (`GATE-STA-02`).
   - Conformal Prediction Coverage $\ge 90.0\%$ at $\alpha = 0.10$ (`GATE-STA-03`).
   - Gender and Age Disparity $\le 0.04$ (`GATE-FAIR-01/02`).
3. **Two-Physician Sign-Off:** Written sign-off from at least two independent Registered Medical Practitioners (RMPs) certifying clinical non-inferiority.
4. **Audit Trail Logging:** All calibration parameters, PSI traces, and physician approvals are committed to the append-only cryptographic audit ledger (`docs/execution/WORK_LOG.md` and database audit tables).

---

## 6. Document Governance

- **Policy Owner:** Chief Medical Officer & Lead Clinical AI Governance Scientist
- **Review Cycle:** Annual or immediately following any `SIGNIFICANT` PSI drift alert ($\ge 0.25$)
- **Enforcement Authority:** Automated in `src/mind_dm/evaluation/robustness.py` and gating microservices
