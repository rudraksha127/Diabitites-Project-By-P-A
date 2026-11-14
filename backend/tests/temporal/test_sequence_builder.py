"""Unit tests for HistoricalSequenceBuilder."""

import pandas as pd
import numpy as np
import pytest

from mind_dm.data_engineering.temporal.sequence_builder import HistoricalSequenceBuilder


def test_extract_track_a_lookback_sequence_anti_leakage():
    # 5 points, one is after t0
    times = pd.to_datetime([
        "2026-01-01 08:00:00",
        "2026-01-01 10:00:00",
        "2026-01-01 12:00:00",
        "2026-01-01 14:00:00",
        "2026-01-01 15:00:00",  # After t0
    ])
    df = pd.DataFrame({
        "patient_key": ["p1"] * 5,
        "event_time": times,
        "glucose_canonical_value": [100.0, 110.0, 120.0, 130.0, 140.0],
        "event_id": [f"e{i}" for i in range(5)],
    })

    t0 = pd.to_datetime("2026-01-01 14:00:00")
    seq = HistoricalSequenceBuilder.extract_track_a_lookback_sequence(
        df_patient=df,
        index_timestamp=t0,
        lookback_hours=5.0,  # 09:00 to 14:00
    )

    assert seq is not None
    assert seq["sequence_length"] == 3  # 10:00, 12:00, 14:00 (08:00 is outside window, 15:00 is future)
    assert seq["event_ids"] == ["e1", "e2", "e3"]
    assert np.all(np.array(seq["timestamps"]) <= t0)


def test_delayed_recording_exclusion():
    # Point at 11:00 was recorded at 13:00. If t0 is 12:00, it should be excluded!
    df = pd.DataFrame({
        "patient_key": ["p1", "p1"],
        "event_time": pd.to_datetime(["2026-01-01 10:00:00", "2026-01-01 11:00:00"]),
        "recorded_time": pd.to_datetime(["2026-01-01 10:05:00", "2026-01-01 13:00:00"]),
        "glucose_canonical_value": [100.0, 105.0],
        "event_id": ["e1", "e2"],
    })
    t0 = pd.to_datetime("2026-01-01 12:00:00")
    seq = HistoricalSequenceBuilder.extract_track_a_lookback_sequence(
        df_patient=df,
        index_timestamp=t0,
        lookback_hours=4.0,
        recorded_time_col="recorded_time",
    )
    assert seq is not None
    assert seq["sequence_length"] == 1
    assert seq["event_ids"] == ["e1"]


def test_extract_sliding_windows():
    times = pd.date_range("2026-01-01", periods=50, freq="15min")
    df = pd.DataFrame({
        "patient_key": ["p1"] * 50,
        "event_time": times,
        "glucose_canonical_value": np.random.uniform(90, 140, size=50),
        "event_id": [f"e{i}" for i in range(50)],
    })
    windows = HistoricalSequenceBuilder.extract_sliding_windows_for_patient(
        df_patient=df,
        lookback_hours=4.0,
        stride_steps=4,
        min_steps_required=10,
    )
    assert len(windows) > 0
    for win in windows:
        assert win["sequence_length"] >= 10
        assert pd.to_datetime(win["historical_end_timestamp"]) <= times[-1]
