"""MIND-DM: Normalization & Scaling Module.

Provides fitted statistical scalers strictly trained on development/training partitions
without leaking validation or test distributions.
"""

from typing import Any, Dict, Optional, Tuple, Union
import numpy as np


class SplitAwareScaler:
    """Base class for scalers fitted strictly on training data."""

    def __init__(self, method: str = "ROBUST") -> None:
        self.method = method.upper()
        self.is_fitted = False
        self.params: Dict[str, Any] = {}

    def fit(self, values: np.ndarray) -> "SplitAwareScaler":
        """Fit scaler parameters on training data array."""
        clean_vals = values[~np.isnan(values)]
        if len(clean_vals) == 0:
            raise ValueError("Cannot fit scaler on empty or entirely NaN array.")

        if self.method == "ROBUST":
            median = float(np.median(clean_vals))
            q75, q25 = np.percentile(clean_vals, [75, 25])
            iqr = float(q75 - q25)
            scale = iqr if iqr > 1e-4 else 1.0
            self.params = {"center": median, "scale": scale, "median": median, "iqr": iqr}

        elif self.method == "STANDARD":
            mean = float(np.mean(clean_vals))
            std = float(np.std(clean_vals))
            scale = std if std > 1e-4 else 1.0
            self.params = {"center": mean, "scale": scale, "mean": mean, "std": std}

        elif self.method == "MINMAX":
            v_min = float(np.min(clean_vals))
            v_max = float(np.max(clean_vals))
            scale = (v_max - v_min) if (v_max - v_min) > 1e-4 else 1.0
            self.params = {"min": v_min, "max": v_max, "center": v_min, "scale": scale}

        else:
            raise ValueError(f"Unsupported scaling method: {self.method}")

        self.is_fitted = True
        return self

    def transform(self, values: np.ndarray) -> np.ndarray:
        """Apply fitted scaling parameters to an array."""
        if not self.is_fitted:
            raise RuntimeError("SplitAwareScaler must be fitted before transforming data.")

        scaled = values.copy().astype(np.float64)
        valid_mask = ~np.isnan(scaled)

        center = self.params["center"]
        scale = self.params["scale"]

        scaled[valid_mask] = (scaled[valid_mask] - center) / scale
        return scaled

    def inverse_transform(self, scaled_values: np.ndarray) -> np.ndarray:
        """Invert scaling back to original canonical units."""
        if not self.is_fitted:
            raise RuntimeError("SplitAwareScaler must be fitted before inverse transforming.")

        orig = scaled_values.copy().astype(np.float64)
        valid_mask = ~np.isnan(orig)

        center = self.params["center"]
        scale = self.params["scale"]

        orig[valid_mask] = (orig[valid_mask] * scale) + center
        return orig

    def to_dict(self) -> Dict[str, Any]:
        """Serialize fitted parameters."""
        return {
            "method": self.method,
            "is_fitted": self.is_fitted,
            "params": self.params,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SplitAwareScaler":
        """Reconstruct scaler from dictionary."""
        scaler = cls(method=data["method"])
        scaler.is_fitted = data["is_fitted"]
        scaler.params = data["params"]
        return scaler
