# MIND-DM: Signal Quality, Artifacts & Missingness Engine (DOC-05)

**Domain:** Time-Series Signal Processing & Missing Data Invariant Engineering  
**Sensor Context:** Subcutaneous Continuous Glucose Monitors (Dexcom, FreeStyle Libre, Medtronic)  
**Artifact Focus:** Pressure-Induced Sensor Attenuation (PISA) & Physiological Fluid Lag  
**Implementation Modules:** `mind_dm.data_engineering.missingness`, `mind_dm.data.quality`  

---

## 1. Physiological Sensor Lag Modeling

Continuous Glucose Monitoring (CGM) sensors do not measure blood glucose directly; they quantify glucose oxidase enzymatic activity within the **interstitial fluid (ISF)** of the subcutaneous tissue. This physiological compartmentalization introduces an inevitable transport and diffusion delay:

$$\tau_{\text{lag}} = \tau_{\text{physio}} + \tau_{\text{sensor}} \approx 5 \text{ to } 15 \text{ minutes}$$

```mermaid
flowchart LR
    A["Capillary Blood Glucose\n(C_blood)"] -->|"Endothelial Permeability\nDiffusion Delay (5-10m)"| B["Interstitial Fluid Glucose\n(C_inter)"]
    B -->|"Enzymatic Reaction\nSensor Processing (3-5m)"| C["CGM Electric Signal\n(Measured Glucose G_t)"]
```

### Two-Compartment Pharmacokinetic Model
To compensate for sensor lag during rapid glycemic excursions (e.g., postprandial spikes or rapid drops), MIND-DM implements a continuous-time two-compartment state estimator:

$$\frac{d C_{\text{inter}}(t)}{dt} = \frac{1}{\tau} \left( C_{\text{blood}}(t) - C_{\text{inter}}(t) \right)$$

By discretizing and rearranging with an adaptive Kalman filter, the compensated blood glucose estimate $\hat{C}_{\text{blood}}(t)$ is recovered:

$$\hat{C}_{\text{blood}}(t) = G_t + \tau \cdot \left(\frac{G_t - G_{t-\Delta t}}{\Delta t}\right)$$

---

## 2. Pressure-Induced Sensor Attenuation (PISA) Engine

A pervasive challenge in ambulatory diabetes telemetry is **Pressure-Induced Sensor Attenuation (PISA)**, commonly known as a "compression low." When a patient lies on the sensor during sleep, localized mechanical pressure occludes microvascular capillary perfusion around the filament, causing a rapid, artifactual plunge in local interstitial glucose concentration.

```mermaid
stateDiagram-v2
    [*] --> TelemetryNormal
    TelemetryNormal --> PisaSuspected: Precipitous Drop (> 2.5 mg/dL/min) AND Night Hours (23:00 - 06:00)
    PisaSuspected --> PisaConfirmed: Flat Low (< 55 mg/dL) WITHOUT Prior Rapid Insulin Bolus
    PisaConfirmed --> PisaRebound: Immediate Sharp Recovery (> 3.0 mg/dL/min) Upon Pressure Relief
    PisaConfirmed --> AlertSuppression: Suppress Hypoglycemia Alarm / Flag Artifact
    PisaRebound --> TelemetryNormal: Normal Interstitial Kinetics Restored
```

### Detection Heuristic & Clinical Safeguards
1. **Slope Anomaly:** Glucose drop rate $\frac{dG}{dt} \le -2.5\text{ mg/dL/min}$ occurring between 23:00 and 06:00 without antecedent rapid-acting insulin administration within the preceding 90 minutes.
2. **Rebound Signature:** Instantaneous return to normal baseline ($\frac{dG}{dt} \ge +3.0\text{ mg/dL/min}$) within 15–30 minutes following pressure relief.
3. **Safety Action:** When PISA is detected, MIND-DM flags `pisa_detected: true`, **suppresses false hypoglycemic alarms** to prevent alert fatigue, but logs the event for clinician review.

---

## 3. Informative Missingness & Imputation Benchmark

Clinical data is rarely Missing Completely at Random (MCAR). In diabetes care, missingness is frequently **Missing Not at Random (MNAR)**:
- A patient with stable diabetes may only obtain $\text{HbA}_{1\text{c}}$ tests once a year (absence of test $\Rightarrow$ stability).
- A patient experiencing symptoms has frequent lab visits (high frequency of tests $\Rightarrow$ acute instability).

### Benchmark Matrix: Imputation vs Native Tree Routing

Experiments conducted on the held-out test partitions (`V2-P26`) evaluated four imputation paradigms:

| Method | Imputation Type | Mechanism | Inpatient Readmission AUROC | Hypo Alert AUROC | Variance Preservation | Computational Cost |
|:---|:---|:---|:---:|:---:|:---:|:---:|
| **Mean / Median Fill** | Global Static | Replaces NaNs with feature mean | 0.694 | 0.741 | Destroys variance ($\downarrow 32\%$) | Low ($< 0.1\text{s}$) |
| **Last Observation (LOCF)**| Temporal Carry | Forwards last recorded value | 0.701 | 0.762 | Induces false stagnation | Low ($< 0.1\text{s}$) |
| **MICE (Multivariate)** | Chained Equations | Iterative linear regressions | 0.708 | 0.774 | Preserves covariance | High ($14.2\text{s}$) |
| **Native NaN Routing** | Tree Branching | Assigns NaNs to optimal split gain | **0.712** | **0.798** | **Zero distortion (Optimal)** | **Zero overhead** |

**Clinical Takeaway:** Native NaN routing in gradient boosted trees significantly outperforms mathematical imputation because it preserves the **informative clinical signal** inherent in the clinician's decision to order or omit a diagnostic test.

---

## 4. Irregular Time Deltas: GRU-D Exponential Decay

For continuous neural architectures (recurrent models), time gaps between hospital visits or sensor drops are represented using continuous time decay (Che et al., 2018):

$$\gamma_t = \exp\left( - \max(0, W_\gamma \Delta t + b_\gamma) \right), \quad \gamma_t \in (0, 1]$$

$$\hat{x}_t = m_t x_t + (1 - m_t) \left( \gamma_t x_{t'} + (1 - \gamma_t) \tilde{x} \right)$$

Where:
- $m_t \in \{0, 1\}$ is the missingness indicator mask.
- $x_{t'}$ is the last historically observed value.
- $\tilde{x}$ is the empirical population median.
- $\gamma_t$ decays toward the population baseline as elapsed time $\Delta t \to \infty$.

---

## 5. Safe Abstention Policy: Data Quality Index (DQI)

To prevent models from emitting dangerous hallucinations when clinical data is insufficient, MIND-DM computes a composite **Data Quality Index (DQI)** prior to inference:

$$\text{DQI} = 0.40 \cdot \left(\frac{N_{\text{valid}}}{N_{\text{expected}}}\right) + 0.35 \cdot (1 - \text{NoiseRatio}) + 0.25 \cdot \exp\left(-\frac{\Delta t_{\text{last}}}{24\text{ hours}}\right)$$

```mermaid
flowchart TD
    DQI{"Calculated DQI"}
    DQI -->|">= 0.80"| A["High Quality: Proceed with Full AI Inference & Risk Projection"]
    DQI -->|"0.60 to 0.79"| B["Moderate Quality: Proceed with Widened Conformal Bounds & Warning Flag"]
    DQI -->|"< 0.60"| C["Insufficient Quality: Trigger Safe Abstention (Status: ABSTAIN)"]
    C --> D["Display Clinician Notification: Data Insufficient for Risk Projection"]
```

When $\text{DQI} < 0.60$, the system asserts `status: ABSTAIN`, refusing to emit a risk score and prompting the clinician to acquire fresh clinical measurements.
