"""MIND-DM: Optuna Objective Function Factory.
Prompt 18/54: Creates strictly isolated training-validation objective functions
preventing data leakage and tracking generalization gaps.
"""

import time
from collections.abc import Callable
from typing import Any

import numpy as np
import optuna
from sklearn.metrics import (
    average_precision_score,
    mean_absolute_error,
    roc_auc_score,
    root_mean_squared_error,
)

from mind_dm.models.boosting.model_factory import BoostingModelFactory
from mind_dm.optimization.search_spaces import BoostingSearchSpaces


class BoostingObjectiveFactory:
    """Constructs leakage-free Optuna objective functions."""

    @staticmethod
    def create_regression_objective(
        model_family: str,
        X_train: Any,
        y_train: np.ndarray,
        X_val: Any,
        y_val: np.ndarray,
        metric_name: str = "mae",
        random_state: int = 42,
    ) -> Callable[[optuna.Trial], float]:
        """
        Builds a regression objective minimizing validation error.
        - X_train, y_train: Strictly used for model fitting.
        - X_val, y_val: Strictly used for validation loss and early stopping.
        - Final test partition is NEVER passed or referenced.
        """
        def objective(trial: optuna.Trial) -> float:
            t0 = time.time()
            params = BoostingSearchSpaces.sample_params(model_family, trial, task_type="regression")

            model = BoostingModelFactory.create_model(
                model_family=model_family,
                task_type="regression",
                hyperparams=params,
                random_state=random_state,
            )

            # Fit with validation-based early stopping
            model.fit(
                X_train,
                y_train,
                eval_set=[(X_val, y_val)],
                early_stopping_rounds=20,
            )

            # Evaluate on validation partition
            val_preds = model.predict(X_val)
            val_mae = float(mean_absolute_error(y_val, val_preds))
            val_rmse = float(root_mean_squared_error(y_val, val_preds))

            # Training generalization gap diagnostic
            train_preds = model.predict(X_train)
            train_mae = float(mean_absolute_error(y_train, train_preds))
            gen_gap = round(val_mae - train_mae, 4)

            duration = round(time.time() - t0, 3)

            trial.set_user_attr("train_mae", round(train_mae, 4))
            trial.set_user_attr("val_mae", round(val_mae, 4))
            trial.set_user_attr("val_rmse", round(val_rmse, 4))
            trial.set_user_attr("generalization_gap", gen_gap)
            trial.set_user_attr("fit_duration_sec", duration)

            if metric_name == "rmse":
                return val_rmse
            return val_mae

        return objective

    @staticmethod
    def create_classification_objective(
        model_family: str,
        X_train: Any,
        y_train: np.ndarray,
        X_val: Any,
        y_val: np.ndarray,
        metric_name: str = "auroc",
        random_state: int = 42,
    ) -> Callable[[optuna.Trial], float]:
        """
        Builds a classification objective maximizing validation discrimination.
        - Evaluates AUROC or AUPRC on validation partition.
        """
        def objective(trial: optuna.Trial) -> float:
            t0 = time.time()
            params = BoostingSearchSpaces.sample_params(model_family, trial, task_type="classification")

            model = BoostingModelFactory.create_model(
                model_family=model_family,
                task_type="classification",
                hyperparams=params,
                random_state=random_state,
            )

            model.fit(
                X_train,
                y_train,
                eval_set=[(X_val, y_val)],
                early_stopping_rounds=20,
            )

            val_probs = model.predict_proba(X_val)[:, 1]

            n_pos = np.sum(y_val == 1)
            n_neg = np.sum(y_val == 0)
            if n_pos > 0 and n_neg > 0:
                val_auroc = float(roc_auc_score(y_val, val_probs))
                val_auprc = float(average_precision_score(y_val, val_probs))
            else:
                val_auroc = 0.5
                val_auprc = 0.0

            # Training generalization gap diagnostic
            train_probs = model.predict_proba(X_train)[:, 1]
            if np.sum(y_train == 1) > 0:
                train_auroc = float(roc_auc_score(y_train, train_probs))
            else:
                train_auroc = 0.5

            gen_gap = round(train_auroc - val_auroc, 4)
            duration = round(time.time() - t0, 3)

            trial.set_user_attr("train_auroc", round(train_auroc, 4))
            trial.set_user_attr("val_auroc", round(val_auroc, 4))
            trial.set_user_attr("val_auprc", round(val_auprc, 4))
            trial.set_user_attr("generalization_gap", gen_gap)
            trial.set_user_attr("fit_duration_sec", duration)

            if metric_name == "auprc":
                return val_auprc
            return val_auroc

        return objective
