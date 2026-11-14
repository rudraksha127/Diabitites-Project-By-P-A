"""Unit tests for prospective CGM summary metrics (TIR, TBR, TAR, CV)."""

import numpy as np
import pandas as pd
import pytest

from mind_dm.labeling.cgm_summary_targets import CGMSummaryTargetGenerator
from mind_dm.labeling.task_contract import LabelStatus


class TestCGMSummaryTargets:
    def test_complete_summary_metrics(self):
        gen = CGMSummaryTargetGenerator(min_coverage_pct=70.0)
        index_time = pd.Timestamp("2026-01-01 12:00:00")

        # 2-hour window on 15m grid = 8 expected readings
        # 1 reading below (60), 6 readings in range (100, 110, 120, 130, 140, 150), 1 reading above (200)
        df_future = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=8, freq="15min"),
            "glucose_canonical_value": [60.0, 100.0, 110.0, 120.0, 130.0, 140.0, 150.0, 200.0],
        })

        res = gen.calculate_future_summary(df_future, index_time, window_hours=2.0)
        assert res["is_valid_2h"] is True
        assert np.isclose(res["future_tir_2h"], 75.0)  # 6 / 8 = 75%
        assert np.isclose(res["future_tbr_2h"], 12.5)  # 1 / 8 = 12.5%
        assert np.isclose(res["future_tar_2h"], 12.5)  # 1 / 8 = 12.5%
        assert res["future_cv_2h"] > 0.0
        assert res["summary_status_2h"] == LabelStatus.VALID_POSITIVE.value

    def test_coverage_gate_rejection(self):
        gen = CGMSummaryTargetGenerator(min_coverage_pct=70.0)
        index_time = pd.Timestamp("2026-01-01 12:00:00")

        # Only 4 readings in 2 hours = 50% coverage (< 70% threshold)
        df_sparse = pd.DataFrame({
            "event_time": pd.date_range("2026-01-01 12:15:00", periods=4, freq="30min"),
            "glucose_canonical_value": [100.0, 110.0, 120.0, 130.0],
        })

        res = gen.calculate_future_summary(df_future=df_sparse, index_time=index_time, window_hours=2.0)
        assert res["is_valid_2h"] is False
        assert np.isnan(res["future_tir_2h"])
        assert res["summary_status_2h"] == LabelStatus.INSUFFICIENT_OBSERVATION.value
