"""MIND-DM: Non-Interpolating Causal Future Target Extractor.

Extracts ground-truth future target observations respecting temporal tolerances,
prohibiting synthetic interpolation, and preserving target provenance.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from mind_dm.labeling.task_contract import LabelStatus


class FutureTargetExtractor:
    """Extracts ground-truth future targets without synthetic fabrication."""

    @staticmethod
    def extract_point_target(
        df_future: pd.DataFrame,
        index_time: pd.Timestamp,
        horizon_minutes: float,
        tolerance_minutes: float = 5.0,
        time_col: str = "event_time",
        value_col: str = "glucose_canonical_value",
    ) -> Dict[str, Any]:
        """Extract a single future target observation at index_time + horizon_minutes.
        
        Args:
            df_future: Observations occurring after index_time (t > index_time).
            index_time: Reference timestamp t0.
            horizon_minutes: Target horizon in minutes (e.g. 15.0, 30.0, 60.0).
            tolerance_minutes: Allowed deviation +/- delta around exact horizon.
            time_col: Name of datetime column.
            value_col: Name of numeric value column.
            
        Returns:
            Dictionary with target value, actual timestamp, delta minutes, and LabelStatus.
        """
        ideal_target_time = index_time + pd.Timedelta(minutes=horizon_minutes)
        min_allowed_time = ideal_target_time - pd.Timedelta(minutes=tolerance_minutes)
        max_allowed_time = ideal_target_time + pd.Timedelta(minutes=tolerance_minutes)

        # Filter candidate measurements within tolerance window
        candidates = df_future[
            (df_future[time_col] >= min_allowed_time) & (df_future[time_col] <= max_allowed_time)
        ].copy()

        # Remove NaNs from candidates (we only want observed readings)
        valid_candidates = candidates[candidates[value_col].notna()]

        if len(valid_candidates) == 0:
            # Check if telemetry exists beyond horizon (if not, censored; if yes, missing observation)
            max_future = df_future[time_col].max() if len(df_future) > 0 else index_time
            if max_future < ideal_target_time:
                status = LabelStatus.CENSORED
                reason = "Sensor session terminated before target horizon."
            else:
                status = LabelStatus.INSUFFICIENT_OBSERVATION
                reason = f"No valid observation recorded within +/- {tolerance_minutes}m tolerance."

            return {
                "target_value": np.nan,
                "target_time": None,
                "ideal_target_time": ideal_target_time,
                "horizon_minutes": horizon_minutes,
                "delta_error_minutes": np.nan,
                "label_status": status,
                "missing_reason": reason,
                "is_valid": False,
            }

        # Select candidate closest to ideal target timestamp
        valid_candidates["diff_sec"] = (
            valid_candidates[time_col] - ideal_target_time
        ).dt.total_seconds().abs()
        best_idx = valid_candidates["diff_sec"].idxmin()
        best_match = valid_candidates.loc[best_idx]

        actual_time = best_match[time_col]
        actual_val = float(best_match[value_col])
        diff_min = (actual_time - ideal_target_time).total_seconds() / 60.0

        return {
            "target_value": actual_val,
            "target_time": actual_time,
            "ideal_target_time": ideal_target_time,
            "horizon_minutes": horizon_minutes,
            "delta_error_minutes": diff_min,
            "label_status": LabelStatus.VALID_POSITIVE,  # Indicating valid continuous outcome
            "missing_reason": None,
            "is_valid": True,
        }

    @staticmethod
    def extract_trajectory_vector(
        df_future: pd.DataFrame,
        index_time: pd.Timestamp,
        horizons_minutes: List[float] = [15.0, 30.0, 45.0, 60.0],
        tolerance_minutes: float = 5.0,
        time_col: str = "event_time",
        value_col: str = "glucose_canonical_value",
    ) -> Dict[str, Any]:
        """Extract multi-step vector target for sequence forecasting."""
        values: List[float] = []
        actual_times: List[Optional[pd.Timestamp]] = []
        is_complete = True

        for h in horizons_minutes:
            res = FutureTargetExtractor.extract_point_target(
                df_future=df_future,
                index_time=index_time,
                horizon_minutes=h,
                tolerance_minutes=tolerance_minutes,
                time_col=time_col,
                value_col=value_col,
            )
            if not res["is_valid"]:
                is_complete = False
            values.append(res["target_value"])
            actual_times.append(res["target_time"])

        return {
            "trajectory_vector": np.array(values, dtype=np.float64),
            "actual_times": actual_times,
            "horizons_minutes": horizons_minutes,
            "is_complete": is_complete,
            "label_status": (
                LabelStatus.VALID_POSITIVE if is_complete else LabelStatus.INSUFFICIENT_OBSERVATION
            ),
        }
