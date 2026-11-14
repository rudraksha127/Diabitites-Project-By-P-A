"""MIND-DM: Biomedical Signal Descriptors Module.

Computes mathematical, statistical, and dynamical descriptors from continuous
and irregularly sampled physiological observations.
"""

from typing import Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


class SignalDescriptorExtractor:
    """Extracts local mathematical and dynamical descriptors across physiological signals."""

    @staticmethod
    def calculate_time_normalized_rate_of_change(
        values: np.ndarray,
        timestamps: Union[List[pd.Timestamp], pd.Series, np.ndarray],
        time_unit: str = "minutes",
    ) -> np.ndarray:
        """Calculate first-order time-normalized rate of change: ROC = Delta(x) / Delta(t).
        
        Args:
            values: Array of numeric observations (e.g. glucose in mg/dL).
            timestamps: Array or Series of chronological datetimes.
            time_unit: 'minutes', 'hours', or 'seconds'.
            
        Returns:
            Float array of rate-of-change values (index 0 is 0.0).
        """
        n = len(values)
        roc = np.zeros(n, dtype=np.float64)
        if n <= 1:
            return roc

        dt_series = pd.Series(pd.to_datetime(timestamps))
        diff_sec = dt_series.diff().dt.total_seconds().fillna(0.0).to_numpy(copy=True)
        diff_val = np.diff(values, prepend=values[0])

        divisors = {"seconds": 1.0, "minutes": 60.0, "hours": 3600.0}
        divisor = divisors.get(time_unit, 60.0)

        dt_units = diff_sec / divisor

        for i in range(1, n):
            if dt_units[i] > 1e-4:
                roc[i] = diff_val[i] / dt_units[i]
            else:
                roc[i] = 0.0  # Immediate microsecond repeat or zero interval

        return roc

    @staticmethod
    def calculate_second_difference_curvature(
        values: np.ndarray,
        timestamps: Union[List[pd.Timestamp], pd.Series, np.ndarray],
        time_unit: str = "minutes",
    ) -> np.ndarray:
        """Calculate discrete second-order rate of change (acceleration/curvature)."""
        n = len(values)
        curv = np.zeros(n, dtype=np.float64)
        if n <= 2:
            return curv

        roc = SignalDescriptorExtractor.calculate_time_normalized_rate_of_change(
            values, timestamps, time_unit=time_unit
        )
        dt_series = pd.Series(pd.to_datetime(timestamps))
        diff_sec = dt_series.diff().dt.total_seconds().fillna(0.0).to_numpy(copy=True)
        divisors = {"seconds": 1.0, "minutes": 60.0, "hours": 3600.0}
        dt_units = diff_sec / divisors.get(time_unit, 60.0)

        for i in range(2, n):
            dt_avg = 0.5 * (dt_units[i] + dt_units[i - 1])
            if dt_avg > 1e-4:
                curv[i] = (roc[i] - roc[i - 1]) / dt_avg

        return curv

    @staticmethod
    def extract_neighborhood_descriptors(
        values: np.ndarray,
        center_idx: int,
        window_size: int = 7,
    ) -> Dict[str, float]:
        """Compute robust descriptive statistics within a symmetric or causal neighborhood."""
        n = len(values)
        half_win = window_size // 2
        start_idx = max(0, center_idx - half_win)
        end_idx = min(n, center_idx + half_win + 1)
        sub_vals = values[start_idx:end_idx]
        valid_vals = sub_vals[~np.isnan(sub_vals)]

        if len(valid_vals) == 0:
            return {
                "mean": np.nan,
                "median": np.nan,
                "mad": np.nan,
                "std": np.nan,
                "range": np.nan,
                "iqr": np.nan,
            }

        med = float(np.median(valid_vals))
        mad = float(np.median(np.abs(valid_vals - med)))
        std = float(np.std(valid_vals)) if len(valid_vals) > 1 else 0.0
        val_range = float(np.max(valid_vals) - np.min(valid_vals))
        q75, q25 = np.percentile(valid_vals, [75, 25]) if len(valid_vals) >= 4 else (med, med)

        return {
            "mean": float(np.mean(valid_vals)),
            "median": med,
            "mad": mad,
            "std": std,
            "range": val_range,
            "iqr": float(q75 - q25),
        }
