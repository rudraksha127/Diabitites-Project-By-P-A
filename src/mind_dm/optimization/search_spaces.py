"""MIND-DM: Hyperparameter Search Spaces for Gradient Boosting Models.
Prompt 18/54: Defines scientifically justified, bounded search spaces for
XGBoost, CatBoost, and LightGBM across regression and classification tasks.
"""

from typing import Any, Dict
import optuna


class BoostingSearchSpaces:
    """Provides bounded, domain-specific hyperparameter search spaces."""

    @staticmethod
    def sample_xgboost_params(trial: optuna.Trial, task_type: str = "regression") -> Dict[str, Any]:
        """
        Samples XGBoost hyperparameters:
        - Controls tree complexity (max_depth 3-6) to prevent overfitting physiological noise.
        - Subsampling and colsampling (0.6-1.0) provide stochastic regularization.
        - L1 (reg_alpha) and L2 (reg_lambda) enforce weight sparsity.
        """
        params = {
            "n_estimators": trial.suggest_int("n_estimators", 50, 250, step=25),
            "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.15, log=True),
            "max_depth": trial.suggest_int("max_depth", 3, 6),
            "subsample": trial.suggest_float("subsample", 0.60, 1.0, step=0.10),
            "colsample_bytree": trial.suggest_float("colsample_bytree", 0.60, 1.0, step=0.10),
            "reg_alpha": trial.suggest_float("reg_alpha", 1e-3, 10.0, log=True),
            "reg_lambda": trial.suggest_float("reg_lambda", 1e-2, 10.0, log=True),
            "min_child_weight": trial.suggest_int("min_child_weight", 1, 7),
        }
        if task_type == "classification":
            params["gamma"] = trial.suggest_float("gamma", 0.0, 2.0, step=0.5)
        return params

    @staticmethod
    def sample_catboost_params(trial: optuna.Trial, task_type: str = "regression") -> Dict[str, Any]:
        """
        Samples CatBoost hyperparameters:
        - Depth (3-6) for oblivious trees (2^depth leaves).
        - l2_leaf_reg (1.0-10.0) penalizes large leaf values.
        - random_strength (1e-3 to 5.0) prevents premature split locking in small cohorts.
        """
        params = {
            "iterations": trial.suggest_int("iterations", 50, 250, step=25),
            "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.15, log=True),
            "depth": trial.suggest_int("depth", 3, 6),
            "l2_leaf_reg": trial.suggest_float("l2_leaf_reg", 1.0, 10.0, log=True),
            "random_strength": trial.suggest_float("random_strength", 1e-3, 5.0, log=True),
            "border_count": trial.suggest_categorical("border_count", [32, 64, 128]),
            "verbose": False,
        }
        return params

    @staticmethod
    def sample_lightgbm_params(trial: optuna.Trial, task_type: str = "regression") -> Dict[str, Any]:
        """
        Samples LightGBM hyperparameters:
        - num_leaves constrained relative to max_depth (e.g. max_depth=4 -> max leaves=16).
        - min_child_samples (5-30) ensures adequate patient instance support in leaf nodes.
        - L1 and L2 regularization prevent leaf weight explosion.
        """
        max_depth = trial.suggest_int("max_depth", 3, 6)
        max_allowable_leaves = min(63, 2 ** max_depth)
        num_leaves = trial.suggest_int("num_leaves", 7, max_allowable_leaves)

        params = {
            "n_estimators": trial.suggest_int("n_estimators", 50, 250, step=25),
            "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.15, log=True),
            "max_depth": max_depth,
            "num_leaves": num_leaves,
            "subsample": trial.suggest_float("subsample", 0.60, 1.0, step=0.10),
            "colsample_bytree": trial.suggest_float("colsample_bytree", 0.60, 1.0, step=0.10),
            "min_child_samples": trial.suggest_int("min_child_samples", 5, 30, step=5),
            "reg_alpha": trial.suggest_float("reg_alpha", 1e-3, 10.0, log=True),
            "reg_lambda": trial.suggest_float("reg_lambda", 1e-2, 10.0, log=True),
            "verbose": -1,
        }
        return params

    @classmethod
    def sample_params(cls, model_family: str, trial: optuna.Trial, task_type: str = "regression") -> Dict[str, Any]:
        fam = model_family.lower()
        if fam == "xgboost":
            return cls.sample_xgboost_params(trial, task_type)
        elif fam == "catboost":
            return cls.sample_catboost_params(trial, task_type)
        elif fam == "lightgbm":
            return cls.sample_lightgbm_params(trial, task_type)
        else:
            raise ValueError(f"Unknown model family: {model_family}")
