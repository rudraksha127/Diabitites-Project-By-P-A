"""MIND-DM: Last-Value Persistence Baseline Model.

Predicts future glucose values as the most recently observed valid measurement
at prediction index time t0.
"""

from typing import Any, Dict, Optional, Union
import numpy as np
import pandas as pd
from mind_dm.models.baselines.base import BaseBaselineModel


class LastValuePersistence(BaseBaselineModel):
    """Last-Value Persistence baseline for prospective time-series forecasting."""

    def __init__(self, feature_col: str = "last_glucose", config: Optional[Dict[str, Any]] = None):
        super().__init__(
            model_id="BASELINE_PERSISTENCE",
            model_name="Last-Value Persistence",
            config=config,
        )
        self.feature_col = feature_col

    def fit(self, X: Union[np.ndarray, pd.DataFrame], y: Optional[Union[np.ndarray, pd.Series]] = None) -> "LastValuePersistence":
        """Persistence requires no parameter estimation, marked as fitted immediately."""
        self.is_fitted = True
        return self

    def predict(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        """Extract and return the most recent observation."""
        if isinstance(X, pd.DataFrame):
            if self.feature_col in X.columns:
                vals = X[self.feature_col].to_numpy(dtype=float)
            else:
                # Fallback to the last numeric column
                vals = X.iloc[:, -1].to_numpy(dtype=float)
        elif isinstance(X, np.ndarray):
            if X.ndim == 1:
                vals = X.astype(float)
            elif X.ndim == 2:
                # Last column along sequence or feature dimension
                vals = X[:, -1].astype(float)
            elif X.ndim == 3:
                vals = X[:, -1, 0].astype(float)
            else:
                raise ValueError(f"Unsupported array shape {X.shape}")
        else:
            raise TypeError(f"Unsupported input type {type(X)}")

        return np.nan_to_num(vals, nan=120.0)
