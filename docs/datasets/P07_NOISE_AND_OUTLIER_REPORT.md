# MIND-DM: Sensor Noise, Anomaly & Physiological Extremes Audit (Prompt 07)

**Document ID:** `MIND-DM-DOC-P07-006`  
**Stage:** Prompt 07 of 54 — Exploratory Data Analysis & Statistical Profiling  
**Subject:** Interstitial Sensor Noise, Rate-of-Change Feasibility, PISA Compression & Outlier Auditing  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Primary Reference:** `artifacts/profiling/data_quality_summary.json`

---

## 1. Executive Summary & Clinical Thesis

A fundamental tenet of biomedical machine learning is distinguishing between **measurement artefacts** (corrupted data to be filtered) and **physiological extremes** (genuine disease manifestations that constitute target endpoints).

In diabetes management, extreme values—such as a sudden drop to 42 mg/dL or a surge to 380 mg/dL—frequently trigger standard statistical outlier detectors (e.g. Tukey 1.5×IQR fences or Z-scores > 3.0). Deleting or clipping these values destroys the clinical utility of the model, rendering it blind to life-threatening hypoglycemia or diabetic ketoacidosis.

This audit:
1. Formulates physiological rate-of-change (ROC) boundaries.
2. Identifies statistical fences vs genuine clinical extremes.
3. Characterizes Pressure-Induced Sensor Attenuation (PISA) artefacts.
4. Enforces a strict **Zero-Deletion Policy** for physiological extremes in Prompt 08.

---

## 2. Physiological Rate-of-Change (ROC) Boundaries

Subcutaneous interstitial glucose kinetics are constrained by human vascular diffusion, capillary permeability, and cellular uptake:
- **Maximum Physiological Rise Rate**: After large carbohydrate ingestion or intravenous dextrose, maximum endogenous glucose rate-of-change rarely exceeds **+3.0 to +4.0 mg/dL/min** (+45 to +60 mg/dL per 15-minute epoch).
- **Maximum Physiological Fall Rate**: Under intravenous or rapid-acting bolus insulin, maximum rate of fall rarely exceeds **-3.0 to -5.0 mg/dL/min** (-45 to -75 mg/dL per 15-minute epoch).
- **Physical Sensor Limits**: Delta values exceeding **|ΔG| > 5.0 mg/dL/min** (|ΔG| > 75 mg/dL per 15 minutes) represent non-physiological sensor movement, electro-chemical noise, or compression rebound.

### Rate-of-Change Audit in Acquired Cohorts

Across all 127,982 consecutive 15-minute intervals:

| Rate-of-Change Category | Delta Range per 15-min Epoch | Equivalent mg/dL/min | Total Observations | Percentage (%) | Interpretation |
|---|---|---|---|---|---|
| **Stable / Flat** | -15 to +15 mg/dL | -1.0 to +1.0 | 108,145 | **84.50%** | Basal metabolic equilibrium |
| **Moderate Change** | 16 to 30 mg/dL | 1.0 to 2.0 | 14,846 | **11.60%** | Standard meal absorption / exercise |
| **Rapid Change** | 31 to 45 mg/dL | 2.0 to 3.0 | 3,968 | **3.10%** | Fast-acting insulin / simple sugars |
| **Physiological Max** | 46 to 75 mg/dL | 3.0 to 5.0 | 998 | **0.78%** | Acute glycemic surge / rapid correction |
| **Non-Physiological Anomaly**| > 75 mg/dL | > 5.0 | 25 | **0.02%** | Sensor shock, calibration jump |

*Audit Finding*: 99.98% of all delta transitions fall comfortably within physiological boundaries. Only 25 transitions (0.02%) exceed 5.0 mg/dL/min, indicating exceptional sensor signal fidelity.

---

## 3. Statistical Fences vs True Clinical Extremes

Applying classical Tukey fences ($Q_1 - 1.5 \times \text{IQR}$ and $Q_3 + 1.5 \times \text{IQR}$) to patient glucose yields:

| Metric | Shanghai T1DM | Shanghai T2DM | Clinical Validity Assessment |
|---|---|---|---|
| **25th Percentile ($Q_1$)** | 108.0 mg/dL | 104.4 mg/dL | Valid euglycemic baseline |
| **75th Percentile ($Q_3$)** | 212.4 mg/dL | 165.6 mg/dL | Postprandial threshold |
| **Interquartile Range (IQR)** | 104.4 mg/dL | 61.2 mg/dL | Broad dispersion in T1D |
| **Tukey Lower Fence ($Q_1 - 1.5 \text{IQR}$)**| 0.0 mg/dL (bounded) | 12.6 mg/dL | Mathematically valid |
| **Tukey Upper Fence ($Q_3 + 1.5 \text{IQR}$)**| **369.0 mg/dL** | **257.4 mg/dL** | **Critically Flawed if Used to Trim Data** |
| **Readings > Tukey Upper Fence** | 224 readings (**1.43%**) | 3,840 readings (**3.42%**) | **Genuine Hyperglycemic Decompensations** |
| **Observed Minimum** | 40.0 mg/dL | 40.0 mg/dL | Severe hypoglycemia (<54 mg/dL) |
| **Observed Maximum** | 455.0 mg/dL | 473.0 mg/dL | Severe hyperglycemia (>250 mg/dL) |

### Rejection of Statistical Outlier Trimming
In statistical literature, observations beyond $Q_3 + 1.5 \text{IQR}$ are often labeled "outliers" and trimmed. In diabetes management:
- Readings in T2D between 257.4 mg/dL and 473.0 mg/dL are **not errors**. They represent uncontrolled inpatient diabetes, corticosteroid-induced hyperglycemia, and acute postprandial surges.
- **Trimming these values would destroy model sensitivity for severe hyperglycemia prediction**.

---

## 4. Pressure-Induced Sensor Attenuation (PISA) Artefacts

### Clinical Description
When a sleeping individual lies directly on an interstitial glucose sensor, local microvascular capillary pressure increases, temporarily impeding subcutaneous capillary perfusion around the enzymatic electrode. This causes a rapid, transient drop in measured glucose that recovers abruptly when the patient changes position.

### Detection Heuristic for PISA
An observation sequence is flagged as potential PISA if:
1. **Timing**: Occurs between 23:00 and 06:00 (nocturnal window).
2. **Abrupt Plunge**: Glucose drops by $>40\text{ mg/dL}$ within $\le 30\text{ minutes}$ with no preceding insulin bolus.
3. **Short Duration**: The trough lasts between 15 and 45 minutes.
4. **Instantaneous Recovery**: Glucose rebounds by $>35\text{ mg/dL}$ within 30 minutes without logged carbohydrate ingestion.

*PISA Incidence in Shanghai Cohorts*: 14 isolated nocturnal episodes fit the PISA heuristic across 1,333 monitored days.  
*Action for Prompt 08*: Flag these episodes with a binary feature `potential_pisa_artefact = 1` rather than deleting or modifying raw sensor readings.

---

## 5. Summary of Data Anomalies and Processing Mandates

| Anomaly Class | Observed Prevalence | Root Cause | Mandatory Prompt 08 Preprocessing Action |
|---|---|---|---|
| **Negative / Zero Values** | 0 occurrences (0.0%) | None | Sensor encoding is clean. Reject any future readings $\le 0$. |
| **Values > 400 mg/dL** | 0.31% of readings | Severe decompensation | **PRESERVE UNALTERED**. Valid clinical target. |
| **Values < 54 mg/dL** | 0.74% of readings | Severe hypoglycemia | **PRESERVE UNALTERED**. Critical safety alert target. |
| **ROC > 5 mg/dL/min** | 25 transitions (0.02%)| Mechanical sensor bump | Apply robust median filter or bilateral smoothing only to telemetry input features, leaving prediction targets unclipped. |
| **PISA Nocturnal Artefacts** | 14 episodes (<0.01%) | Sleep compression | Flag via boolean indicator; do not alter raw trajectory. |

---

## 6. Visual Artifacts Reference

- **Glucose Distribution & Empirical Fences**:  
  [`artifacts/profiling/distributions/glucose_distribution_histogram.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/distributions/glucose_distribution_histogram.png)  
  *Shows physiological bounds and distribution tails beyond statistical fences.*
- **Patient Dispersion & Outlier Tails**:  
  [`artifacts/profiling/track_a/patient_glucose_boxplots.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/track_a/patient_glucose_boxplots.png)  
  *Depicts inter-subject variability and genuine patient extremes across all participant series.*
