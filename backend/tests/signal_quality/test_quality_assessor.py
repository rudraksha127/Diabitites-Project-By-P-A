"""Unit tests for SignalQualityAssessor."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.signal_quality.quality_assessment import SignalQualityAssessor
from mind_dm.data_engineering.signal_quality.taxonomy import SignalQualityStatus


def test_assess_cgm_series_clean():
    np.random.seed(42)
    times = pd.date_range("2026-01-01 10:00", periods=20, freq="15min")
    vals = 110.0 + np.random.normal(0, 2.0, 20)
    df = pd.DataFrame({
        "patient_key": ["p1"] * 20,
        "event_time": times,
        "glucose_canonical_value": vals,
    })

    assessor = SignalQualityAssessor()
    obs_recs, evidence_recs = assessor.assess_cgm_series(df)

    assert len(obs_recs) == 20
    for r in obs_recs:
        assert 0.0 <= r.composite_quality_score <= 1.0
        assert len(r.dimensional_scores) == 10
        assert r.assigned_status in [
            SignalQualityStatus.HIGH_CONFIDENCE_OBSERVATION,
            SignalQualityStatus.ACCEPTABLE_SIGNAL,
        ]


def test_assess_track_b_inpatient():
    df_enc = pd.DataFrame({
        "encounter_id": ["e1", "e2"],
        "patient_key": ["p1", "p2"],
        "time_in_hospital_days": [4, 25],  # 25 is > 14 days, should be REVIEW_RECOMMENDED
        "admission_glucose_mg_dl": [120.0, 1500.0],  # 1500 is > 1000, suspected artefact
    })

    assessor = SignalQualityAssessor()
    enc_recs, ev_recs = assessor.assess_track_b_inpatient(df_enc)

    assert len(enc_recs) == 2
    assert enc_recs[0]["assigned_status"] == SignalQualityStatus.ACCEPTABLE_SIGNAL.value
    assert enc_recs[1]["assigned_status"] == SignalQualityStatus.SUSPECTED_ARTEFACT.value
    assert len(ev_recs) == 1
