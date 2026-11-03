"""Unit tests for FixedGridAdapter."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.temporal.fixed_grid_adapter import FixedGridAdapter


def test_fixed_grid_adapter_empty():
    adapter = FixedGridAdapter(target_frequency_minutes=15.0)
    df_empty = pd.DataFrame(columns=["event_time", "glucose_canonical_value"])
    start = pd.to_datetime("2026-01-01 10:00:00")
    end = pd.to_datetime("2026-01-01 11:00:00")

    res = adapter.adapt_to_grid(df_empty, start, end)
    assert len(res["grid_timestamps"]) == 5  # 10:00, 10:15, 10:30, 10:45, 11:00
    assert np.all(np.isnan(res["X_grid"]))
    assert np.all(res["M_grid"] == 0)


def test_fixed_grid_adapter_non_interpolating():
    adapter = FixedGridAdapter(target_frequency_minutes=15.0, multiple_values_policy="last")
    df = pd.DataFrame({
        "event_time": pd.to_datetime(["2026-01-01 10:01:00", "2026-01-01 10:44:00"]),
        "glucose_canonical_value": [105.0, 140.0],
    })
    start = pd.to_datetime("2026-01-01 10:00:00")
    end = pd.to_datetime("2026-01-01 11:00:00")

    res = adapter.adapt_to_grid(df, start, end)
    # Slot 0 (10:00) should have 105.0
    # Slot 3 (10:45) should have 140.0
    # Slots 1 (10:15) and 2 (10:30) must be NaN and M=0 (NO interpolation!)
    assert res["M_grid"][0] == 1
    assert res["X_grid"][0] == 105.0
    assert res["M_grid"][1] == 0
    assert np.isnan(res["X_grid"][1])
    assert res["M_grid"][2] == 0
    assert np.isnan(res["X_grid"][2])
    assert res["M_grid"][3] == 1
    assert res["X_grid"][3] == 140.0


def test_fixed_grid_adapter_multiple_values_policy():
    adapter_mean = FixedGridAdapter(target_frequency_minutes=15.0, multiple_values_policy="mean")
    adapter_last = FixedGridAdapter(target_frequency_minutes=15.0, multiple_values_policy="last")

    df = pd.DataFrame({
        "event_time": pd.to_datetime(["2026-01-01 10:00:00", "2026-01-01 10:02:00"]),
        "glucose_canonical_value": [100.0, 110.0],
    })
    start = pd.to_datetime("2026-01-01 10:00:00")
    end = pd.to_datetime("2026-01-01 10:15:00")

    res_mean = adapter_mean.adapt_to_grid(df, start, end)
    res_last = adapter_last.adapt_to_grid(df, start, end)

    assert res_mean["X_grid"][0] == 105.0
    assert res_last["X_grid"][0] == 110.0
    assert res_mean["multiple_value_collisions"] == 1
