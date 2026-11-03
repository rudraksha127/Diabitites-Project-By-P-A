"""Unit tests for TemporalEventSorter."""

from datetime import datetime
import pandas as pd
import pytest

from mind_dm.data_engineering.temporal.event_ordering import TemporalEventSorter


def test_sort_canonical_events_empty():
    assert TemporalEventSorter.sort_canonical_events([]) == []


def test_sort_canonical_events_deterministic():
    events = [
        {"event_id": "e2", "event_time": "2026-01-01T10:30:00", "val": 120},
        {"event_id": "e1", "event_time": "2026-01-01T10:15:00", "val": 110},
        {"event_id": "e3", "event_time": "2026-01-01T10:30:00", "val": 125},
    ]
    sorted_events = TemporalEventSorter.sort_canonical_events(events)
    assert [e["event_id"] for e in sorted_events] == ["e1", "e2", "e3"]


def test_sort_dataframe_events_with_patient():
    df = pd.DataFrame({
        "patient_key": ["p2", "p1", "p1", "p2"],
        "event_time": pd.to_datetime([
            "2026-01-01 12:00:00",
            "2026-01-01 14:00:00",
            "2026-01-01 08:00:00",
            "2026-01-01 09:00:00",
        ]),
        "event_id": ["b", "a2", "a1", "b0"],
    })
    sorted_df = TemporalEventSorter.sort_dataframe_events(df)
    assert list(sorted_df["patient_key"]) == ["p1", "p1", "p2", "p2"]
    assert list(sorted_df["event_id"]) == ["a1", "a2", "b0", "b"]


def test_identify_simultaneous_events():
    df = pd.DataFrame({
        "patient_key": ["p1", "p1", "p1", "p2", "p2"],
        "event_time": pd.to_datetime([
            "2026-01-01 10:00:00",
            "2026-01-01 10:00:00",
            "2026-01-01 11:00:00",
            "2026-01-01 10:00:00",
            "2026-01-01 12:00:00",
        ]),
        "val": [1, 2, 3, 4, 5],
    })
    sim_df = TemporalEventSorter.identify_simultaneous_events(df)
    assert len(sim_df) == 2
    assert set(sim_df["val"]) == {1, 2}
