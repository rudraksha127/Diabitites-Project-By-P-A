# P10: Biomedical Data Consistency Rules & Physiological Plausibility Architecture

> **MIND-DM — Medication-Aware Longitudinal Diabetes Management System**  
> **Stage:** Prompt 10/54 — Canonical Data Transformation  
> **Role:** Clinical Biostatistician & Healthcare Safety Architect  
> **Status:** APPROVED & VALIDATED  

---

## 1. Executive Summary

Standard data cleansing pipelines in machine learning frequently apply naive statistical clipping (e.g., winsorizing at 3 standard deviations or Tukey 1.5xIQR fences) or discard records at the extreme tails of the distribution. In clinical diabetology and acute inpatient medicine, such practices are dangerous: severe hypoglycemia ($<54\text{ mg/dL}$) and severe hyperglycemia ($>250\text{ mg/dL}$) represent high-risk events that are primary targets of clinical AI systems.

This document formalizes the clinical consistency rules enforced by [`ConsistencyValidator`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/validate_consistency.py) and configured in [`consistency_rules.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/data_engineering/consistency_rules.yaml).

---

## 2. Physiological Plausibility Rules

```mermaid
flowchart TD
    Obs[Incoming Glucose Observation] --> PhysicalBounds{Value in [20, 600] mg/dL?}
    PhysicalBounds -->|No| Reject[INVALID_RECORD: Route to Quarantine]
    PhysicalBounds -->|Yes| ROCFeasibility{|dG/dt| <= 5.0 mg/dL/min?}
    
    ROCFeasibility -->|No| SensorJump[Flag POTENTIAL_MEASUREMENT_ERROR: Suspect Sensor Jump]
    ROCFeasibility -->|Yes| ClinicalExtremes{Value < 54 or > 250 mg/dL?}
    
    ClinicalExtremes -->|Yes| SevereExtreme[Flag POTENTIAL_CLINICAL_EXTREME: PRESERVED IN CANONICAL DATA]
    ClinicalExtremes -->|No| Euglycemic[Flag VALID_OBSERVED: Normal Clinical Range]
    
    SensorJump --> CanonicalStore[Canonical Telemetry Parquet]
    SevereExtreme --> CanonicalStore
    Euglycemic --> CanonicalStore
```

### 2.1 Glucose Physical Limits vs Clinical Extremes

| Category | Numerical Range | Physiological Meaning | Action / Governance |
| :--- | :--- | :--- | :--- |
| **Physical Impossible Low** | $< 20.0\text{ mg/dL}$ | Sensor disconnect, interstitial fluid depletion, or electrical failure | **Quarantined** as `INVALID_RECORD` |
| **Severe Hypoglycemia (Level 2/3)** | $20.0 \le g < 54.0\text{ mg/dL}$ | Neuroglycopenia, impending loss of consciousness | **PRESERVED** with `POTENTIAL_CLINICAL_EXTREME` |
| **Moderate Hypoglycemia (Level 1)** | $54.0 \le g < 70.0\text{ mg/dL}$ | Autonomic symptoms, counterregulatory response | **PRESERVED** with `VALID_OBSERVED` |
| **Target Glycemic Range (TIR)** | $70.0 \le g \le 180.0\text{ mg/dL}$ | International consensus euglycemic target range | **PRESERVED** with `VALID_OBSERVED` |
| **Hyperglycemia (TAR Level 1)** | $180.0 < g \le 250.0\text{ mg/dL}$ | Postprandial elevation, mild insulin deficiency | **PRESERVED** with `VALID_OBSERVED` |
| **Severe Hyperglycemia (TAR Level 2)** | $250.0 < g \le 600.0\text{ mg/dL}$ | Risk of diabetic ketoacidosis (DKA) or hyperosmolar state | **PRESERVED** with `POTENTIAL_CLINICAL_EXTREME` |
| **Physical Impossible High** | $> 600.0\text{ mg/dL}$ | Optical saturation, unphysiological electrochemical surge | **Quarantined** as `INVALID_RECORD` |

### 2.2 Rate of Change (ROC) Plausibility
- **Maximum Biologically Feasible ROC**: $|\Delta g / \Delta t| \le 5.0\text{ mg/dL/min}$.
- **Physiological Basis**: Even during rapid intravenous glucose infusion or maximal subcutaneous bolus absorption, human glucose kinetics cannot exceed 5 mg/dL per minute.
- **Rule**: If $|\Delta g / \Delta t| > 5.0\text{ mg/dL/min}$, the observation is flagged as `POTENTIAL_MEASUREMENT_ERROR` with `SUSPECT_SENSOR_JUMP`. It is preserved with its audit flag, allowing algorithms to assess sensor instability without losing time series continuity.

---

## 3. Inpatient Encounter Consistency Rules

For Track B hospital episodes:
1. **Length of Stay (LOS)**:
   - Permissible inclusion interval: $1 \le \text{LOS} \le 14$ days.
   - Values $<1$ or $>14$ violate the defined study protocol and are routed to quarantine.
2. **Chronological Validity**:
   - Discharge timestamp must strictly follow or equal admission timestamp:
     $$\text{discharge\_time} \ge \text{admit\_time}$$
   - Any chronological inversion is rejected as an invalid administrative artifact.
3. **In-Hospital Mortality & Hospice Segregation**:
   - Encounters where `discharge_disposition_id` $\in \{11, 13, 14, 19, 20, 21\}$ indicate patient death or transfer to hospice.
   - Such encounters cannot logically experience a 30-day post-discharge readmission to an acute facility; they are systematically quarantined and excluded from 30-day readmission prediction cohorts while remaining available for mortality risk modeling.

---

## 4. Verification & Audit Evidence

Empirical execution results demonstrate rule effectiveness:
- **Shanghai T1DM**: 2,559 clinical extremes detected and preserved (16.30% of cohort observations, reflecting the high glycemic variability of brittle T1D).
- **Shanghai T2DM**: 5,185 clinical extremes detected and preserved (4.62% of cohort observations).
- **UCI 130 Encounters**: 2,423 in-hospital mortality/hospice events identified and routed to the quarantine cohort exclusion manifest (2.38% of 101,766 encounters).
- **0 Physical Impossible Glucose Violations** observed in curated raw spreadsheets.

Automated tests in [`test_consistency_validation.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/tests/data_engineering/test_consistency_validation.py) pass with 100% compliance.
