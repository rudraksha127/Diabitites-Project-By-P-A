"""MIND-DM: Hyperglycemia Event Label Generator.

Implements Task A4 clinically grounded hyperglycemia event classification (ADA 2026),
distinguishing Above Range (>180 mg/dL) from Markedly Elevated (>250 mg/dL) episodes,
evaluating sustained criteria, and enforcing negative label integrity.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from mind_dm.labeling.task_contract import LabelStatus


class HyperglycemiaLabelGenerator:
    """Evaluates Level 1 (>180 mg/dL) and Level 2 (>250 mg/dL) hyperglycemia events."""

    def __init__(
        self,
        level_1_threshold: float = 180.0,
        level_2_threshold: float = 250.0,
        min_coverage_pct: float = 67.0,
        time_col: str = "event_time",
        value_col: str = "glucose_canonical_value",
    ) -> None:
        self.level_1_threshold = level_1_threshold
        self.level_2_threshold = level_2_threshold
        self.min_coverage_pct = min_coverage_pct
        self.time_col = time_col
        self.value_col = value_col

    def evaluate_window(
        self,
        df_future: pd.DataFrame,
        index_time: pd.Timestamp,
        window_minutes: float = 60.0,
        nominal_step_min: float = 15.0,
    ) -> Dict[str, Any]:
        """Evaluate hyperglycemia events occurring within (index_time, index_time + window_minutes]."""
        end_time = index_time + pd.Timedelta(minutes=window_minutes)
        window_df = df_future[
            (df_future[self.time_col] > index_time) & (df_future[self.time_col] <= end_time)
        ].sort_values(self.time_col).reset_index(drop=True)

        expected_readings = max(1, int(round(window_minutes / nominal_step_min)))
        valid_readings = window_df[self.value_col].dropna().values

        actual_count = len(valid_readings)
        coverage_pct = (actual_count / expected_readings) * 100.0

        max_future_time = df_future[self.time_col].max() if len(df_future) > 0 else index_time
        is_censored = max_future_time < end_time

        # 1. Level 1 Event: G > 180
        is_l1_reading = valid_readings > self.level_1_threshold
        # 2. Level 2 Event: G > 250
        is_l2_reading = valid_readings > self.level_2_threshold

        has_l1_hyper = bool(np.any(is_l1_reading))
        has_l2_hyper = bool(np.any(is_l2_reading))

        sustained_l1_hyper = False
        sustained_l2_hyper = False

        if len(valid_readings) >= 2:
            for i in range(len(valid_readings) - 1):
                if is_l1_reading[i] and is_l1_reading[i + 1]:
                    sustained_l1_hyper = True
                if is_l2_reading[i] and is_l2_reading[i + 1]:
                    sustained_l2_hyper = True

        if has_l1_hyper:
            status = LabelStatus.VALID_POSITIVE
        elif is_censored:
            status = LabelStatus.CENSORED
        elif coverage_pct < self.min_coverage_pct:
            status = LabelStatus.INSUFFICIENT_OBSERVATION
        else:
            status = LabelStatus.VALID_NEGATIVE

        w_str = f"{int(window_minutes)}m"

        return {
            f"hyper_l1_event_{w_str}": int(has_l1_hyper) if status in [LabelStatus.VALID_POSITIVE, LabelStatus.VALID_NEGATIVE] else np.nan,
            f"hyper_l2_event_{w_str}": int(has_l2_hyper) if status in [LabelStatus.VALID_POSITIVE, LabelStatus.VALID_NEGATIVE] else np.nan,
            f"hyper_l1_sustained_{w_str}": int(sustained_l1_hyper) if status in [LabelStatus.VALID_POSITIVE, LabelStatus.VALID_NEGATIVE] else np.nan,
            f"hyper_l2_sustained_{w_str}": int(sustained_l2_hyper) if status in [LabelStatus.VALID_POSITIVE, LabelStatus.VALID_NEGATIVE] else np.nan,
            f"hyper_status_{w_str}": status.value,
            f"hyper_coverage_pct_{w_str}": coverage_pct,
            f"hyper_readings_count_{w_str}": actual_count,
            f"max_glucose_{w_str}": float(np.max(valid_readings)) if actual_count > 0 else np.nan,
        }
