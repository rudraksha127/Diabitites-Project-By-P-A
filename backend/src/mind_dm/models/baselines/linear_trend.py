"""MIND-DM: Linear Trend Extrapolation Baseline Model.

Estimates local historical rate of change (slope) and extrapolates linearly
to approved prospective prediction horizon t0 + H, bounded by physiological limits.
"""

from typing import Any, Dict, Optional, Union
import numpy as np
import pandas as pd
from mind_dm.models.baselines.base import BaseBaselineModel


class LinearTrendExtrapolation(BaseBaselineModel):
    """Linear Trend Extrapolation baseline with physiological bounding."""

    def __init__(
        self,
        horizon_minutes: float = 30.0,
        sampling_interval_minutes: float = 5.0,
        trend_window_points: int = 6,  # Trailing 30 minutes (6 steps @ 5m)
        min_clamp_mgdl: float = 20.0,
        max_clamp_mgdl: float = 600.0,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            model_id="BASELINE_LINEAR_TREND",
            model_name="Linear Trend Extrapolation",
            config=config,
        )
        self.horizon_minutes = float(horizon_minutes)
        self.sampling_interval_minutes = float(sampling_interval_minutes)
        self.trend_window_points = trend_window_points
        self.min_clamp_mgdl = min_clamp_mgdl
        self.max_clamp_mgdl = max_clamp_mgdl

    def fit(self, X: Union[np.ndarray, pd.DataFrame], y: Optional[Union[np.ndarray, pd.Series]] = None) -> "LinearTrendExtrapolation":
        self.is_fitted = True
        return self

    def predict(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        if isinstance(X, pd.DataFrame):
            # If tabular features contain last_glucose and either slope or rate of change
            if "last_glucose" in X.columns:
                last_g = X["last_glucose"].to_numpy(dtype=float)
                # Check for slope / rate of change column
                if "slope_glucose" in X.columns:
                    slope = X["slope_glucose"].to_numpy(dtype=float)  # mg/dL/min
                elif "mean_rate_of_change" in X.columns:
                    slope = X["mean_rate_of_change"].to_numpy(dtype=float)
                elif "median_glucose" in X.columns:
                    # Estimate approximate 30m trend from difference between last and median
                    slope = (last_g - X["median_glucose"].to_numpy(dtype=float)) / 30.0
                else:
                    slope = np.zeros_like(last_g)

                # Extrapolate: last_g + slope * horizon_minutes
                preds = last_g + slope * self.horizon_minutes
            else:
                preds = X.iloc[:, -1].to_numpy(dtype=float)

        elif isinstance(X, np.ndarray):
            if X.ndim == 2:
                seq = X
            elif X.ndim == 3:
                seq = X[:, :, 0]
            else:
                raise ValueError(f"Unsupported array shape {X.shape}")

            n_samples, seq_len = seq.shape
            k = min(self.trend_window_points, seq_len)
            sub_seq = seq[:, -k:]

            # Time grid in minutes for trailing k points
            t_grid = np.arange(k) * self.sampling_interval_minutes
            target_t = t_grid[-1] + self.horizon_minutes

            preds = np.zeros(n_samples, dtype=float)
            for i in range(n_samples):
                y_pts = sub_seq[i]
                valid = ~np.isnan(y_pts)
                if np.sum(valid) >= 2:
                    t_val = t_grid[valid]
                    y_val = y_pts[valid]
                    # Fit line: y = m*t + c
                    m, c = np.polyfit(t_val, y_val, 1)
                    val = m * target_t + c
                elif np.sum(valid) == 1:
                    val = y_pts[valid][0]
                else:
                    val = 120.0
                preds[i] = val
        else:
            raise TypeError(f"Unsupported input type {type(X)}")

        # Enforce strict physiological bounds
        clipped_preds = np.clip(preds, self.min_clamp_mgdl, self.max_clamp_mgdl)
        return np.nan_to_num(clipped_preds, nan=120.0)
