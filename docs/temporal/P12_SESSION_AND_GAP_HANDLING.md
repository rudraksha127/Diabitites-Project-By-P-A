# P12: Session Segmentation & Gap Handling Protocol
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Principal Biomedical Data Architect & Clinical Informatics Specialist*

---

## 1. Monitoring Sessions: Conceptual Definition

Longitudinal biomedical signals cannot be modeled as an unbroken, infinite time series. Real-world patients wear wearable sensors intermittently, experience sensor expirations, and interact with health systems episodically.

A **Continuous Monitoring Session** ($\mathcal{S}$) is defined as a maximal contiguous subsequence of clinical observations belonging to a single patient satisfying two criteria:
1. **Contiguity Criterion:** No internal elapsed time gap exceeds the physiological continuity threshold $\tau_{\text{gap}}$:
   $$\forall i \in \{1, \dots, |\mathcal{S}|-1\}, \quad (t_{i} - t_{i-1}) < \tau_{\text{gap}}$$
2. **Lifespan Criterion:** The total cumulative elapsed duration from session inception does not exceed the hardware operational lifespan $\tau_{\text{lifespan}}$:
   $$(t_{|\mathcal{S}|-1} - t_0) \le \tau_{\text{lifespan}}$$

---

## 2. Boundary Trigger Conditions

The [`SessionDetector`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/temporal/session_detection.py) implements deterministic session partitioning according to standardized clinical rules:

```mermaid
flowchart TD
    A["Incoming Clinical Event Stream (Sorted by Patient & Time)"] --> B{"Same Patient Key?"}
    B -- No --> C["TRIGGER: New Patient Boundary<br/>Reset Session Index to 00<br/>Reset Session Step Index to 0"]
    B -- Yes --> D{"Consecutive Gap >= 24.0 Hours?"}
    D -- Yes --> E["TRIGGER: Inter-Session Gap Boundary<br/>Increment Session Index<br/>Reset Session Step Index to 0"]
    D -- No --> F{"Session Duration >= 14.0 Days?"}
    F -- Yes --> G["TRIGGER: Sensor Expiration Boundary<br/>Increment Session Index<br/>Reset Session Step Index to 0"]
    F -- No --> H["WITHIN SESSION<br/>Maintain Session ID<br/>Increment Session Step Index"]
```

### 2.1. Prolonged Discontinuity Gap ($\tau_{\text{gap}} = 24.0\text{ Hours}$)
In Track A (CGM), continuous physiological feedback breaks down when an unmonitored gap exceeds 24 hours. A gap of this magnitude represents sensor removal, multi-day clinic appointment spacing, or device recharging. Attempting to bridge across a 24-hour gap with recurrent hidden state persistence or interpolation would inject invalid physiological dynamics. A new session ID (`SESS-{patient_key}-{session_idx:02d}`) is initiated.

### 2.2. Hardware Lifespan Limit ($\tau_{\text{lifespan}} = 14.0\text{ Days}$)
Subcutaneous electrochemical glucose sensors (such as Abbott FreeStyle Libre and Dexcom G6) degrade chemically and are FDA/NMPA cleared for a maximum wear duration of 14 days. Enzymatic depletion and biofouling alter sensor calibration parameters. Telemetry spanning beyond 14 continuous days without a sensor change is segmented into a new session to permit baseline recalibration.

### 2.3. Cross-Patient Boundary Isolation
Under no circumstances may sequences, hidden states, or time deltas traverse patient boundaries. The arrival of a new `patient_key` resets all temporal accumulator states, time deltas, and session indexing.

---

## 3. Within-Session vs Cross-Session Gap Taxonomy

| Gap Classification | Duration | Engine Action | Downstream Model Handling |
| :--- | :--- | :--- | :--- |
| **Micro-Drop** | $15 < \Delta t \le 30\text{ min}$ | Single-step delta $\Delta t$, observation mask $M=0$ | Handled via continuous time-decay (GRU-D, ODE) |
| **Calibration / Compression Gap** | $30 < \Delta t \le 120\text{ min}$ | Multi-step delta, zero imputation | Attention temporal bias $\Phi(\Delta t)$ downweights stale history |
| **Extended Intra-Session Gap** | $2 < \Delta t < 24\text{ hours}$ | Within-session delta logged, $M=0$ | Lookback window retains events if $t \ge t_0 - 24\text{h}$ |
| **Inter-Session Gap** | $\Delta t \ge 24\text{ hours}$ | **New Session Triggered** | Lookback windows cannot straddle session boundary |

---

## 4. Empirical Session Statistics in Canonical Cohorts

The empirical segmentation pipeline executed on canonical datasets produced the following session distribution:

### Track A: Shanghai T1DM (12 Patients)
- **Total Records Processed:** 15,695
- **Total Continuous Sessions Detected:** 16
- **Mean Sessions per Patient:** 1.33
- **Mean Session Duration:** $\sim 8.2$ days of continuous 15-minute telemetry.
- **Inter-Session Gaps:** 4 patients participated in two distinct monitoring rounds separated by several weeks.

### Track A: Shanghai T2DM (100 Patients)
- **Total Records Processed:** 112,287
- **Total Continuous Sessions Detected:** 109
- **Mean Sessions per Patient:** 1.09
- **Dominant Session Pattern:** 91 patients completed a single continuous monitoring session of 10–14 days duration; 9 patients exhibited a sensor replacement gap triggering a second session.

### Track B: UCI-130 Inpatient Encounters (71,518 Patients)
- **Total Encounters:** 101,766
- **Encounter Duration:** $1 \le \text{LOS} \le 14$ days.
- **Session Paradigm:** Each distinct inpatient hospitalization represents an independent episodic session bounded by hospital admission and discharge timestamps.
