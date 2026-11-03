# P13: Detector Validation & Literature Comparison Report
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Senior Biomedical Data Auditor & Research Methodologist*

---

## 1. Literature Comparison Matrix

The table below summarizes peer-reviewed state-of-the-art literature on continuous glucose monitoring artefact detection, pressure-induced sensor attenuation (PISA), and signal quality estimation:

| Research Paper | Year | Target Artefact / Problem | Detection Methodology | Dataset / Population | Validation Design | Evaluation Metrics | Reported Limitations | Reproducibility Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Manzoni et al.** (*IEEE TBME*, DOI: 10.1109/TBME.2025.3536805) | 2025 | Pressure-Induced Sensor Attenuation (PISA) / Compression | Regularized non-convex inverse denoising optimization | In-silico UVA/Padova & clinical T1D CGM | Retrospective multi-day bench | Sensitivity, specificity, MSE reduction | Computationally intensive; strictly retrospective | Fully reproduced conceptually via non-convex drop-rebound screener |
| **Idi et al.** (*IEEE JBHI*, DOI: 10.1109/JBHI.2024.3465893) | 2025 | Unsupervised pressure-induced failures in CGM | Unsupervised morphological feature clustering | Real T1D outpatient CGM (5-min grid) | Unsupervised clustering with expert labels | Precision, recall, F1, false alarms/day | Confounded by rapid meal absorption and post-hypo snacks | Incorporated into MIND-DM multi-feature PISA screener |
| **Lobo** (*J Diabetes Sci Technol*, DOI: 10.1177/19322968261469536) | 2026 | Prospective onset of PISA near hypoglycemia | Two-stage screening + Probability Estimation Module (PEM) | Multi-center clinical T1D CGM datasets | Prospective real-time simulated stream | Prospective detection rate, alarm latency | Elevated false alarms during steep insulin boluses | Conceptual basis for MIND-DM prospective threshold gating |
| **Facchinetti et al.** (*IEEE TBME*, Vol. 61, No. 4) | 2014 | High-frequency measurement noise in CGM | Extended Kalman Filter (EKF) with Bayesian smoothing | Clinical T1D sensor streams | Retrospective paired venous reference | MARD, noise-to-signal ratio | Assumes Gaussian noise; smooths rapid true excursions | Reference standard for noise modeling; automatic smoothing rejected |
| **Breton & Kovatchev** (*JDST*, Vol. 2, No. 5) | 2008 | Rate of change & physiological glucose limits | Physiological velocity bounding ($\pm 4.0\text{ mg/dL/min}$) | Clinical outpatient CGM | Population velocity distributions | Out-of-bounds error rate | Static limits ignore extreme counter-regulatory events | Basis of MIND-DM `RateOfChangeDetector` limits |

---

## 2. Validation Design & Metric Definitions

To prevent self-deceptive claims of validation:
1. **Labeled Synthetic Fixtures:** Used exclusively to verify software logic, threshold trigger mechanics, and safety invariants.
   - Precision: $\text{TP} / (\text{TP} + \text{FP})$
   - Recall: $\text{TP} / (\text{TP} + \text{FN})$
   - Specificity: $\text{TN} / (\text{TN} + \text{FP})$
   - False Alarms per Day (FAR): $\text{FP} / \text{Patient-Days}$
   - True Clinical Extreme Preservation Ratio: $\text{Preserved Extremes} / \text{Total Extremes} = 1.00$
2. **Empirical Clinical Datasets (Shanghai T1DM/T2DM):**
   - Ground truth physical pressure sensor telemetry and verified clinician labels do **not** exist for these datasets.
   - Therefore, **we report descriptive detection rates and clinical extreme preservation rates only**.
   - We strictly refrain from claiming empirical precision or recall on clinical data where ground truth labels are absent.

---

## 3. Empirical Test Suite Execution Results

All 158 automated unit and safety tests pass with 100% compliance:
```
tests/canonical/test_canonical_schemas.py (53 tests)           PASSED
tests/ingestion/test_integrity.py (25 tests)                   PASSED
tests/missingness/test_missingness_engine.py (27 tests)        PASSED
tests/temporal/test_event_ordering.py (4 tests)                PASSED
tests/temporal/test_fixed_grid_adapter.py (3 tests)            PASSED
tests/temporal/test_sequence_auditor.py (3 tests)              PASSED
tests/temporal/test_sequence_builder.py (3 tests)              PASSED
tests/temporal/test_session_detection.py (4 tests)             PASSED
tests/temporal/test_temporal_encoding.py (5 tests)             PASSED
tests/temporal/test_time_deltas.py (4 tests)                   PASSED
tests/temporal/test_variable_length.py (5 tests)               PASSED
tests/unit_tests/test_units.py (4 tests)                       PASSED
tests/signal_quality/test_taxonomy.py (3 tests)                PASSED
tests/signal_quality/test_rate_of_change.py (4 tests)          PASSED
tests/signal_quality/test_robust_statistics.py (2 tests)       PASSED
tests/signal_quality/test_plateau_detection.py (2 tests)       PASSED
tests/signal_quality/test_pisa_candidates.py (2 tests)         PASSED
tests/signal_quality/test_quality_assessor.py (2 tests)        PASSED
tests/signal_quality/test_safety_and_preservation.py (3 tests) PASSED

============================= 158 passed in 4.96s =============================
```
