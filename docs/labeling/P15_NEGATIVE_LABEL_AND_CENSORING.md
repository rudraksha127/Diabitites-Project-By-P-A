# MIND-DM — Prompt 15: Negative Label Integrity, Censoring & Competing Risks

## 1. The False Negative Contamination Pitfall

In clinical predictive modeling, an erroneous assumption frequently compromises label generation:

> **"If no event was recorded in the database, the patient did not experience the event."**

In real-world observational data, an absence of recorded events frequently stems from:
1. **Sensor Detachment / Disconnection**: CGM sensor pulled off, expired, or failed before the target horizon.
2. **Loss to Follow-up**: Patient moved, sought emergency care at an out-of-network hospital, or discontinued monitoring.
3. **Competing Events**: In-hospital death or discharge to hospice, permanently terminating the risk period.

Treating missing, censored, or unobserved periods as "no event" creates pervasive **false negative contamination**, depressing model calibration, underestimating baseline risk, and compromising clinical safety.

---

## 2. Formal 5-State Label Status Architecture

Implemented in [`LabelStatus`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/labeling/task_contract.py):

```mermaid
stateDiagram-v2
    [*] --> ProspectiveAssessment
    
    ProspectiveAssessment --> VALID_POSITIVE: Event Occurred (Breached Threshold)
    ProspectiveAssessment --> FollowUpCheck: No Event Observed
    
    FollowUpCheck --> CENSORED: Observation Terminated Early (t_max < t_horizon)
    FollowUpCheck --> CoverageCheck: Full Horizon Monitored (t_max >= t_horizon)
    
    CoverageCheck --> INSUFFICIENT_OBSERVATION: Observation Gap > Threshold (Coverage < 67%)
    CoverageCheck --> VALID_NEGATIVE: Sufficient Active Surveillance (Coverage >= 67%)
```

### Classification Definitions:
1. **`VALID_POSITIVE`**: The prespecified clinical event (e.g. glucose $< 70$ mg/dL, 30-day readmission) was positively observed within the evaluation window. Early sensor detachment following a verified event does not invalidate the positive status.
2. **`VALID_NEGATIVE`**: Continuous observation coverage satisfied minimum completeness thresholds ($\ge 67\%$ for CGM events; 30 full days for hospital readmissions), and **zero qualifying events occurred**.
3. **`CENSORED`**: Follow-up terminated before the target horizon elapsed without event occurrence (e.g., CGM session ended at 20 min when a 60 min horizon was under evaluation).
4. **`INSUFFICIENT_OBSERVATION`**: Telemetry extended to the horizon, but excessive missingness gaps ($> 33\%$) prevented reliable determination of whether an event occurred during unobserved periods.
5. **`UNKNOWN`**: Outcome cannot be determined due to ambiguous or corrupt records.

---

## 3. Mandatory Negative Label Invariant

Automated verification in [`NegativeLabelValidator.audit_label_dataframe`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/labeling/negative_label_validation.py):

$$\forall i, \quad \text{Status}(i) \in \{\text{CENSORED}, \text{INSUFFICIENT\_OBSERVATION}, \text{UNKNOWN}\} \implies Y(i) = \text{NaN}$$

A model loss function must never penalize a prediction against an unobserved or censored negative label.

---

## 4. Inpatient Competing Risks Policy (Track B)

In 30-day hospital readmission risk modeling (Task B4):
- **Competing Event**: In-hospital mortality or discharge to hospice (Discharge Disposition codes `11`, `13`, `14`, `19`, `20`, `21`).
- **Policy**: Patients who expire in the hospital or enter hospice care cannot experience an unplanned 30-day post-discharge readmission.
- **Handling**: These encounters are explicitly classified as `CENSORED` ($Y = \text{NaN}$) and excluded from the binary readmission evaluation cohort to prevent survivorship distortion.
