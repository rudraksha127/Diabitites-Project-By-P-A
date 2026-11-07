# MIND-DM: Clinical & Statistical Label Adjudication Protocol (V2-P22)

**Standard:** Biostatistical Integrity Protocol & Clinical Machine Learning Governance  
**Auditor:** Autonomous Clinical ML Governance Agent  
**Version:** 1.0 (Frozen)  

---

## 1. Five-State Label Taxonomy

To prevent data contamination, epidemiological bias, and false certainty, MIND-DM enforces a 5-state categorical label hierarchy:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        FIVE-STATE LABEL TAXONOMY                       │
├────────────────────────────────────────────────────────────────────────┤
│ 1. VALID_POSITIVE (Y = 1): Event explicitly documented within horizon. │
│ 2. VALID_NEGATIVE (Y = 0): Unbroken observation through entire horizon │
│    with verified absence of event.                                     │
│ 3. CENSORED: Observation terminates before horizon end without event.  │
│ 4. INSUFFICIENT_OBSERVATION: Telemetry gap > 33% or missing baseline. │
│ 5. UNKNOWN: Irreconcilable conflict or corrupted telemetry.            │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Mandatory Acceptance Invariants

### 2.1 Acceptance Invariant 1: No Absence-of-Record Equals Negative
- **Biostatistical Flaw in Naive EHR Models:** Conventional machine learning pipelines frequently make the naive closed-world assumption: if an event (e.g. readmission, hypoglycemia, or deterioration) is not documented in the electronic health record, it is assumed not to have occurred ($Y=0$).
- **Epidemiological Distortion:** In real-world outpatient and ambulatory care, absence of a documented event often reflects loss to follow-up, transfer to an external unlinked health system, or sensor detachment. Coercing these unobserved episodes into true negative labels severely inflates model specificity, deflates calibrated risk, and suppresses alerts for high-risk lost patients.
- **Protocol Rule:**
  - If a patient or sensor record terminates at $t_{\text{end}} < T_{\text{index}} + H$ and no positive event was recorded, the label state is **strictly marked as `CENSORED`**.
  - A label may only be set to `VALID_NEGATIVE` ($Y=0$) if confirmed longitudinal observation continues through the full forecast horizon $T_{\text{index}} + H$.
  - In training supervised binary classifiers (logistic, boosted trees, neural networks), `CENSORED` records without an observed event are excluded from the binary training set or modeled via survival analysis (Cox / random survival forests) where censoring is mathematically handled.

### 2.2 Acceptance Invariant 2: Prohibition of Medication Escalation Proxies
- **Clinical Flaw in Naive Proxies:** In some retrospective ML literature, researchers use initiation of insulin, addition of a sulfonylurea, or upward dose titration as a proxy label for "disease deterioration" or "clinical failure".
- **Clinical Reality:** In outpatient diabetes care, guideline-directed medical therapy (e.g. ICMR 2022, ADA 2026) recommends proactive, early intensification of therapy to achieve glycemic targets. Escalating metformin from $500\text{ mg}$ to $1000\text{ mg}$ or introducing basal insulin often represents **excellent clinical adherence and diligent proactive care**, not clinical deterioration.
- **Protocol Rule:**
  - Medication changes, additions, or titrations must **NEVER** serve as autonomous outcome labels.
  - Clinical outcomes must be anchored strictly in objective physiological or verified clinical endpoints:
    1. Direct laboratory measurements ($\text{HbA1c} \ge 8.0\%$, fasting plasma glucose $\ge 130\text{ mg/dL}$).
    2. Direct ambulatory sensor telemetry ($\text{TBR} < 70\text{ mg/dL}$, $\text{TAR} > 180\text{ mg/dL}$).
    3. Direct acute utilization events (unplanned hospital readmission, emergency department visit for hypoglycemia).

---

## 3. Conflict Resolution & Discordant Repeated Measures

When multiple clinical measurements occur within the outcome window, the following deterministic rules apply:

### 3.1 Multiple Laboratory HbA1c Tests Within 14 Days
- If a patient has multiple HbA1c measurements within a 14-day window:
  - Check lab certification: certified lab method (NGSP/DCCT HPLC) takes precedence over point-of-care fingerstick assays.
  - If identical method: compute the arithmetic mean of valid tests.
  - If discrepancy $> 1.0\%$ without acute hemorrhage or transfusion: flag for clinician review (`AnomalyReviewQueue`).

### 3.2 Discordant Capillary Fingerstick vs Interstitial CGM
- CGM telemetry reflects interstitial glucose, which lags capillary blood glucose by 5–15 minutes due to physiological diffusion dynamics.
- Capillary fingerstick taken during rapid glycemic change ($\ge 2\text{ mg/dL/min}$) is compared against CGM with a 10-minute lag offset.
- Both values are preserved in the dual lab schema without overwriting either source.

### 3.3 Sensor Compression Dips (PISA)
- Suspected nocturnal sensor compression dips (rapid transient drop $\ge 2.0\text{ mg/dL/min}$ between 23:00 and 06:00 followed by immediate rebound without carbohydrate intake) are flagged as `PISA_CANDIDATE`.
- A nocturnal reading $< 70\text{ mg/dL}$ that fulfills the PISA criteria is flagged for clinician adjudication before triggering an alert in retrospective audits.

---

## 4. Clinician Review Queue Integration

Borderline samples and conflicting trajectories are routed to the auditable `AnomalyReviewQueue`:
1. **Queue Trigger:** Conflicting diagnostic codes vs lab values, PISA candidate nocturnal dips, or extreme values exceeding biological physiological plausibility.
2. **Review Options:**
   - `APPROVE_LABEL_AS_TRUE_EVENT`: Clinician confirms true biological event.
   - `MARK_AS_ARTIFACT_CENSORED`: Sensor compression or laboratory sample lysis confirmed; excluded from training.
   - `REQUEST_REPEAT_CONFIRMATORY_LAB`: Flagged for clinical follow-up.
3. **Audit Trail:** Every clinician adjudication logs the clinician ID, timestamp, and clinical rationale into the immutable audit ledger.
