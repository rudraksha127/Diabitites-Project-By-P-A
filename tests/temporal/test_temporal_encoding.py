"""Unit tests for TemporalEncoder."""

from datetime import datetime
import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.temporal.temporal_encoding import TemporalEncoder


def test_encode_time_of_day_cyclical():
    # 00:00 -> sin=0, cos=1; 06:00 -> sin=1, cos=0; 12:00 -> sin=0, cos=-1; 18:00 -> sin=-1, cos=0
    times = pd.to_datetime([
        "2026-01-01 00:00:00",
        "2026-01-01 06:00:00",
        "2026-01-01 12:00:00",
        "2026-01-01 18:00:00",
    ])
    sin_hr, cos_hr = TemporalEncoder.encode_time_of_day_cyclical(times)

    assert np.isclose(sin_hr[0], 0.0, atol=1e-5)
    assert np.isclose(cos_hr[0], 1.0, atol=1e-5)

    assert np.isclose(sin_hr[1], 1.0, atol=1e-5)
    assert np.isclose(cos_hr[1], 0.0, atol=1e-5)

    assert np.isclose(sin_hr[2], 0.0, atol=1e-5)
    assert np.isclose(cos_hr[2], -1.0, atol=1e-5)

    assert np.isclose(sin_hr[3], -1.0, atol=1e-5)
    assert np.isclose(cos_hr[3], 0.0, atol=1e-5)


def test_encode_day_of_week_cyclical():
    # 2026-01-05 is a Monday (dayofweek=0)
    times = pd.to_datetime(["2026-01-05 10:00:00"])
    sin_dow, cos_dow = TemporalEncoder.encode_day_of_week_cyclical(times)
    assert np.isclose(sin_dow[0], 0.0, atol=1e-5)
    assert np.isclose(cos_dow[0], 1.0, atol=1e-5)


def test_encode_relative_time_from_index():
    times = pd.to_datetime(["2026-01-01 10:00:00", "2026-01-01 11:30:00"])
    t0 = pd.to_datetime("2026-01-01 12:00:00")
    rel_min = TemporalEncoder.encode_relative_time_from_index(times, t0, unit="minutes")
    assert rel_min[0] == -120.0
    assert rel_min[1] == -30.0
    assert np.all(rel_min <= 0.0)


def test_encode_log_transformed_deltas():
    deltas = np.array([0.0, 15.0, 60.0])
    log_deltas = TemporalEncoder.encode_log_transformed_deltas(deltas)
    assert np.isclose(log_deltas[0], 0.0)
    assert np.isclose(log_deltas[1], np.log(16.0))
    assert np.isclose(log_deltas[2], np.log(61.0))


def test_generate_full_temporal_feature_matrix():
    times = pd.to_datetime(["2026-01-01 10:00:00", "2026-01-01 10:15:00"])
    deltas = np.array([0.0, 15.0])
    t0 = pd.to_datetime("2026-01-01 10:15:00")
    df_feat = TemporalEncoder.generate_full_temporal_feature_matrix(times, deltas, t0)
    assert len(df_feat) == 2
    assert "delta_minutes" in df_feat.columns
    assert "log_delta_minutes" in df_feat.columns
    assert "relative_time_to_index_minutes" in df_feat.columns
    assert "sin_time_of_day" in df_feat.columns
    assert "cos_time_of_day" in df_feat.columns
