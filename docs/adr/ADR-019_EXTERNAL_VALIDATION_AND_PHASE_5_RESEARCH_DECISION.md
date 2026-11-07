# ADR-019: Independent Cohort Validation Standards, Negative Finding Preservation, and Phase 5 Research Decision

**Status:** APPROVED  
**Date:** November 2026  
**Deciders:** Lead ML Researcher, Lead Systems Architect, Clinical Safety Officer, Regulatory Compliance Lead  
**Cross-References:** `GATE-G6`, `PRD-REQ-002`, `POL-CLIN-001`, `POL-CLIN-002`, `POL-CLIN-003`, `POL-CLIN-004`, `ADR-014`, `ADR-015`, `ADR-016`, `ADR-017`, `ADR-018`, `Decision D-030`  

---

## 1. Context and Problem Statement

As MIND-DM concludes Phase 5 (Modeling and Clinical Machine Learning Governance), the system must pass Gate **G6 (Independent Validation)** to determine whether the parsimonious CatBoost champion (`TRIAL_01`) is scientifically sound, safe, and ready for application integration in Phase 6.

A major ethical and regulatory risk in healthcare machine learning is the misrepresentation of internal retrospective splits as "external clinical validation," coupled with the concealment of negative findings when models fail on out-of-domain data. Furthermore, clinical adoption hinges upon false alert rates: if a CDS tool floods clinicians with false positives, it is swiftly deactivated.

Under Prompt `V2-P35`, MIND-DM must evaluate independent cohort transportability, preserve negative findings, assess false alert burden, and satisfy the statutory Acceptance Gate:
> *"No external validation claim if only random split or same-site retrospective test; preserve negative findings."*

---

## 2. Decision Drivers

1. **Acceptance Gate Compliance:** An internal random split ($N = 750$) must never be labeled or marketed as "external clinical validation."
2. **Preservation of Negative Findings:** Any domain collapse or cross-domain performance failure must be rigorously documented rather than concealed.
3. **Temporal Invariance:** Performance across chronological observation splits (Early vs Late) must maintain bounded degradation ($\Delta\text{AUROC} \le 0.05$).
4. **Geographic Multi-Site Transportability:** The model must demonstrate consistent discrimination across varied healthcare settings (Metro Tertiary, Tier-2 Regional, Semi-Urban Community).
5. **Clinician Alert Burden Control:** At high-risk operational thresholds, the false positive alert frequency must not exceed $5.0$ alarms per 100 patient consultations.
6. **Phase 5 Closure & Binding Research Decision:** A formal Continue / Revise / Stop decision must be synthesized to govern the transition into Phase 6 application engineering.
7. **Statutory Non-Device CDS Assertion:** The software must maintain strict Non-Device Clinical Decision Support status under US FDA 520(o) and CDSCO Medical Device Rules 2017.

---

## 3. Considered Options

- **Option A (Claim External Validation on Internal Holdout):** Treat the 15% holdout partition as external validation and proceed directly to full production. *(Rejected: Severe regulatory and ethical violation; creates false clinical confidence; violates Acceptance Gate)*.
- **Option B (Revise or Halt Due to Inpatient Transfer Failure):** Declare the model failed because it cannot predict acute 30-day readmissions in US inpatient hospitals (UCI 130). *(Rejected: Outpatient chronic glycemic deterioration and acute inpatient readmission are fundamentally distinct endpoints; cross-domain collapse was expected per V2-P21; penalizes outpatient models for irrelevant inpatient tasks)*.
- **Option C (Unified Multi-Cohort Validation with Preserved Negative Findings and Controlled Shadow-Mode Promotion):**
  - Explicitly restrict `is_external_validation_claim: false` on internal retrospective splits.
  - Evaluate temporal and multi-site transportability, confirming low degradation ($\Delta\text{AUROC} = 0.0077$).
  - Rigorously document and publish the negative finding on external acute inpatient transfer in the Model Card, establishing an explicit contraindication against inpatient use.
  - Confirm low false alert burden ($2.40$ false alerts / 100 consults in Red Tier).
  - Formally issue a **CONTINUE TO CONTROLLED CLINICAL SHADOW-MODE INTEGRATION (Phase 6)** decision with binding operational guardrails.

---

## 4. Decision Outcome

**Chosen Option:** **Option C (Unified Multi-Cohort Validation with Preserved Negative Findings and Controlled Shadow-Mode Promotion)**.

### Architectural Decisions Codified (Decision D-030)

1. **Phase 5 Closure (Gate G6 Passed):**
   - Phase 5 (Modeling and Clinical ML Governance) is officially declared **CLOSED AND APPROVED**.
   - Champion Model: Parsimonious CatBoost (`TRIAL_01`: depth 3, 75 trees, learning rate 0.03, L2 reg 3.0) with Temperature Scaling ($T = 0.849$).
   - Performance Baseline: Locked Holdout Test AUROC **$0.9567$**, Brier Score **$0.0748$** ($\le 0.12$), ECE **$0.0245$** ($\le 0.05$).

2. **Acceptance Gate Strict Adherence:**
   - Internal test set flagged as `is_external_validation_claim: false`.
   - Cross-domain acute inpatient benchmark (UCI 130) evaluated: $\text{AUROC} = 0.5176$, $\text{Brier} = 0.4151$, $\text{ECE} = 0.3820$. This negative finding is explicitly published in `V2-P35_EXTERNAL_VALIDATION_AND_RESEARCH_REPORT.md` and the Model Card.

3. **Temporal & Multi-Site Stability:**
   - Temporal Prospective Transfer: Early AUROC $0.9738$ vs Late AUROC $0.9661$ ($\Delta\text{AUROC} = 0.0077 \le 0.05$ **PASS**).
   - Multi-Site Clinics: Metro Tertiary ($0.9692$), Tier-2 Regional ($0.9374$), Semi-Urban Community ($0.9696$).

4. **Clinician Alert Burden Certified:**
   - Red Warning Tier ($\ge 0.75$): False alert rate is **$2.40$ per 100 consultations** ($\text{PPV} = 95.7\%$), strictly passing the clinical ceiling of $\le 5.0$ / 100.
   - Amber Warning Tier ($0.10$): $\text{NPV} = 91.8\%$ ($\ge 90.0\%$), successfully reassuring low-risk patients.

5. **Mandatory Operational Conditions for Phase 6:**
   - Inference gated in asynchronous **Shadow Mode** (`V2-P43`).
   - Permanent Non-Device CDS watermark (`is_diagnostic: false`) on all payloads.
   - Minimum Data Sufficiency interception (`BR-CDS-003`) active.
   - Weekly Population Stability Index (PSI) drift monitoring with automatic quarantine at $\text{PSI} \ge 0.25$.
   - Explicit prohibition against autonomous drug titration or closed-loop dosing.

---

## 5. Consequences

### Positive Consequences
- Phase 5 closes with complete scientific and regulatory integrity: zero false external validation claims and full disclosure of negative findings.
- Clinicians are protected from alert fatigue (only 2.4 false alarms per 100 consults).
- Full auditability via complete reproducibility bundle (`configs/models/MODEL_REPRODUCIBILITY_BUNDLE_V2.json`).
- Clear boundary specifications ensure the software is never misused in acute hospital wards or ICUs.

### Negative Consequences / Trade-offs
- Model remains constrained strictly to outpatient clinical workflows.
- Real-world clinical external validation in Indian outpatient facilities requires prospective observational field data collection during Phase 6 shadow deployment.
