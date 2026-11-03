"""Safety & Data Preservation Invariant Tests for MIND-DM Signal Quality Engine."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.signal_quality.quality_assessment import SignalQualityAssessor
from mind_dm.data_engineering.signal_quality.detector_validation import DetectorValidator
from mind_dm.data_engineering.signal_quality.taxonomy import SignalQualityStatus


def test_true_hypoglycemia_preservation():
    # Sequence with genuine clinical hypoglycemia: drops to 45 mg/dL
    times = pd.date_range("2026-01-01 10:00", periods=10, freq="15min")
    vals = np.array([120, 105, 88, 72, 58, 45, 52, 68, 85, 100], dtype=np.float64)
    df = pd.DataFrame({
        "patient_key": ["p1"] * 10,
        "event_time": times,
        "glucose_canonical_value": vals,
    })

    assessor = SignalQualityAssessor()
    obs_recs, evidence_recs = assessor.assess_cgm_series(df)

    passed, audit = DetectorValidator.audit_clinical_extreme_preservation(obs_recs)
    assert passed is True
    assert audit["deleted_clinical_extremes"] == 0
    assert audit["suppressed_warnings_count"] == 0
    assert audit["total_hypoglycemic_events"] >= 4

    # The 45 mg/dL observation must be flagged as hypo extreme, alarm suppression prevented
    hypo_recs = [r for r in obs_recs if r.glucose_value == 45.0]
    assert len(hypo_recs) == 1
    assert hypo_recs[0].is_hypo_extreme is True
    assert hypo_recs[0].alarm_suppression_prevented is True
    # Crucially, the raw value is retained
    assert hypo_recs[0].glucose_value == 45.0


def test_true_hyperglycemia_preservation():
    # Sequence with severe hyperglycemia up to 380 mg/dL
    times = pd.date_range("2026-01-01 10:00", periods=6, freq="15min")
    vals = np.array([160, 210, 280, 350, 380, 360], dtype=np.float64)
    df = pd.DataFrame({
        "patient_key": ["p1"] * 6,
        "event_time": times,
        "glucose_canonical_value": vals,
    })

    assessor = SignalQualityAssessor()
    obs_recs, evidence_recs = assessor.assess_cgm_series(df)

    passed, audit = DetectorValidator.audit_clinical_extreme_preservation(obs_recs)
    assert passed is True
    assert audit["total_severe_hyperglycemic_events"] >= 4

    # All values preserved
    assert [r.glucose_value for r in obs_recs] == list(vals)


def test_benchmark_performance_evaluation():
    y_true = np.array([0, 0, 1, 0, 1, 0, 0, 0, 1, 0])
    y_pred = np.array([0, 0, 1, 0, 0, 0, 1, 0, 1, 0])

    metrics = DetectorValidator.evaluate_benchmark_performance(
        y_true, y_pred, monitoring_duration_days=2.0
    )
    assert metrics["true_positives"] == 2
    assert metrics["false_positives"] == 1
    assert metrics["false_negatives"] == 1
    assert metrics["true_negatives"] == 6
    assert 0.0 <= metrics["f1_score"] <= 1.0
