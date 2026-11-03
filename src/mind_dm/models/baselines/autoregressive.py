"""MIND-DM: Autoregressive AR(p) Baseline Model.

Fits a linear autoregressive model y_t = c + sum_{i=1}^p phi_i * y_{t-i}
using ordinary least squares on lagged historical steps.
"""

from typing import Any, Dict, Optional, Union
import numpy as np
import pandas as pd
from mind_dm.models.baselines.base import BaseBaselineModel


class AutoregressiveBaseline(BaseBaselineModel):
    """Autoregressive AR(p) time-series forecasting baseline."""

    def __init__(
        self,
        order_p: int = 4,
        fit_intercept: bool = True,
        min_clamp_mgdl: float = 20.0,
        max_clamp_mgdl: float = 600.0,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            model_id="BASELINE_AUTOREGRESSIVE",
            model_name=f"Autoregressive AR({order_p}) Model",
            config=config,
        )
        self.order_p = int(order_p)
        self.fit_intercept = fit_intercept
        self.min_clamp_mgdl = min_clamp_mgdl
        self.max_clamp_mgdl = max_clamp_mgdl
        self.coefficients: Optional[np.ndarray] = None
        self.intercept: float = 0.0

    def _extract_lags(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        """Extract the most recent p lagged steps."""
        if isinstance(X, pd.DataFrame):
            # If tabular features contain last p lags or summary
            num_cols = X.select_dtypes(include=[np.number]).columns
            arr = X[num_cols].to_numpy(dtype=float)
            if arr.shape[1] >= self.order_p:
                return arr[:, -self.order_p :]
            else:
                # Pad with first column if fewer than p
                pad = np.repeat(arr[:, :1], self.order_p - arr.shape[1], axis=1)
                return np.hstack([pad, arr])
        elif isinstance(X, np.ndarray):
            if X.ndim == 2:
                seq = X
            elif X.ndim == 3:
                seq = X[:, :, 0]
            else:
                raise ValueError(f"Unsupported array shape {X.shape}")

            if seq.shape[1] >= self.order_p:
                return seq[:, -self.order_p :]
            else:
                pad = np.repeat(seq[:, :1], self.order_p - seq.shape[1], axis=1)
                return np.hstack([pad, seq])
        else:
            raise TypeError(f"Unsupported input type {type(X)}")

    def fit(self, X: Union[np.ndarray, pd.DataFrame], y: Optional[Union[np.ndarray, pd.Series]] = None) -> "AutoregressiveBaseline":
        if y is None:
            raise ValueError("AutoregressiveBaseline requires target y for supervised training.")

        Lags = self._extract_lags(X)
        y_arr = np.asarray(y, dtype=float)

        # Remove rows where target or any lag is NaN
        valid_mask = (~np.isnan(y_arr)) & (~np.isnan(Lags).any(axis=1))
        if np.sum(valid_mask) < (self.order_p + 2):
            # Fallback to persistence default
            self.coefficients = np.zeros(self.order_p)
            self.coefficients[-1] = 1.0
            self.intercept = 0.0
            self.is_fitted = True
            return self

        Lags_clean = Lags[valid_mask]
        y_clean = y_arr[valid_mask]

        if self.fit_intercept:
            Design = np.hstack([np.ones((Lags_clean.shape[0], 1)), Lags_clean])
            # Solve normal equations via SVD/lstsq
            params, _, _, _ = np.linalg.lstsq(Design, y_clean, rcond=None)
            self.intercept = float(params[0])
            self.coefficients = params[1:]
        else:
            self.intercept = 0.0
            params, _, _, _ = np.linalg.lstsq(Lags_clean, y_clean, rcond=None)
            self.coefficients = params

        self.is_fitted = True
        return self

    def predict(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        if not self.is_fitted or self.coefficients is None:
            raise RuntimeError("Model must be fitted before calling predict.")

        Lags = self._extract_lags(X)
        # Handle remaining NaNs in lags by replacing with column mean or last valid
        clean_lags = np.nan_to_num(Lags, nan=120.0)

        preds = self.intercept + np.dot(clean_lags, self.coefficients)
        clipped_preds = np.clip(preds, self.min_clamp_mgdl, self.max_clamp_mgdl)
        return np.nan_to_num(clipped_preds, nan=120.0)
