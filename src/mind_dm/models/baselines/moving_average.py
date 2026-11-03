"""MIND-DM: Simple Moving Average Baseline Model.

Calculates the arithmetic average of glucose values over a specified
historical lookback window [t0 - W, t0].
"""

from typing import Any, Dict, Optional, Union
import numpy as np
import pandas as pd
from mind_dm.models.baselines.base import BaseBaselineModel


class MovingAverageBaseline(BaseBaselineModel):
    """Simple Moving Average baseline."""

    def __init__(
        self,
        window_size_points: Optional[int] = None,
        feature_col: str = "mean_glucose",
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            model_id="BASELINE_MOVING_AVERAGE",
            model_name="Simple Moving Average",
            config=config,
        )
        self.window_size_points = window_size_points
        self.feature_col = feature_col

    def fit(self, X: Union[np.ndarray, pd.DataFrame], y: Optional[Union[np.ndarray, pd.Series]] = None) -> "MovingAverageBaseline":
        self.is_fitted = True
        return self

    def predict(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        if isinstance(X, pd.DataFrame):
            if self.feature_col in X.columns:
                vals = X[self.feature_col].to_numpy(dtype=float)
            else:
                vals = X.mean(axis=1).to_numpy(dtype=float)
        elif isinstance(X, np.ndarray):
            if X.ndim == 1:
                vals = np.full_like(X, np.nanmean(X), dtype=float)
            elif X.ndim == 2:
                if self.window_size_points and self.window_size_points < X.shape[1]:
                    sub = X[:, -self.window_size_points :]
                else:
                    sub = X
                vals = np.nanmean(sub, axis=1)
            elif X.ndim == 3:
                sub = X[:, -self.window_size_points :, 0] if self.window_size_points else X[:, :, 0]
                vals = np.nanmean(sub, axis=1)
            else:
                raise ValueError(f"Unsupported array shape {X.shape}")
        else:
            raise TypeError(f"Unsupported input type {type(X)}")

        return np.nan_to_num(vals, nan=120.0)
