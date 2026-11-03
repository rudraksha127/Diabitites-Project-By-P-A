"""MIND-DM: Fitted Transformation Pipeline Bundles.

Encapsulates complete sets of split-fitted scalers and encoders per track
to guarantee frozen, reproducible validation and test evaluation.
"""

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from mind_dm.data_engineering.normalization.scaling import SplitAwareScaler
from mind_dm.data_engineering.normalization.encoders import SplitAwareCategoricalEncoder


class TrackAFittedTransformers:
    """Manages frozen scalers for Track A CGM sequences."""

    def __init__(self, glucose_method: str = "ROBUST") -> None:
        self.glucose_scaler = SplitAwareScaler(method=glucose_method)
        self.log_delta_scaler = SplitAwareScaler(method="STANDARD")
        self.is_fitted = False

    def fit_train_data(self, df_train: pd.DataFrame, glucose_col: str = "glucose_canonical_value") -> "TrackAFittedTransformers":
        """Fit scalers strictly on training partition."""
        glucose_vals = df_train[glucose_col].to_numpy(dtype=np.float64)
        self.glucose_scaler.fit(glucose_vals)

        # Delta standardizer
        if "delta_minutes" in df_train.columns:
            deltas = df_train["delta_minutes"].to_numpy(dtype=np.float64)
            log_deltas = np.log1p(np.maximum(0.0, deltas))
            self.log_delta_scaler.fit(log_deltas)

        self.is_fitted = True
        return self

    def to_dict(self) -> Dict[str, Any]:
        """Serialize state."""
        return {
            "glucose_scaler": self.glucose_scaler.to_dict(),
            "log_delta_scaler": self.log_delta_scaler.to_dict() if self.log_delta_scaler.is_fitted else None,
            "is_fitted": self.is_fitted,
        }


class TrackBFittedTransformers:
    """Manages frozen scalers and encoders for Track B inpatient features."""

    def __init__(self) -> None:
        self.numeric_scalers: Dict[str, SplitAwareScaler] = {}
        self.categorical_encoders: Dict[str, SplitAwareCategoricalEncoder] = {}
        self.is_fitted = False

    def fit_train_data(
        self,
        df_train: pd.DataFrame,
        numeric_cols: List[str],
        categorical_cols: List[str],
    ) -> "TrackBFittedTransformers":
        """Fit all scalers and encoders on training partition."""
        for col in numeric_cols:
            if col in df_train.columns:
                scaler = SplitAwareScaler(method="STANDARD")
                scaler.fit(df_train[col].to_numpy(dtype=np.float64))
                self.numeric_scalers[col] = scaler

        for col in categorical_cols:
            if col in df_train.columns:
                encoder = SplitAwareCategoricalEncoder(mode="ONE_HOT")
                encoder.fit(df_train[col].values)
                self.categorical_encoders[col] = encoder

        self.is_fitted = True
        return self

    def to_dict(self) -> Dict[str, Any]:
        """Serialize state."""
        return {
            "numeric_scalers": {k: v.to_dict() for k, v in self.numeric_scalers.items()},
            "categorical_encoders": {k: v.to_dict() for k, v in self.categorical_encoders.items()},
            "is_fitted": self.is_fitted,
        }
