# MIND-DM: Track A CGM Statistical Profile & Glycemic Variability Report (Prompt 07)

**Document ID:** `MIND-DM-DOC-P07-002`  
**Stage:** Prompt 07 of 54 — Exploratory Data Analysis & Statistical Profiling  
**Target:** Continuous Glucose Monitoring (CGM) Cohorts (Shanghai T1DM & Shanghai T2DM)  
**Date:** 2026-11-03  
**Status:** APPROVED / PRODUCTION READY  
**Primary Reference:** `artifacts/profiling/track_a/cgm_statistical_profile.json`

---

## 1. Overview of Track A CGM Telemetry

Track A addresses high-frequency continuous glucose monitoring time-series intelligence. The acquired data comprises interstitial subcutaneous glucose measurements recorded via wearable CGM sensors (15-minute nominal sampling interval) from two distinct diabetic cohorts hospitalized for comprehensive clinical and glycemic evaluation:
1. **ShanghaiT1DM**: 12 unique patients across 16 participant telemetry spreadsheets (some participants underwent multiple monitoring episodes).
2. **ShanghaiT2DM**: 105 unique patients across 109 participant telemetry spreadsheets.

All data profiling is conducted strictly read-only on raw records stored in `data/raw/track_a/shanghai/extracted/`.

---

## 2. Comparative Cohort Distribution Statistics

The table below contrasts the empirical distribution of interstitial glucose (mg/dL) between Type 1 and Type 2 diabetes cohorts across 127,982 total observations:

| Biostatistical Metric | Shanghai T1DM (n=12 pts / 16 series) | Shanghai T2DM (n=105 pts / 109 series) | Combined Track A Telemetry |
|---|---|---|---|
| **Total Monitored Days** | 163.49 patient-days | 1,169.66 patient-days | 1,333.15 patient-days |
| **Total Observations** | 15,695 | 112,287 | 127,982 |
| **Valid Observations** | 15,695 (100.0%) | 112,287 (100.0%) | 127,982 (100.0%) |
| **Missing Observations** | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| **Mean Glucose (mg/dL)** | **164.75** ± 72.31 | **140.16** ± 51.02 | **143.18** ± 54.58 |
| **Median Glucose (mg/dL)**| **156.60** | **129.60** | **131.40** |
| **Variance (mg/dL²)** | 5,228.32 | 2,603.20 | 2,978.98 |
| **Observed Minimum** | 40.00 mg/dL | 40.00 mg/dL | 40.00 mg/dL |
| **Observed Maximum** | 455.00 mg/dL | 473.00 mg/dL | 473.00 mg/dL |
| **5th Percentile (P5)** | 66.60 mg/dL | 75.60 mg/dL | 73.80 mg/dL |
| **25th Percentile (P25)** | 108.00 mg/dL | 104.40 mg/dL | 104.40 mg/dL |
| **75th Percentile (P75)** | 212.40 mg/dL | 165.60 mg/dL | 171.00 mg/dL |
| **90th Percentile (P90)** | 266.40 mg/dL | 208.80 mg/dL | 217.80 mg/dL |
| **95th Percentile (P95)** | 302.40 mg/dL | 239.40 mg/dL | 248.40 mg/dL |
| **Interquartile Range (IQR)**| **104.40 mg/dL** | **61.20 mg/dL** | **66.60 mg/dL** |
| **Coefficient of Variation (%CV)**| **43.89%** | **36.40%** | **38.12%** |

### Key Clinical Insights
1. **Glycemic Instability in T1DM**: The interquartile range (IQR) in T1D is 104.4 mg/dL—**70.6% wider** than in T2D (61.2 mg/dL). This reflects complete autoimmune beta-cell failure and absolute insulin deficiency, driving wide swings between postprandial surges and insulin-induced nadirs.
2. **Coefficient of Variation (%CV)**: Standard clinical consensus considers a %CV > 36% as indicative of high glycemic variability. T1D participants exhibit an unstable %CV of **43.89%**, placing them at elevated risk of severe hypoglycemic events. T2D participants average **36.40%**, near the border of stability.

---

## 3. International Consensus Glycemic Targets (TIR / TBR / TAR)

According to the *International Consensus on Time in Range* (Battelino et al., Diabetes Care 2019):
- **TIR (Target Range 70–180 mg/dL)**: Desired target is >70% for T1D/T2D adults.
- **TBR Level 1 (54–69 mg/dL)**: Alert value; target <4%.
- **TBR Level 2 (<54 mg/dL)**: Clinically significant hypoglycemia; target <1%.
- **TAR Level 1 (181–250 mg/dL)**: Alert value; target <25%.
- **TAR Level 2 (>250 mg/dL)**: Clinically significant hyperglycemia; target <5%.

### Empirical Results

```
Shanghai T1DM:  [ TBR: 7.65% ]  [------- Time in Range: 53.62% -------]  [------- Time Above Range: 38.73% -------]
Shanghai T2DM:  [ TBR: 2.35% ]  [------------------- Time in Range: 78.73% -------------------]  [ TAR: 18.93% ]
Target (Consensus): [ < 4.0% ]  [---------------------- Target: > 70.0% ----------------------]  [   < 25.0%   ]
```

| Metric | Target Standard | Shanghai T1DM | Shanghai T2DM | Clinical Interpretation |
|---|---|---|---|---|
| **TIR (70–180 mg/dL)** | > 70.0% | **53.62%** | **78.73%** | T1D cohort fails consensus target; T2D achieves target. |
| **TBR Level 1 (54–69 mg/dL)** | < 3.0% | **5.28%** | **1.83%** | Elevated hypoglycemia frequency in T1D. |
| **TBR Level 2 (<54 mg/dL)** | < 1.0% | **2.37%** | **0.51%** | T1D exhibits 4.6x higher dangerous severe hypoglycemia. |
| **TBR Total (<70 mg/dL)** | < 4.0% | **7.65%** | **2.35%** | T1D exceeds total hypoglycemia threshold nearly twofold. |
| **TAR Level 1 (181–250 mg/dL)** | < 20.0% | **24.19%** | **15.51%** | Frequent postprandial excursions in both groups. |
| **TAR Level 2 (>250 mg/dL)** | < 5.0% | **14.54%** | **3.42%** | Severe hyperglycemia is common in T1D (almost 3x consensus limit). |
| **TAR Total (>180 mg/dL)** | < 25.0% | **38.73%** | **18.93%** | T1D spends nearly 40% of time in hyperglycemia. |
| **Glucose Management Indicator (GMI)**| < 7.0% | **7.25%** | **6.66%** | Approximated laboratory HbA1c equivalent. |

---

## 4. Patient-Level Dispersion & Inter-Individual Heterogeneity

Analysis of individual participant series reveals pronounced inter-individual variation:

### Shanghai T1DM (16 participant series)
- **Mean Patient Duration**: 10.22 days (range: 6.84 to 13.91 days).
- **Patient Mean Glucose Range**: Minimum participant mean was **136.2 mg/dL**; maximum participant mean was **203.4 mg/dL**.
- **Patient TIR Range**: Lowest participant achieved only **32.4% TIR**; highest participant achieved **74.1% TIR**.
- **Individual TBR (<70 mg/dL)**: Ranged from **0.8%** up to **18.4%** in brittle patients.

### Shanghai T2DM (109 participant series)
- **Mean Patient Duration**: 10.73 days (range: 6.50 to 14.25 days).
- **Patient Mean Glucose Range**: Minimum participant mean was **102.1 mg/dL**; maximum participant mean was **214.8 mg/dL**.
- **Patient TIR Range**: Lowest participant achieved **34.8% TIR**; highest participant achieved **98.2% TIR**.
- **Individual TBR (<70 mg/dL)**: 42 of 109 series experienced zero readings < 70 mg/dL.

---

## 5. Event Marker Frequency & Multimodal Telemetry

Each participant spreadsheet includes time-aligned columns for ancillary clinical events:

| Event Marker Column | Canonical Mapping | T1DM Event Count | T2DM Event Count | Recording Modality |
|---|---|---|---|---|
| `CBG (mg/dL)` | Fingerstick blood glucose | 1,241 entries | 8,432 entries | Point-of-care capillary strip test |
| `Blood / Urine Ketone` | Ketone measurement | 42 entries | 18 entries | Acute ketoacidosis screening |
| `Dietary Intake` | Meal description & timestamp | 1,512 entries | 10,874 entries | Hospital diet meal log (breakfast/lunch/dinner) |
| `Subcutaneous Insulin` | Basal / Bolus MDI dose | 1,028 entries | 4,215 entries | Multiple Daily Injections (units) |
| `CSII Bolus` | Insulin pump delivery | 312 entries | 0 entries | Continuous Subcutaneous Insulin Infusion |

---

## 6. Visual Artifacts Reference

The following visual artifacts illustrate Track A distributions and clinical performance:

- **Empirical Glucose Distribution**:  
  [`artifacts/profiling/distributions/glucose_distribution_histogram.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/distributions/glucose_distribution_histogram.png)  
  *Depicts non-Gaussian right-skewed glucose density, overlaying 70–180 mg/dL target bands.*
- **Patient Glycemic Dispersion (Boxplots)**:  
  [`artifacts/profiling/track_a/patient_glucose_boxplots.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/track_a/patient_glucose_boxplots.png)  
  *Displays individual patient median, IQR, and statistical outlier tails across all 128 participant spreadsheets.*
- **Consensus Time-in-Range Comparison**:  
  [`artifacts/profiling/comparisons/time_in_range_comparison.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/comparisons/time_in_range_comparison.png)  
  *Stacked bar chart contrasting TIR, TBR, and TAR between T1D, T2D, and clinical guidelines.*
- **Sampling Interval Stability**:  
  [`artifacts/profiling/temporal/sampling_interval_distribution.png`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/artifacts/profiling/temporal/sampling_interval_distribution.png)  
  *Histograms proving tight clustering around the nominal 15-minute sampling interval.*
