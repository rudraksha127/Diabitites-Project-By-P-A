"""Unit tests for hyperglycemia event label generation and persistence criteria."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.labeling.hyper_labels import HyperglycemiaLabelGenerator
from mind_dm.labeling.task_contract import LabelStatus


class TestHyperglycemiaLabels:
    def test_ada_hyperglycemia_boundaries(self):
        gen = HyperglycemiaLabelGenerator()
        index_time = pd.Timestamp("2026-01-01 12:00:00")

        # 1. Exactly 180.0 mg/dL is within target range (NOT hyperglycemia above range)
        df_180 = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=4, freq="15min"),
            "glucose_canonical_value": [180.0, 160.0, 150.0, 140.0],
        })
        res_180 = gen.evaluate_window(df_180, index_time, window_minutes=60.0)
        assert res_180["hyper_l1_event_60m"] == 0
        assert res_180["hyper_l2_event_60m"] == 0
        assert res_180["hyper_status_60m"] == LabelStatus.VALID_NEGATIVE.value

        # 2. Level 1: 180.1 mg/dL is Above Range
        df_180_1 = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=4, freq="15min"),
            "glucose_canonical_value": [180.1, 160.0, 150.0, 140.0],
        })
        res_180_1 = gen.evaluate_window(df_180_1, index_time, window_minutes=60.0)
        assert res_180_1["hyper_l1_event_60m"] == 1
        assert res_180_1["hyper_l2_event_60m"] == 0

        # 3. Level 2: 250.0 is Level 1, 250.1 is Level 2 (Markedly elevated)
        df_250 = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=4, freq="15min"),
            "glucose_canonical_value": [250.0, 160.0, 150.0, 140.0],
        })
        assert gen.evaluate_window(df_250, index_time, window_minutes=60.0)["hyper_l2_event_60m"] == 0

        df_251 = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=4, freq="15min"),
            "glucose_canonical_value": [250.1, 160.0, 150.0, 140.0],
        })
        assert gen.evaluate_window(df_251, index_time, window_minutes=60.0)["hyper_l2_event_60m"] == 1

    def test_single_vs_sustained_hyperglycemia(self):
        gen = HyperglycemiaLabelGenerator()
        index_time = pd.Timestamp("2026-01-01 12:00:00")

        # Transient postprandial spike (single reading > 180)
        df_single = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=4, freq="15min"),
            "glucose_canonical_value": [195.0, 160.0, 150.0, 140.0],
        })
        res_s = gen.evaluate_window(df_single, index_time, window_minutes=60.0)
        assert res_s["hyper_l1_event_60m"] == 1
        assert res_s["hyper_l1_sustained_60m"] == 0

        # Sustained hyperglycemia (>= 2 consecutive readings > 180)
        df_sust = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=4, freq="15min"),
            "glucose_canonical_value": [195.0, 210.0, 160.0, 140.0],
        })
        res_sust = gen.evaluate_window(df_sust, index_time, window_minutes=60.0)
        assert res_sust["hyper_l1_event_60m"] == 1
        assert res_sust["hyper_l1_sustained_60m"] == 1
