"""MIND-DM: Base Class for Statistical Baseline Models.

Provides unified abstract interface for fitting, prediction,
serialization, and parameter inspection across Track A and Track B.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, Optional, Union
import joblib
import numpy as np
import pandas as pd


class BaseBaselineModel(ABC):
    """Abstract base class for all statistical baseline models in MIND-DM."""

    def __init__(self, model_id: str, model_name: str, config: Optional[Dict[str, Any]] = None):
        self.model_id = model_id
        self.model_name = model_name
        self.config = config or {}
        self.is_fitted = False

    @abstractmethod
    def fit(self, X: Union[np.ndarray, pd.DataFrame], y: Optional[Union[np.ndarray, pd.Series]] = None) -> "BaseBaselineModel":
        """Fit baseline model on training data strictly."""
        pass

    @abstractmethod
    def predict(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        """Generate point predictions for given inputs."""
        pass

    def predict_proba(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        """Generate predicted probabilities for classification models."""
        raise NotImplementedError(f"predict_proba is not supported by {self.model_name}")

    def save(self, filepath: Union[str, Path]) -> Path:
        """Serialize model artifact to disk."""
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, path)
        return path

    @classmethod
    def load(cls, filepath: Union[str, Path]) -> "BaseBaselineModel":
        """Deserialize model artifact from disk."""
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Model artifact not found at {path}")
        return joblib.load(path)
