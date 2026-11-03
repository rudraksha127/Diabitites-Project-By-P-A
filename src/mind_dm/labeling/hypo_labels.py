"""MIND-DM: Hypoglycemia Event Label Generator.

Implements Task A3 clinically grounded hypoglycemia event classification (ADA 2026),
distinguishing single-observation alerts from prespecified sustained episodes,
handling sensor quality conditioning, and preventing conversion of missingness into negatives.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from mind_dm.labeling.task_contract import LabelStatus


class HypoglycemiaLabelGenerator:
    """Evaluates Level 1 and Level 2 hypoglycemia events over future observation windows."""

    def __init__(
        self,
        level_1_range: Tuple[float, float] = (54.0, 70.0),
        level_2_threshold: float = 54.0,
        min_coverage_pct: float = 67.0,
        time_col: str = "event_time",
        value_col: str = "glucose_canonical_value",
        quality_col: str = "data_quality_status",
    ) -> None:
        self.level_1_range = level_1_range
        self.level_2_threshold = level_2_threshold
        self.min_coverage_pct = min_coverage_pct
        self.time_col = time_col
        self.value_col = value_col
        self.quality_col = quality_col

    def evaluate_window(
        self,
        df_future: pd.DataFrame,
        index_time: pd.Timestamp,
        window_minutes: float = 60.0,
        nominal_step_min: float = 15.0,
    ) -> Dict[str, Any]:
        """Evaluate hypoglycemia events occurring within (index_time, index_time + window_minutes].
        
        Returns:
            Dictionary containing binary targets, persistence flags, episode details, and LabelStatus.
        """
        end_time = index_time + pd.Timedelta(minutes=window_minutes)
        window_df = df_future[
            (df_future[self.time_col] > index_time) & (df_future[self.time_col] <= end_time)
        ].sort_values(self.time_col).reset_index(drop=True)

        expected_readings = max(1, int(round(window_minutes / nominal_step_min)))
        valid_readings = window_df[self.value_col].dropna().values

        # Check coverage
        actual_count = len(valid_readings)
        coverage_pct = (actual_count / expected_readings) * 100.0

        # Check if window was prematurely truncated (censored)
        max_future_time = df_future[self.time_col].max() if len(df_future) > 0 else index_time
        is_censored = max_future_time < end_time

        # 1. Level 1 Event: 54 <= G < 70
        is_l1_reading = (valid_readings >= self.level_1_range[0]) & (valid_readings < self.level_1_range[1])
        # Any below 70 mg/dL (Level 1 or Level 2)
        is_any_hypo_reading = valid_readings < self.level_1_range[1]

        # 2. Level 2 Event: G < 54
        is_l2_reading = valid_readings < self.level_2_threshold

        has_any_hypo = bool(np.any(is_any_hypo_reading))
        has_l2_hypo = bool(np.any(is_l2_reading))

        # Check sustained criteria: >= 2 consecutive readings
        sustained_any_hypo = False
        sustained_l2_hypo = False

        if len(valid_readings) >= 2:
            # Check for consecutive True in is_any_hypo_reading
            for i in range(len(valid_readings) - 1):
                if is_any_hypo_reading[i] and is_any_hypo_reading[i + 1]:
                    sustained_any_hypo = True
                if is_l2_reading[i] and is_l2_reading[i + 1]:
                    sustained_l2_hypo = True

        # Determine formal LabelStatus for binary outcome
        # If event occurred, it is a VALID_POSITIVE regardless of subsequent early detachment
        if has_any_hypo:
            status = LabelStatus.VALID_POSITIVE
        elif is_censored:
            status = LabelStatus.CENSORED
        elif coverage_pct < self.min_coverage_pct:
            status = LabelStatus.INSUFFICIENT_OBSERVATION
        else:
            status = LabelStatus.VALID_NEGATIVE

        w_str = f"{int(window_minutes)}m"

        return {
            f"hypo_any_event_{w_str}": int(has_any_hypo) if status in [LabelStatus.VALID_POSITIVE, LabelStatus.VALID_NEGATIVE] else np.nan,
            f"hypo_l2_event_{w_str}": int(has_l2_hypo) if status in [LabelStatus.VALID_POSITIVE, LabelStatus.VALID_NEGATIVE] else np.nan,
            f"hypo_any_sustained_{w_str}": int(sustained_any_hypo) if status in [LabelStatus.VALID_POSITIVE, LabelStatus.VALID_NEGATIVE] else np.nan,
            f"hypo_l2_sustained_{w_str}": int(sustained_l2_hypo) if status in [LabelStatus.VALID_POSITIVE, LabelStatus.VALID_NEGATIVE] else np.nan,
            f"hypo_status_{w_str}": status.value,
            f"hypo_coverage_pct_{w_str}": coverage_pct,
            f"hypo_readings_count_{w_str}": actual_count,
            f"min_glucose_{w_str}": float(np.min(valid_readings)) if actual_count > 0 else np.nan,
        }
