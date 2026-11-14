"""Unit tests for SessionDetector."""

import pandas as pd
import pytest

from mind_dm.data_engineering.temporal.session_detection import SessionDetector


def test_detect_cgm_sessions_gap_trigger():
    # Patient p1 has observations with a 25-hour gap
    df = pd.DataFrame({
        "patient_key": ["p1", "p1", "p1", "p1"],
        "event_time": pd.to_datetime([
            "2026-01-01 10:00:00",
            "2026-01-01 10:15:00",
            "2026-01-02 11:30:00",  # >25 hours later -> new session
            "2026-01-02 11:45:00",
        ]),
    })
    df_sess = SessionDetector.detect_cgm_sessions(df, gap_threshold_hours=24.0)
    assert "session_id" in df_sess.columns
    assert "session_step_idx" in df_sess.columns

    assert df_sess["session_id"].iloc[0] == "SESS-p1-00"
    assert df_sess["session_id"].iloc[1] == "SESS-p1-00"
    assert df_sess["session_id"].iloc[2] == "SESS-p1-01"
    assert df_sess["session_id"].iloc[3] == "SESS-p1-01"

    assert list(df_sess["session_step_idx"]) == [0, 1, 0, 1]


def test_detect_cgm_sessions_patient_isolation():
    df = pd.DataFrame({
        "patient_key": ["p1", "p2"],
        "event_time": pd.to_datetime([
            "2026-01-01 10:00:00",
            "2026-01-01 10:15:00",
        ]),
    })
    df_sess = SessionDetector.detect_cgm_sessions(df)
    assert df_sess["session_id"].iloc[0] == "SESS-p1-00"
    assert df_sess["session_id"].iloc[1] == "SESS-p2-00"


def test_detect_cgm_sessions_hardware_limit():
    # Session exceeding 14 days wear without exceeding gap threshold
    df = pd.DataFrame({
        "patient_key": ["p1", "p1", "p1"],
        "event_time": pd.to_datetime([
            "2026-01-01 10:00:00",
            "2026-01-14 10:00:00",  # 13 days
            "2026-01-16 10:00:00",  # 15 days total from start
        ]),
    })
    df_sess = SessionDetector.detect_cgm_sessions(
        df, gap_threshold_hours=400.0, max_session_days=14.0
    )
    assert df_sess["session_id"].iloc[0] == "SESS-p1-00"
    assert df_sess["session_id"].iloc[1] == "SESS-p1-00"
    assert df_sess["session_id"].iloc[2] == "SESS-p1-01"


def test_extract_session_metadata():
    df = pd.DataFrame({
        "patient_key": ["p1", "p1"],
        "event_time": pd.to_datetime([
            "2026-01-01 10:00:00",
            "2026-01-01 12:00:00",
        ]),
    })
    df_sess = SessionDetector.detect_cgm_sessions(df)
    meta = SessionDetector.extract_session_metadata(df_sess)
    assert len(meta) == 1
    assert meta[0]["session_id"] == "SESS-p1-00"
    assert meta[0]["duration_hours"] == 2.0
    assert meta[0]["total_observations"] == 2
