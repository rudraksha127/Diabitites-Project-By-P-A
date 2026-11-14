"""MIND-DM: Final Test Evaluation Protocol Engine.
Prompt 18/54: Evaluates frozen optimal model configurations on untouched final test partitions.
"""

from typing import Dict, Any, List
import pandas as pd
from mind_dm.models.boosting.model_factory import BoostingModelFactory
from mind_dm.experiments.baselines.evaluation import BaselineEvaluator


class FinalTestEvaluator:
    """Enforces strict once-only evaluation of frozen models on final test sets."""

    @staticmethod
    def evaluate_frozen_regressor(
        model_family: str,
        frozen_params: Dict[str, Any],
        X_train: Any,
        y_train: Any,
        X_val: Any,
        y_val: Any,
        X_test: Any,
        y_test: Any,
        random_state: int = 42,
    ) -> Dict[str, Any]:
        """Fits on train/val, evaluates strictly on test."""
        model = BoostingModelFactory.create_model(
            model_family=model_family,
            task_type="regression",
            hyperparams=frozen_params,
            random_state=random_state,
        )
        model.fit(X_train, y_train, eval_set=[(X_val, y_val)], early_stopping_rounds=20)
        preds = model.predict(X_test)
        metrics = BaselineEvaluator.evaluate_regression(y_test, preds)
        return metrics

    @staticmethod
    def evaluate_frozen_classifier(
        model_family: str,
        frozen_params: Dict[str, Any],
        X_train: Any,
        y_train: Any,
        X_val: Any,
        y_val: Any,
        X_test: Any,
        y_test: Any,
        random_state: int = 42,
    ) -> Dict[str, Any]:
        """Fits on train/val, evaluates strictly on test."""
        model = BoostingModelFactory.create_model(
            model_family=model_family,
            task_type="classification",
            hyperparams=frozen_params,
            random_state=random_state,
        )
        model.fit(X_train, y_train, eval_set=[(X_val, y_val)], early_stopping_rounds=20)
        preds = model.predict(X_test)
        probs = model.predict_proba(X_test)[:, 1]
        metrics = BaselineEvaluator.evaluate_classification(y_test, preds, y_prob=probs)
        return metrics
