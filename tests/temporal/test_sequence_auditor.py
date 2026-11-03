"""Unit tests for TemporalSequenceAuditor."""

import pandas as pd
import pytest

from mind_dm.data_engineering.temporal.sequence_validation import TemporalSequenceAuditor


def test_audit_sequence_valid():
    times = pd.to_datetime(["2026-01-01 10:00:00", "2026-01-01 10:15:00", "2026-01-01 10:30:00"])
    df_source = pd.DataFrame({
        "event_time": times,
        "event_id": ["e1", "e2", "e3"],
    })
    seq_dict = {
        "prediction_index_timestamp": "2026-01-01T10:30:00",
        "historical_start_timestamp": "2026-01-01T10:00:00",
        "sequence_length": 3,
        "timestamps": times.tolist(),
        "event_ids": ["e1", "e2", "e3"],
    }
    is_valid, errors = TemporalSequenceAuditor.audit_sequence_information_preservation(
        df_source, seq_dict
    )
    assert is_valid is True
    assert len(errors) == 0


def test_audit_sequence_future_leakage():
    times = pd.to_datetime(["2026-01-01 10:00:00", "2026-01-01 11:00:00"])
    df_source = pd.DataFrame({
        "event_time": times,
        "event_id": ["e1", "e2"],
    })
    # sequence claims to end at 10:30, but includes 11:00 event
    seq_dict = {
        "prediction_index_timestamp": "2026-01-01T10:30:00",
        "historical_start_timestamp": "2026-01-01T10:00:00",
        "sequence_length": 2,
        "timestamps": times.tolist(),
        "event_ids": ["e1", "e2"],
    }
    is_valid, errors = TemporalSequenceAuditor.audit_sequence_information_preservation(
        df_source, seq_dict
    )
    assert is_valid is False
    assert any("Anti-leakage violation" in err for err in errors)


def test_audit_sequence_chronological_inversion():
    times = pd.to_datetime(["2026-01-01 10:30:00", "2026-01-01 10:15:00"])
    df_source = pd.DataFrame({
        "event_time": times,
        "event_id": ["e2", "e1"],
    })
    seq_dict = {
        "prediction_index_timestamp": "2026-01-01T10:30:00",
        "historical_start_timestamp": "2026-01-01T10:00:00",
        "sequence_length": 2,
        "timestamps": times.tolist(),
        "event_ids": ["e2", "e1"],
    }
    is_valid, errors = TemporalSequenceAuditor.audit_sequence_information_preservation(
        df_source, seq_dict
    )
    assert is_valid is False
    assert any("Chronological inversion detected" in err for err in errors)
