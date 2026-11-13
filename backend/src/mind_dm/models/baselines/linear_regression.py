"""MIND-DM: Linear Regression Baseline Model.

Ordinary Least Squares Multiple Linear Regression fitted on tabular clinical features.
"""

from typing import Any, Dict, Optional, Union
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from mind_dm.models.baselines.base import BaseBaselineModel


class LinearRegressionBaseline(BaseBaselineModel):
    """Multiple Linear Regression baseline using Scikit-Learn."""

    def __init__(
        self,
        fit_intercept: bool = True,
        min_clamp: Optional[float] = 20.0,
        max_clamp: Optional[float] = 600.0,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            model_id="BASELINE_LINEAR_REGRESSION",
            model_name="Multiple Linear Regression",
            config=config,
        )
        self.fit_intercept = fit_intercept
        self.min_clamp = min_clamp
        self.max_clamp = max_clamp
        self.model = LinearRegression(fit_intercept=fit_intercept)
        self.feature_names: Optional[list] = None

    def fit(self, X: Union[np.ndarray, pd.DataFrame], y: Union[np.ndarray, pd.Series]) -> "LinearRegressionBaseline":
        if isinstance(X, pd.DataFrame):
            self.feature_names = list(X.columns)
            X_arr = X.to_numpy(dtype=float)
        else:
            X_arr = np.asarray(X, dtype=float)

        y_arr = np.asarray(y, dtype=float)
        valid = (~np.isnan(y_arr)) & (~np.isnan(X_arr).any(axis=1))
        if np.sum(valid) == 0:
            raise ValueError("No valid training samples available after NaN filtering.")

        self.model.fit(X_arr[valid], y_arr[valid])
        self.is_fitted = True
        return self

    def predict(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Model must be fitted before predict.")
        X_arr = X.to_numpy(dtype=float) if isinstance(X, pd.DataFrame) else np.asarray(X, dtype=float)
        clean_X = np.nan_to_num(X_arr, nan=0.0)
        preds = self.model.predict(clean_X)
        if self.min_clamp is not None and self.max_clamp is not None:
            preds = np.clip(preds, self.min_clamp, self.max_clamp)
        return preds
