"""MIND-DM: Future CGM Summary Target Generator.

Implements Task A5 multi-output estimation for future Time-In-Range (TIR),
Time-Below-Range (TBR), Time-Above-Range (TAR), and Glycemic CV,
enforcing minimum observation coverage thresholds (>= 70%).
"""

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from mind_dm.labeling.task_contract import LabelStatus


class CGMSummaryTargetGenerator:
    """Calculates future summary metrics over prospective evaluation windows."""

    def __init__(
        self,
        min_coverage_pct: float = 70.0,
        time_col: str = "event_time",
        value_col: str = "glucose_canonical_value",
    ) -> None:
        self.min_coverage_pct = min_coverage_pct
        self.time_col = time_col
        self.value_col = value_col

    def calculate_future_summary(
        self,
        df_future: pd.DataFrame,
        index_time: pd.Timestamp,
        window_hours: float = 2.0,
        nominal_step_min: float = 15.0,
    ) -> Dict[str, Any]:
        """Calculate TIR, TBR, TAR, and CV over (index_time, index_time + window_hours]."""
        end_time = index_time + pd.Timedelta(hours=window_hours)
        window_df = df_future[
            (df_future[self.time_col] > index_time) & (df_future[self.time_col] <= end_time)
        ]

        expected_count = max(1, int(round((window_hours * 60.0) / nominal_step_min)))
        valid_vals = window_df[self.value_col].dropna().values
        actual_count = len(valid_vals)

        coverage_pct = (actual_count / expected_count) * 100.0
        h_str = f"{int(window_hours)}h"

        if coverage_pct < self.min_coverage_pct or actual_count < 2:
            return {
                f"future_tir_{h_str}": np.nan,
                f"future_tbr_{h_str}": np.nan,
                f"future_tar_{h_str}": np.nan,
                f"future_cv_{h_str}": np.nan,
                f"future_mean_{h_str}": np.nan,
                f"summary_status_{h_str}": LabelStatus.INSUFFICIENT_OBSERVATION.value,
                f"coverage_pct_{h_str}": coverage_pct,
                f"is_valid_{h_str}": False,
            }

        mean_val = float(np.mean(valid_vals))
        std_val = float(np.std(valid_vals))
        cv_val = (std_val / mean_val * 100.0) if mean_val > 0 else 0.0

        n = len(valid_vals)
        tir = float(np.sum((valid_vals >= 70.0) & (valid_vals <= 180.0)) / n * 100.0)
        tbr = float(np.sum(valid_vals < 70.0) / n * 100.0)
        tar = float(np.sum(valid_vals > 180.0) / n * 100.0)

        return {
            f"future_tir_{h_str}": tir,
            f"future_tbr_{h_str}": tbr,
            f"future_tar_{h_str}": tar,
            f"future_cv_{h_str}": cv_val,
            f"future_mean_{h_str}": mean_val,
            f"summary_status_{h_str}": LabelStatus.VALID_POSITIVE.value,
            f"coverage_pct_{h_str}": coverage_pct,
            f"is_valid_{h_str}": True,
        }
