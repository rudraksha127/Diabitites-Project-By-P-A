# P13: Multi-Dimensional Signal Quality Representation
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Principal ML Systems Architect & Quality Verification Specialist*

---

## 1. Multi-Dimensional Quality Framework

Collapsing complex clinical and sensor dynamics into an opaque, scalar probability score destroys the evidentiary trail required for clinical auditing. The MIND-DM architecture models observation quality as an explicit vector across 10 distinct, interpretable dimensions:

$$Q(\mathbf{x}_i) = \left[ s_{\text{meas}}, \, s_{\text{temp}}, \, s_{\text{cont}}, \, s_{\text{stab}}, \, s_{\text{sess}}, \, s_{\text{src}}, \, s_{\text{time}}, \, s_{\text{art}}, \, s_{\text{ref}}, \, s_{\text{evid}} \right] \in [0.0, 1.0]^{10}$$

| Dimension | Description | Score = 1.0 Condition | Score < 0.5 Condition |
| :--- | :--- | :--- | :--- |
| **1. Measurement Consistency ($s_{\text{meas}}$)** | Physiological bounds | Glucose in $[40, 400]\text{ mg/dL}$ | $< 20$ or $> 600\text{ mg/dL}$ |
| **2. Local Temporal Consistency ($s_{\text{temp}}$)** | Glycemic velocity | $|\text{ROC}| \le 2.0\text{ mg/dL/min}$ | $|\text{ROC}| > 4.5\text{ mg/dL/min}$ |
| **3. Sampling Continuity ($s_{\text{cont}}$)** | Inter-observation cadence | $\Delta t \in [12, 18]\text{ minutes}$ | $\Delta t > 120\text{ minutes}$ |
| **4. Signal Stability ($s_{\text{stab}}$)** | Local dispersion / jitter | Local MAD $< 15\text{ mg/dL}$ | Local MAD $> 40\text{ mg/dL}$ |
| **5. Session Integrity ($s_{\text{sess}}$)** | Sensor age & warm-up | Stable window ($12\text{h} \le t \le 14\text{d}$) | Warm-up phase ($<12\text{h}$) or aging ($>14\text{d}$) |
| **6. Source-Reported Quality ($s_{\text{src}}$)** | Native hardware flags | Standard valid transmission | Hardware error packet |
| **7. Timestamp Reliability ($s_{\text{time}}$)** | Temporal sequencing | Monotonic, normalized | Chronological inversion / jump |
| **8. Artefact Suspicion ($s_{\text{art}}$)** | Detector candidate flags | No detector flags active | Suspected PISA or isolated spike/drop |
| **9. Reference Availability ($s_{\text{ref}}$)** | Paired capillary SMBG | Paired SMBG within 15 min | No paired reference available |
| **10. Evidence Sufficiency ($s_{\text{evid}}$)** | Local context adequacy | $\ge 3$ points on both sides | Boundary edge ($<2$ neighbors) |

---

## 2. Composite Score Formulation

The composite quality score $Q_{\text{comp}}$ is defined as a linear convex combination:
$$Q_{\text{comp}} = \sum_{d=1}^{10} w_d \cdot s_d, \quad \sum_{d=1}^{10} w_d = 1.0$$

### Weighting Scheme & Sensitivity Justification
- Physiological & Velocity Validity ($w_{\text{meas}} = 0.15, \, w_{\text{temp}} = 0.15$): Heaviest weight because non-physiological velocities and unviable concentrations are the primary hallmarks of sensor failure.
- Temporal & Session Stability ($w_{\text{cont}} = 0.10, \, w_{\text{stab}} = 0.10, \, w_{\text{sess}} = 0.10, \, w_{\text{time}} = 0.10$): Captures telemetry and sensor aging effects.
- Artefact Evidence ($w_{\text{art}} = 0.10$): Penalizes explicit candidate detector flags.
- Source & Evidence Context ($w_{\text{src}} = 0.10, \, w_{\text{ref}} = 0.05, \, w_{\text{evid}} = 0.05$): Captures hardware reporting and context adequacy.

**Visibility Rule:** The composite score $Q_{\text{comp}}$ is never used in isolation; all 10 component scores remain accessible in the [`ObservationQualityRecord`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/evidence_records.py).

---

## 3. Categorical Status Assignment

Each observation is mapped to an auditable categorical status:

```mermaid
flowchart TD
    A["Observation Input (x_i, t_i)"] --> B{"Suspected PISA or Spike/Drop Flag Active?"}
    B -- Yes --> C["SUSPECTED_ARTEFACT"]
    B -- No --> D{"Extreme Sensor Saturation Plateau?"}
    D -- Yes --> E["UNCONFIRMED_SENSOR_ISSUE"]
    D -- No --> F{"True Clinical Extreme (Hypo <70 or Hyper >250)?"}
    F -- Yes --> G["PROTECTED CLINICAL EVENT<br/>ACCEPTABLE_SIGNAL or REVIEW_RECOMMENDED"]
    F -- No --> H{"Composite Score >= 0.85?"}
    H -- Yes --> I["HIGH_CONFIDENCE_OBSERVATION"]
    H -- No --> J{"Composite Score >= 0.70?"}
    J -- Yes --> K["ACCEPTABLE_SIGNAL"]
    J -- No --> L{"Composite Score >= 0.50?"}
    L -- Yes --> M["REVIEW_RECOMMENDED"]
    L -- No --> N["INSUFFICIENT_EVIDENCE"]
```
