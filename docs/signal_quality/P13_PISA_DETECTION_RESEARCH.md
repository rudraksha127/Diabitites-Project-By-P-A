# P13: Pressure-Induced Sensor Attenuation (PISA) Research & Detection Feasibility
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*CGM Research Specialist & Principal Biomedical Signal Processing Scientist*

---

## 1. Clinical Context & Pathophysiological Mechanism

**Pressure-Induced Sensor Attenuation (PISA)**—frequently termed "compression artefact" or "compression dip"—is one of the most clinically hazardous phenomena in continuous glucose monitoring. 

### Pathophysiological Mechanism
When a patient sleeps on top of a subcutaneously inserted sensor filament (or exerts localized pressure with tight clothing):
1. External mechanical pressure exceeds local subcutaneous capillary perfusion pressure ($\sim 25-30\text{ mmHg}$).
2. Local capillary microcirculation collapses, drastically reducing capillary blood flow to the immediate tissue volume enclosing the sensor working electrode.
3. Glucose delivery to the local interstitial space ceases while residual glucose continues to be metabolized by local tissue cells.
4. The sensor reports an abrupt, severe decline in glucose concentration, often dropping into the critical hypoglycemia zone ($< 54\text{ mg/dL}$).
5. When the patient shifts posture and pressure is released, microvascular perfusion restores rapidly, causing glucose readings to rebound steeply to baseline.

### Clinical Hazard
- **In Open-Loop Management:** False nocturnal alarms awaken patients and caregivers, inducing "alarm fatigue" and causing patients to consume unnecessary rescue carbohydrates, resulting in severe rebound hyperglycemia.
- **In Automated Insulin Delivery (AID / Closed-Loop):** An artificial pancreas detecting a false sudden drop suspends basal insulin delivery inappropriately, leading to prolonged morning hyperglycemia and ketosis.

---

## 2. In-Depth Literature Analysis

### 2.1. Manzoni et al. (2025)
- **Citation:** Manzoni E, Idi E, Camerlingo N, Facchinetti A, Sparacino G, Del Favero S. *Regularized Denoising Method for Retrospective Detection of Pressure Induced Artifacts in Continuous Glucose Monitoring Sensors Data*. **IEEE Transactions on Biomedical Engineering**, 2025, Vol. 72, No. 7, pp. 2157–2167. DOI: `10.1109/TBME.2025.3536805`.
- **Methodology:** Formulates PISA identification as an inverse problem using a regularized non-convex optimization framework. Assumes the true glucose trajectory is smooth and models PISA as an additive negative sparse perturbation.
- **Data Requirements:** Continuous 5-minute CGM telemetry.
- **Performance:** Achieved high sensitivity for retrospective cleaning in in-silico and clinical benchmarks without needing physical pressure sensors.
- **Limitations:** Computationally intensive iterative optimization; strictly retrospective (requires future observations to solve regularized objective).

### 2.2. Idi et al. (2025)
- **Citation:** Idi E, Manzoni E, Facchinetti A, Sparacino G, Del Favero S. *Unsupervised Retrospective Detection of Pressure Induced Failures in Continuous Glucose Monitoring Sensors for T1D Management*. **IEEE Journal of Biomedical and Health Informatics**, 2025, Vol. 29, No. 2, pp. 1383–1396. DOI: `10.1109/JBHI.2024.3465893`.
- **Methodology:** Unsupervised clustering and statistical characterization of compression signatures using engineered morphological features (drop velocity, depth, duration, rebound rate).
- **Data Requirements:** 5-minute CGM streams from T1D clinical cohorts.
- **Performance:** Demonstrates effective unsupervised partitioning between true nocturnal hypoglycemia and transient compression drops.
- **Limitations:** Sensitive to multi-meal or late-night snack rebounds; retrospective windowing.

### 2.3. Lobo (2026)
- **Citation:** Lobo B. *Prospective Detection of Hypoglycemia and Near-Hypoglycemia Inducing Pressure-Induced Sensor Attenuation Onset in Continuous Glucose Monitoring Time Series*. **Journal of Diabetes Science and Technology**, 2026. DOI: `10.1177/19322968261469536`.
- **Methodology:** Two-stage prospective algorithm comprising a fast screening module triggered when sensor glucose drops below $85\text{ mg/dL}$, followed by a probability estimation module (PEM) that evaluates real-time drop kinetics.
- **Data Requirements:** Real-time 5-minute CGM streaming data.
- **Performance:** High prospective detection rate at the onset of compression dips, enabling early warning flags.
- **Limitations:** Slightly elevated false alarm rate when true fast-acting insulin boluses coincide with nocturnal drops.

---

## 3. Feasibility Analysis on MIND-DM Datasets

| Dataset | Sampling Cadence | Available Sensor Metadata | Pressure / Accelerometer Telemetry? | PISA Detection Feasibility |
| :--- | :--- | :--- | :--- | :--- |
| **Shanghai T1DM** | 15.0 minutes | Abbott FreeStyle Libre | **NO** (No actigraphy/pressure) | **Feasible as SUSPECTED_PISA** |
| **Shanghai T2DM** | 15.0 minutes | Abbott FreeStyle Libre | **NO** (No actigraphy/pressure) | **Feasible as SUSPECTED_PISA** |
| **UCI-130 EHR** | Inpatient visits | Hospital lab analyzers | N/A (Blood laboratory assays) | **Not Applicable** |

### Implementation Constraints & Nomenclature Rule
Because the Shanghai datasets lack paired tri-axial accelerometer (actigraphy) or tactile pressure sensor channels:
- All detections **MUST be designated `SUSPECTED_PISA`**.
- The designation `CONFIRMED_PISA` is strictly prohibited.
- Nominal 15-minute sampling provides 4–8 points across a typical 60–120 minute compression episode, which is sufficient for signature detection but requires robust rate normalization.

---

## 4. Mandatory Clinical Safety Invariant

$$\text{Suppression of Hypoglycemia Alarms} = \textbf{FALSE}$$

A suspected PISA detection must **NEVER** automatically suppress a clinical hypoglycemia alert or downscale an emergency notification. 

Even if a machine learning algorithm estimates a 95% probability that a drop to $48\text{ mg/dL}$ is a compression artifact, the 5% residual risk that the patient is experiencing severe, coma-inducing neuroglycopenia makes automated alarm suppression unconscionable. The system flags the interval as `SUSPECTED_PISA` with explicit confidence metadata and recommends human clinical verification.
