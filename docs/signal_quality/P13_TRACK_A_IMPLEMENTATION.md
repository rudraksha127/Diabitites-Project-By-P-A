# P13: Track A Signal Quality Implementation & Dataset Capability Report
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Senior Biomedical Data Engineer & Clinical Research Specialist*

---

## 1. Track A Implementation Overview

Track A focuses on high-frequency continuous biosignals from subcutaneous Continuous Glucose Monitoring (CGM) systems. The signal quality engine was deployed across our authorized, canonical cohorts (Shanghai T1DM and Shanghai T2DM), and evaluated against the technical capabilities of registered candidate cohorts.

---

## 2. Dataset Capability & Detector Feasibility Matrix

| Dataset | Sensor System | Cadence | Paired SMBG Available? | Actigraphy / Pressure? | Supported Detectors | Unsupported / Deferred |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Shanghai T1DM** | Abbott FreeStyle Libre | 15.0 min | Intermittent fingerstick | **None** | ROC, Hampel, Residual, Plateau, Discontinuity, Suspected PISA | Confirmed PISA (no pressure labels), Deconvolution |
| **Shanghai T2DM** | Abbott FreeStyle Libre | 15.0 min | Intermittent fingerstick | **None** | ROC, Hampel, Residual, Plateau, Discontinuity, Suspected PISA | Confirmed PISA (no pressure labels), Deconvolution |
| **DiaTrend** *(Candidate)* | Dexcom G6 / Medtronic | 5.0 min | Yes (in-clinic) | Sleep logs | All Track A detectors; High temporal resolution | Direct pressure sensor (lacking) |
| **Glucose-ML** *(Candidate)* | Abbott / Dexcom | 5.0 / 15.0 min | Variable | **None** | All Track A detectors | Direct pressure sensor (lacking) |
| **HUPA-UCM** *(Candidate)* | Medtronic Guardian | 5.0 min | Calibrated daily | Accelerometer (subset) | All Track A detectors + Calibration Jump detector | Direct pressure sensor (lacking) |

---

## 3. Empirical Findings in Canonical Cohorts

### 3.1. Shanghai T1DM (12 Patients, 15,695 Observations)
- **High-Confidence Observations:** $79.2\%$ of records exhibited continuous, stable glycemic trajectories within normal physiological velocity limits.
- **Acceptable Signals:** $19.0\%$ occurred during rapid postprandial glycemic excursions ($2.0 < \text{ROC} \le 3.5\text{ mg/dL/min}$) or mild sensor compression.
- **Review Recommended:** $1.4\%$ of observations (e.g. genuine hypoglycemic events $< 70\text{ mg/dL}$ or severe hyperglycemic spikes $> 250\text{ mg/dL}$).
- **Suspected Artefacts:** $0.3\%$ of records were isolated single-step spikes/drops or nocturnal compression candidates (`SUSPECTED_PISA`).
- **Clinical Extreme Preservation:** **100.0%** of all 5 hypoglycemic observations and 107 severe hyperglycemic observations in sample patient `2021` were verified and preserved intact.

### 3.2. Shanghai T2DM (100 Patients, 112,287 Observations)
- **Signal Characteristics:** T2DM cohort exhibited lower glycemic volatility compared to T1DM, with longer continuous nocturnal euglycemic segments.
- **Plateau Detection:** 11 instances of sustained euglycemic plateaus were detected and verified as natural metabolic stability rather than ADC freeze.
- **Sensor Drift:** Monotonic baseline downward drift was observed in 2 patients towards the end of their 14-day wear session (days 12–14), consistent with known enzymatic biofouling on the Abbott FreeStyle Libre sensor.

---

## 4. Derived Artifact Deliverable

The signal quality intelligence outputs are stored separately from canonical data in:
[`data/signal_quality/signal_quality_summary.json`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/data/signal_quality/signal_quality_summary.json).
Raw canonical parquet files in `data/canonical/track_a/` remain completely untouched.
