"""
MIND-DM Boosting Training Interface
Prompt 17/54: Standalone training utility for gradient boosting models with
early stopping, validation monitoring, and reproducible random state.
"""

from typing import Dict, Any, Optional
import numpy as np
from mind_dm.models.boosting.base_boosting import BaseBoostingModel
from mind_dm.models.boosting.model_factory import BoostingModelFactory


def train_boosting_model(
    model_family: str,
    task_type: str,
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: Optional[np.ndarray] = None,
    y_val: Optional[np.ndarray] = None,
    hyperparams: Optional[Dict[str, Any]] = None,
    random_state: int = 42
) -> BaseBoostingModel:
    """
    Instantiates and trains a boosting model with optional validation monitoring.
    """
    model = BoostingModelFactory.create_model(
        model_family=model_family,
        task_type=task_type,
        hyperparams=hyperparams,
        random_state=random_state
    )
    model.fit(X_train, y_train, X_val=X_val, y_val=y_val)
    return model
