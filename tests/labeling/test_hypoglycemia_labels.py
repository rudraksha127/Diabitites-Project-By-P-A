"""Unit tests for hypoglycemia event label generation and ADA 2026 boundaries."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.labeling.hypo_labels import HypoglycemiaLabelGenerator
from mind_dm.labeling.task_contract import LabelStatus


class TestHypoglycemiaLabels:
    def test_ada_exact_boundaries(self):
        gen = HypoglycemiaLabelGenerator()
        index_time = pd.Timestamp("2026-01-01 12:00:00")

        # 1. Normoglycemia: 70.0 mg/dL is exactly on boundary (NOT hypoglycemia)
        df_norm = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=4, freq="15min"),
            "glucose_canonical_value": [70.0, 75.0, 80.0, 90.0],
        })
        res_norm = gen.evaluate_window(df_norm, index_time, window_minutes=60.0)
        assert res_norm["hypo_any_event_60m"] == 0
        assert res_norm["hypo_l2_event_60m"] == 0
        assert res_norm["hypo_status_60m"] == LabelStatus.VALID_NEGATIVE.value

        # 2. Level 1: 69.9 mg/dL is Level 1 hypoglycemia
        df_l1 = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=4, freq="15min"),
            "glucose_canonical_value": [69.9, 75.0, 80.0, 90.0],
        })
        res_l1 = gen.evaluate_window(df_l1, index_time, window_minutes=60.0)
        assert res_l1["hypo_any_event_60m"] == 1
        assert res_l1["hypo_l2_event_60m"] == 0
        assert res_l1["hypo_status_60m"] == LabelStatus.VALID_POSITIVE.value

        # 3. Level 1 vs 2: 54.0 mg/dL is Level 1
        df_54 = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=4, freq="15min"),
            "glucose_canonical_value": [54.0, 75.0, 80.0, 90.0],
        })
        res_54 = gen.evaluate_window(df_54, index_time, window_minutes=60.0)
        assert res_54["hypo_any_event_60m"] == 1
        assert res_54["hypo_l2_event_60m"] == 0

        # 4. Level 2: 53.9 mg/dL is Level 2 clinically significant hypoglycemia
        df_l2 = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=4, freq="15min"),
            "glucose_canonical_value": [53.9, 75.0, 80.0, 90.0],
        })
        res_l2 = gen.evaluate_window(df_l2, index_time, window_minutes=60.0)
        assert res_l2["hypo_any_event_60m"] == 1
        assert res_l2["hypo_l2_event_60m"] == 1

    def test_single_vs_sustained_events(self):
        gen = HypoglycemiaLabelGenerator()
        index_time = pd.Timestamp("2026-01-01 12:00:00")

        # Isolated transient spike below 70 mg/dL (single observation)
        df_isolated = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=4, freq="15min"),
            "glucose_canonical_value": [65.0, 80.0, 90.0, 95.0],
        })
        res_iso = gen.evaluate_window(df_isolated, index_time, window_minutes=60.0)
        assert res_iso["hypo_any_event_60m"] == 1
        assert res_iso["hypo_any_sustained_60m"] == 0  # not sustained

        # Sustained episode (2 consecutive readings < 70)
        df_sustained = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=4, freq="15min"),
            "glucose_canonical_value": [65.0, 62.0, 80.0, 90.0],
        })
        res_sust = gen.evaluate_window(df_sustained, index_time, window_minutes=60.0)
        assert res_sust["hypo_any_event_60m"] == 1
        assert res_sust["hypo_any_sustained_60m"] == 1  # sustained!

    def test_insufficient_observation_handling(self):
        gen = HypoglycemiaLabelGenerator()
        index_time = pd.Timestamp("2026-01-01 12:00:00")

        # In 60m window, expected 4 readings. Only 1 valid reading present (25% coverage < 67%)
        df_sparse = pd.DataFrame({
            "event_time": [pd.Timestamp("2026-01-01 12:15:00"), pd.Timestamp("2026-01-01 13:00:00")],
            "glucose_canonical_value": [90.0, np.nan],
        })
        res = gen.evaluate_window(df_sparse, index_time, window_minutes=60.0)
        assert res["hypo_status_60m"] == LabelStatus.INSUFFICIENT_OBSERVATION.value
        assert np.isnan(res["hypo_any_event_60m"])  # Must not claim 0!
