"""Unit tests for TimeDeltaCalculator."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.temporal.time_deltas import TimeDeltaCalculator


def test_calculate_consecutive_deltas():
    timestamps = [
        "2026-01-01 10:00:00",
        "2026-01-01 10:15:00",
        "2026-01-01 10:30:00",
        "2026-01-01 11:00:00",
    ]
    deltas_min = TimeDeltaCalculator.calculate_consecutive_deltas(timestamps, unit="minutes")
    assert len(deltas_min) == 4
    assert deltas_min[0] == 0.0
    assert deltas_min[1] == 15.0
    assert deltas_min[2] == 15.0
    assert deltas_min[3] == 30.0


def test_calculate_consecutive_deltas_units():
    timestamps = [
        "2026-01-01 10:00:00",
        "2026-01-01 11:00:00",
        "2026-01-02 11:00:00",
    ]
    deltas_sec = TimeDeltaCalculator.calculate_consecutive_deltas(timestamps, unit="seconds")
    deltas_hr = TimeDeltaCalculator.calculate_consecutive_deltas(timestamps, unit="hours")
    deltas_day = TimeDeltaCalculator.calculate_consecutive_deltas(timestamps, unit="days")

    assert deltas_sec[1] == 3600.0
    assert deltas_hr[1] == 1.0
    assert deltas_day[2] == 1.0


def test_variable_specific_deltas():
    timestamps = [
        "2026-01-01 10:00:00",  # observed (valid)
        "2026-01-01 10:15:00",  # missing
        "2026-01-01 10:30:00",  # missing
        "2026-01-01 10:45:00",  # observed (valid)
    ]
    mask = np.array([1, 0, 0, 1])
    deltas, is_first = TimeDeltaCalculator.calculate_variable_specific_deltas(
        timestamps, mask, unit="minutes"
    )

    assert deltas[0] == 0.0
    assert is_first[0] == True
    assert deltas[1] == 15.0
    assert is_first[1] == False
    assert deltas[2] == 30.0
    assert is_first[2] == False
    assert deltas[3] == 45.0
    assert is_first[3] == False


def test_convert_delta_units():
    minutes = np.array([0.0, 30.0, 60.0, 120.0])
    hours = TimeDeltaCalculator.convert_delta_units(minutes, from_unit="minutes", to_unit="hours")
    assert np.allclose(hours, [0.0, 0.5, 1.0, 2.0])

    seconds = TimeDeltaCalculator.convert_delta_units(hours, from_unit="hours", to_unit="seconds")
    assert np.allclose(seconds, [0.0, 1800.0, 3600.0, 7200.0])
