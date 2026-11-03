# P13: Standardized Biomedical Artefact Taxonomy
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*CGM Research Specialist & Healthcare AI Research Engineer*

---

## 1. Classification Overview

To establish auditable clarity, all detected signal phenomena in MIND-DM are classified into one of 11 formal categories. This taxonomy explicitly differentiates non-physiological sensor failures from genuine biological dynamics.

```mermaid
flowchart TD
    A["Signal Anomaly / Pattern Screener"] --> B{"Is Mechanism Physiological?"}
    
    B -- "Yes (Biological Origin)" --> C["PHYSIOLOGICAL PHENOMENA"]
    C --> C1["Category I: Physiological Rapid Change<br/>(Meal, insulin bolus, vigorous exercise)"]
    C --> C2["Category J: Physiological / Sensor Lag<br/>(Blood-to-interstitial glucose transport)"]
    
    B -- "No / Technical Perturbation" --> D["SENSOR & MEASUREMENT ARTEFACTS"]
    D --> D1["Category A: Potential Random Noise"]
    D --> D2["Category B: Isolated Spike (+Excursion)"]
    D --> D3["Category C: Isolated Drop (-Excursion)"]
    D --> D4["Category D: Pressure-Induced Attenuation (PISA)"]
    D --> D5["Category E: Plateau / Stuck Signal"]
    D --> D6["Category F: Sensor Baseline Drift"]
    D --> D7["Category G: Structural Discontinuity"]
    D --> D8["Category H: Sensor Session Transition"]
    D --> D9["Category K: Unknown Anomaly"]
```

---

## 2. Category Specifications

### Category A: Potential Random Noise
- **Definition:** High-frequency, low-amplitude stochastic fluctuations around a physiological trend line.
- **Physical Mechanism:** Electrochemical shot noise at the working electrode, minor interstitial micro-current fluctuations, or analog-to-digital quantization jitter.
- **Detection Criteria:** Hampel robust z-score $2.5 \le z < 3.5$ with absolute deviation $< 20\text{ mg/dL}$.
- **Clinical Safety:** Informational; does not warrant intervention or value replacement.

### Category B: Isolated Spike
- **Definition:** An abrupt positive glucose excursion spanning a single observation that differs markedly from both preceding and succeeding values.
- **Physical Mechanism:** Electrostatic discharge, temporary reference electrode impedance glitch, or micro-motion artifact.
- **Detection Criteria:** Positive rate of change $\text{ROC}_i \ge +3.5\text{ mg/dL/min}$ followed immediately by negative rate of change $\text{ROC}_{i+1} \le -2.5\text{ mg/dL/min}$.
- **Clinical Safety:** Flagged as candidate artefact; raw reading preserved. Does not trigger false hyperglycemic insulin over-delivery in closed-loop simulations.

### Category C: Isolated Drop
- **Definition:** An abrupt negative glucose excursion spanning a single observation that immediately rebounds.
- **Physical Mechanism:** Brief transient micro-compression or temporary loss of electrochemical contact.
- **Detection Criteria:** Negative rate of change $\text{ROC}_i \le -3.5\text{ mg/dL/min}$ followed immediately by positive rebound $\text{ROC}_{i+1} \ge +2.5\text{ mg/dL/min}$.
- **Clinical Safety:** **CRITICAL SAFETY RULE:** If the drop reaches hypoglycemia ($< 70\text{ mg/dL}$), it is flagged for review but the hypoglycemia alert is **never suppressed**.

### Category D: Pressure-Induced Sensor Attenuation (PISA)
- **Definition:** A pronounced downward sensor-reported glucose trajectory characterized by an abrupt decline, a multi-step attenuated nadir (15–180 minutes), and a rapid rebound recovery upon pressure release.
- **Physical Mechanism:** Mechanical compression (frequently body weight during nocturnal sleep) reduces local microvascular capillary perfusion in the subcutaneous adipose tissue surrounding the sensor filament, causing localized glucose depletion.
- **Detection Criteria:** Drop rate $\le -2.0\text{ mg/dL/min}$, drop magnitude $\ge 30\text{ mg/dL}$, duration $15 - 180\text{ min}$, rebound rate $\ge 1.5\text{ mg/dL/min}$, and recovery ratio $\ge 70\%$.
- **Validation Mandate:** Must be tagged `SUSPECTED_PISA` (never `CONFIRMED_PISA` without physical accelerometer or pressure sensor telemetry).
- **Clinical Safety:** Suspected PISA must **never** suppress an urgent low-glucose alarm.

### Category E: Plateau / Stuck Signal
- **Definition:** Prolonged sequence of identical or near-zero variance observations.
- **Physical Mechanism:** Analog-to-digital converter (ADC) register freeze, sensor saturation at upper measurement ceiling (e.g. 400.0 or 500.0 mg/dL), or lower detection limit clipping (40.0 mg/dL).
- **Detection Criteria:** $\ge 5$ consecutive identical readings spanning $\ge 60\text{ minutes}$.
- **Critical Physiological Distinction:** Legitimate stable euglycemia (80–120 mg/dL during fasting) is differentiated by assessing floating-point precision and context; euglycemic plateaus are marked `REVIEW_RECOMMENDED`, while extreme saturation plateaus are marked `UNCONFIRMED_SENSOR_ISSUE`.

### Category F: Sensor Baseline Drift
- **Definition:** Gradual, monotonic baseline shift across multi-day continuous wear.
- **Physical Mechanism:** Biofouling, fibrous tissue encapsulation of the sensor cannula, or progressive loss of glucose oxidase enzyme activity.
- **Detection Criteria:** Linear daily median slope $|s| \ge 25.0\text{ mg/dL/day}$ over $\ge 48\text{ hours}$.
- **Clinical Safety:** Population-level trends must not be conflated with sensor drift without paired reference calibrations.

### Category G: Signal Discontinuity
- **Definition:** Abrupt structural level shift or step change unsupported by prior physiological velocity.
- **Physical Mechanism:** User calibration input shock (in older fingerstick-calibrated sensors), mechanical displacement of cannula, or firmware recalibration.
- **Detection Criteria:** Pooled two-block mean shift ratio $\ge 3.0$ with absolute step $\ge 35.0\text{ mg/dL}$.

### Category H: Sensor Session Transition
- **Definition:** Perturbation or erratic variance coinciding with sensor insertion, warm-up, or replacement.
- **Physical Mechanism:** Initial tissue trauma, localized inflammatory response, and electrochemical stabilization during the first 12–24 hours post-insertion.
- **Detection Criteria:** Observations occurring within the initial 12 hours of a newly detected session ID.

### Category I: Physiological Rapid Change (NOT an Artefact)
- **Definition:** Genuine rapid biological glucose excursions.
- **Physical Mechanism:** Rapid enteral absorption of high-glycemic carbohydrates, intravenous dextrose, rapid-acting insulin bolus administration, or intense anaerobic counter-regulatory adrenaline surges.
- **Detection Criteria:** Sustained high rate of change ($|ROC| \ge 2.5\text{ mg/dL/min}$) spanning multiple consecutive steps without single-step reversal.
- **Validation Status:** `REJECTED_AS_PHYSIOLOGICAL`. Protected as authentic clinical events.

### Category J: Physiological / Sensor Lag
- **Definition:** Intrinsic temporal offset between intravenous blood glucose and subcutaneous interstitial fluid glucose.
- **Physical Mechanism:** Endothelial permeability and spatial diffusion delay across the microvascular membrane into the interstitial compartment ($4 - 10\text{ minutes}$), plus sensor electrochemical response time and internal moving-average filtering ($2 - 4\text{ minutes}$).
- **Handling:** Maintained as explicit metadata; never corrected with arbitrary time shifts in P13.

### Category K: Unknown Anomaly
- **Definition:** Unclassified statistical outlier or multi-source EHR contradiction.
- **Handling:** Flagged for clinical investigation with confidence score and supporting metrics.
