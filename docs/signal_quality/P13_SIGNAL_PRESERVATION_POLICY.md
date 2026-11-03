# P13: Signal Preservation & Non-Destructive Quality Policy
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Principal Biomedical AI Research Scientist & Scientific Reproducibility Specialist*

---

## 1. The Fundamental Signal Preservation Policy

In biomedical research and clinical AI safety, **the raw observed signal is the ground fact of telemetry**. Under no circumstances may statistical algorithms or heuristic detectors alter, overwrite, or delete observed clinical measurements.

```
+─────────────────────────────────────────────────────────────+
│                    MANDATORY INVARIANT                      │
│                                                             │
│       ORIGINAL RAW AND CANONICAL OBSERVATIONS REMAIN         │
│                 COMPLETELY UNTOUCHED                        │
│                                                             │
│   • NO automatic deletion of suspected anomalies            │
│   • NO automatic replacement with smoothed/filtered values  │
│   • NO threshold clipping of clinical extremes              │
│   • NO interpolation or forward/backward filling            │
│   • NO suppression of clinical hypoglycemia alarms          │
+─────────────────────────────────────────────────────────────+
```

---

## 2. Multi-Layered Quality Architecture

To provide downstream machine learning models with rich signal-quality intelligence without destroying raw observations, the system implements a strict four-layer decoupled architecture:

```
Layer 1: Immutable Canonical Signal
  │  data/canonical/track_a/.../telemetry.parquet (Read-Only)
  ▼
Layer 2: Signal Quality & Artefact Intelligence (P13)
  │  Non-destructive screening across 7 detectors
  │  Computes 10-dimensional quality scores
  ▼
Layer 3: Auditable Evidence & Quality Flags
  │  ArtefactEvidenceRecord (Context, magnitude, confidence, reason)
  │  ObservationQualityRecord (Status, scores, protected extreme flags)
  ▼
Layer 4: Downstream Model Consumption (P14+)
     Models receive:
     - Raw observed values: X
     - Observation indicators: M
     - Elapsed time deltas: Δ
     - Quality status masks: Q_status
     - Continuous quality vectors: S_dim
```

---

## 3. Preservation Invariant Verification

The preservation contract is verified automatically by [`DetectorValidator.audit_clinical_extreme_preservation`](file:///c:/Users/lucky/OneDrive/Desktop/Diabities%20by%20Ankita%20Ma'am/src/mind_dm/data_engineering/signal_quality/detector_validation.py) and enforced in unit tests:
- Total raw observations evaluated in Shanghai T1DM: 658
- Total raw observations mutated: **0**
- Total raw observations deleted: **0**
- Total true hypoglycemic events (< 70 mg/dL) preserved: **5** (100.0%)
- Total severe hyperglycemic events (> 250 mg/dL) preserved: **107** (100.0%)
- Hypoglycemia warning suppression attempts: **0**
- Preservation Ratio: **1.00 (100.0%)**
