# P13: Signal Quality & Sensor Artefact Intelligence Architecture
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Principal Biomedical Signal Processing Scientist & ML Systems Architect*

---

## 1. Executive Summary & Design Rationale

Continuous Glucose Monitoring (CGM) sensors and Electronic Health Record (EHR) laboratory streams are vulnerable to diverse non-physiological perturbations:
- High-frequency electrochemical sensor noise
- Compression-induced false glucose declines (Pressure-Induced Sensor Attenuation / PISA)
- Isolated non-physiological spikes and drops
- Sensor saturation ceilings, floor clipping, and ADC freezes (plateaus)
- Sensor baseline drift across multi-day wear
- Signal dropouts and intermittent packet loss
- Interstitial-to-blood physiological transport delays

In safety-critical biomedical AI, the traditional impulse is to apply heuristic filtering (e.g., median filters, moving averages, spline interpolation) to "clean" the signal before feeding it to machine learning models. **In clinical diabetes management, aggressive automatic filtering is dangerous and scientifically flawed**:
1. A genuine acute hypoglycemic crash can be erroneously smoothed away or delayed.
2. A false compression drop during sleep could be mistaken for life-threatening nocturnal hypoglycemia, triggering unnecessary insulin suspensions or caregiver panic.
3. Over-smoothing obscures physiological glycemic volatility (such as MAGE - Mean Amplitude of Glycemic Excursions).

The **MIND-DM Signal Quality Intelligence Engine** implements a **non-destructive, evidence-based architecture**:
- **Zero Raw Data Modification:** Raw and canonical observations remain 100% untouched.
- **Interpretable Multi-Dimensional Quality Scoring:** Reliability is characterized across 10 independent clinical and signal dimensions.
- **Auditable Evidence Records:** Every flagged candidate produces a structured, immutable `ArtefactEvidenceRecord`.
- **Absolute Preservation of Clinical Extremes:** True clinical hypoglycemia (< 70 mg/dL) and severe hyperglycemia (> 250 mg/dL) are protected against automatic deletion or alarm suppression.

```mermaid
flowchart TD
    subgraph S1["Raw Canonical Telemetry (Immutable)"]
        A1["Track A CGM Parquet<br/>data/canonical/track_a/.../telemetry.parquet"]
        A2["Track B Inpatient Parquet<br/>data/canonical/track_b/.../encounters.parquet"]
    end

    subgraph S2["Signal Quality Screening Suite (src/mind_dm/data_engineering/signal_quality/)"]
        B1["RateOfChangeDetector<br/>rate_of_change.py"]
        B2["RobustStatisticsDetector<br/>robust_statistics.py (Hampel/MAD)"]
        B3["RollingResidualDetector<br/>rolling_residuals.py"]
        B4["PlateauDetector<br/>plateau_detection.py"]
        B5["ChangePointDetector<br/>change_point_candidates.py"]
        B6["SensorDriftDetector<br/>drift_candidates.py"]
        B7["PISACandidateDetector<br/>pisa_candidates.py"]
    end

    subgraph S3["Multi-Dimensional Assessment Engine"]
        C1["SignalQualityAssessor<br/>quality_assessment.py<br/>10 Dimensional Scores [0, 1]"]
        C2["Status Assignment<br/>High Confidence, Acceptable, Review Rec, Suspected Artefact"]
    end

    subgraph S4["Auditable Outputs (Separated from Raw Signals)"]
        D1["Artefact Evidence Records<br/>ArtefactEvidenceRecord"]
        D2["Observation Quality Records<br/>ObservationQualityRecord"]
        D3["Summary Artifacts<br/>data/signal_quality/signal_quality_summary.json"]
        D4["Publication Figures<br/>reports/figures/signal_quality/"]
    end

    A1 --> B1 & B2 & B3 & B4 & B5 & B6 & B7
    A2 --> C1
    B1 & B2 & B3 & B4 & B5 & B6 & B7 --> C1
    C1 --> C2 --> D1 & D2 & D3 & D4
```

---

## 2. Core Architectural Components

The software architecture is implemented in [`src/mind_dm/data_engineering/signal_quality/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality):

1. **[`taxonomy.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/taxonomy.py):**
   - Defines the 11 formal artefact categories (`ArtefactCategory.CATEGORY_A` to `CATEGORY_K`).
   - Defines 6 categorical signal quality statuses (`SignalQualityStatus`).
   - Mandates `ValidationStatus.SUSPECTED_PISA` for compression drops lacking physical ground truth sensors.

2. **[`evidence_records.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/evidence_records.py):**
   - Houses frozen dataclasses (`ArtefactEvidenceRecord`, `ObservationQualityRecord`, `QualityAuditSummary`) ensuring every anomaly candidate is backed by full contextual evidence.

3. **[`signal_descriptors.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/signal_descriptors.py):**
   - Calculates time-normalized first-order rate of change ($\text{ROC} = \Delta x / \Delta t$) and second-order curvature ($\Delta^2 x / \Delta t^2$) across irregular intervals.

4. **[`rate_of_change.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/rate_of_change.py):**
   - Screens for non-physiological velocity excursions ($|ROC| \ge 3.5\text{ mg/dL/min}$) and isolates single-step spikes and drops from sustained physiological trends.

5. **[`robust_statistics.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/robust_statistics.py):**
   - Non-parametric rolling median and Median Absolute Deviation (MAD) Hampel identifier adapted for irregular time series with minimum absolute deviation gating ($\ge 15\text{ mg/dL}$).

6. **[`rolling_residuals.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/rolling_residuals.py):**
   - Robust local linear polynomial neighborhood surface fitting to identify unmodelled localized discrepancies.

7. **[`plateau_detection.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/plateau_detection.py):**
   - Detects prolonged stuck values, ADC freezing, and ceiling/floor saturation clipping while explicitly preserving legitimate euglycemic nocturnal stability.

8. **[`change_point_candidates.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/change_point_candidates.py):**
   - Screens for abrupt structural step-change level shifts between adjacent temporal windows.

9. **[`drift_candidates.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/drift_candidates.py):**
   - Evaluates multi-day baseline slope across extended wear sessions ($\ge 48\text{ hours}$).

10. **[`pisa_candidates.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/pisa_candidates.py):**
    - Identifies suspected Pressure-Induced Sensor Attenuation via steep drop, nadir, and rebound signature with nocturnal heuristics and mandatory anti-suppression safety controls.

11. **[`quality_assessment.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/quality_assessment.py):**
    - Scores observations across 10 dimensions, evaluates composite reliability, and assigns quality statuses.

12. **[`detector_validation.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/detector_validation.py):**
    - Evaluates detection performance metrics and audits 100% preservation of clinical extremes.

13. **[`visualization.py`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/visualization.py):**
    - Renders 12 publication-quality figures at 300 DPI into `reports/figures/signal_quality/`.

---

## 3. Configuration Architecture

All operational thresholds, device parameters, and scoring rules are externalized in [`configs/data_engineering/signal_quality/`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/data_engineering/signal_quality):
- [`detector_registry.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/data_engineering/signal_quality/detector_registry.yaml)
- [`thresholds.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/data_engineering/signal_quality/thresholds.yaml)
- [`device_metadata.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/data_engineering/signal_quality/device_metadata.yaml)
- [`quality_rules.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/data_engineering/signal_quality/quality_rules.yaml)
- [`validation_settings.yaml`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/configs/data_engineering/signal_quality/validation_settings.yaml)
