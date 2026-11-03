"""MIND-DM: Weighted Moving Average Baseline Model.

Applies exponentially decaying or linearly decreasing weights to historical
observations in lookback window [t0 - W, t0].
"""

from typing import Any, Dict, Optional, Union
import numpy as np
import pandas as pd
from mind_dm.models.baselines.base import BaseBaselineModel


class WeightedMovingAverageBaseline(BaseBaselineModel):
    """Weighted Moving Average baseline with exponential or linear decay."""

    def __init__(
        self,
        weighting_type: str = "exponential",
        decay_rate: float = 0.1,
        window_size_points: Optional[int] = 12,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            model_id="BASELINE_WEIGHTED_AVERAGE",
            model_name="Weighted Moving Average",
            config=config,
        )
        self.weighting_type = weighting_type
        self.decay_rate = decay_rate
        self.window_size_points = window_size_points

    def fit(self, X: Union[np.ndarray, pd.DataFrame], y: Optional[Union[np.ndarray, pd.Series]] = None) -> "WeightedMovingAverageBaseline":
        self.is_fitted = True
        return self

    def predict(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        if isinstance(X, pd.DataFrame):
            # If tabular summary features: weight last_glucose (70%) and mean_glucose (30%)
            if "last_glucose" in X.columns and "mean_glucose" in X.columns:
                last_g = X["last_glucose"].to_numpy(dtype=float)
                mean_g = X["mean_glucose"].to_numpy(dtype=float)
                preds = 0.70 * last_g + 0.30 * mean_g
            elif "last_glucose" in X.columns:
                preds = X["last_glucose"].to_numpy(dtype=float)
            else:
                preds = X.mean(axis=1).to_numpy(dtype=float)
            return np.nan_to_num(preds, nan=120.0)

        elif isinstance(X, np.ndarray):
            if X.ndim == 2:
                seq = X if not self.window_size_points else X[:, -self.window_size_points :]
            elif X.ndim == 3:
                seq = X[:, :, 0] if not self.window_size_points else X[:, -self.window_size_points :, 0]
            else:
                raise ValueError(f"Unsupported array shape {X.shape}")

            n_samples, seq_len = seq.shape
            if self.weighting_type == "exponential":
                # weights: exp(-decay * (seq_len - 1 - i))
                indices = np.arange(seq_len)
                weights = np.exp(-self.decay_rate * (seq_len - 1 - indices))
            else:
                # linear
                weights = np.arange(1, seq_len + 1, dtype=float)

            weights = weights / np.sum(weights)

            # Compute weighted sum handling potential NaNs
            preds = np.zeros(n_samples, dtype=float)
            for i in range(n_samples):
                row = seq[i]
                mask = ~np.isnan(row)
                if np.sum(mask) == 0:
                    preds[i] = 120.0
                else:
                    w = weights[mask]
                    w = w / np.sum(w)
                    preds[i] = np.sum(row[mask] * w)

            return preds
        else:
            raise TypeError(f"Unsupported input type {type(X)}")
