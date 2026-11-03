"""MIND-DM: Abstract Base Class for Tree-Based Gradient Boosting Models.

Provides unified interface for XGBoost, CatBoost, and LightGBM across regression
and classification tasks, ensuring consistent feature contracts, early stopping,
feature importance extraction, and artifact serialization.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
import joblib
import numpy as np
import pandas as pd


class BaseBoostingModel(ABC):
    """Abstract base class for XGBoost, CatBoost, and LightGBM implementations."""

    def __init__(
        self,
        model_family: str,
        task_type: str,
        model_name: str,
        hyperparameters: Optional[Dict[str, Any]] = None,
    ):
        self.model_family = model_family  # 'xgboost', 'catboost', 'lightgbm'
        self.task_type = task_type        # 'regression', 'classification'
        self.model_name = model_name
        self.hyperparameters = hyperparameters or {}
        self.model: Any = None
        self.feature_names_: List[str] = []
        self.feature_importances_: Dict[str, float] = {}
        self.is_fitted: bool = False
        self.categorical_features_: List[str] = []

    def _prepare_inputs(
        self, X: Union[np.ndarray, pd.DataFrame]
    ) -> Tuple[np.ndarray, List[str]]:
        """Normalize inputs to NumPy array and extract or validate feature names."""
        if isinstance(X, pd.DataFrame):
            feature_names = list(X.columns)
            arr = X.to_numpy(dtype=float)
        elif isinstance(X, np.ndarray):
            if not self.feature_names_:
                feature_names = [f"feature_{i}" for i in range(X.shape[1])]
            else:
                feature_names = self.feature_names_
            arr = np.asarray(X, dtype=float)
        else:
            raise TypeError(f"Unsupported input type {type(X)}")

        return arr, feature_names

    @abstractmethod
    def fit(
        self,
        X: Union[np.ndarray, pd.DataFrame],
        y: Union[np.ndarray, pd.Series],
        eval_set: Optional[List[Tuple[Union[np.ndarray, pd.DataFrame], Union[np.ndarray, pd.Series]]]] = None,
        early_stopping_rounds: Optional[int] = None,
    ) -> "BaseBoostingModel":
        """Fit gradient boosting model on training partition."""
        pass

    @abstractmethod
    def predict(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        """Generate point predictions for given inputs."""
        pass

    def predict_proba(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        """Generate predicted class probabilities (classification only)."""
        if self.task_type != "classification":
            raise NotImplementedError(f"predict_proba is not supported for {self.task_type} tasks.")
        raise NotImplementedError("Subclass must implement predict_proba.")

    def get_feature_importance_dict(self) -> Dict[str, float]:
        """Return dictionary mapping feature name to normalized importance score."""
        if not self.is_fitted:
            raise RuntimeError("Model must be fitted before retrieving feature importances.")
        return dict(self.feature_importances_)

    def save(self, filepath: Union[str, Path]) -> Path:
        """Serialize model artifact to disk."""
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, path)
        return path

    @classmethod
    def load(cls, filepath: Union[str, Path]) -> "BaseBoostingModel":
        """Deserialize model artifact from disk."""
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Model artifact not found at {path}")
        return joblib.load(path)
