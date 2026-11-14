"""MIND-DM: LightGBM Regressor and Classifier Wrappers.

Provides standardized integration with LightGBM for prospective continuous forecasting
and discrete glycemic/clinical event classification.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd
import lightgbm as lgb

from mind_dm.models.boosting.base_boosting import BaseBoostingModel


class LightGBMRegressorWrapper(BaseBoostingModel):
    """LightGBM Regressor for continuous glycemic trajectory forecasting."""

    def __init__(
        self,
        n_estimators: int = 150,
        learning_rate: float = 0.05,
        max_depth: int = 4,
        num_leaves: int = 15,
        subsample: float = 0.8,
        colsample_bytree: float = 0.8,
        reg_alpha: float = 0.1,
        reg_lambda: float = 1.0,
        min_clamp_mgdl: Optional[float] = 20.0,
        max_clamp_mgdl: Optional[float] = 600.0,
        random_state: int = 42,
        n_jobs: int = 4,
        hyperparameters: Optional[Dict[str, Any]] = None,
    ):
        params = dict(hyperparameters) if hyperparameters else {
            "n_estimators": n_estimators,
            "learning_rate": learning_rate,
            "max_depth": max_depth,
            "num_leaves": num_leaves,
            "subsample": subsample,
            "colsample_bytree": colsample_bytree,
            "reg_alpha": reg_alpha,
            "reg_lambda": reg_lambda,
            "random_state": random_state,
            "n_jobs": n_jobs,
            "verbose": -1,
        }
        if "iterations" in params and "n_estimators" not in params:
            params["n_estimators"] = params.pop("iterations")
        elif "iterations" in params:
            params.pop("iterations")
        if "random_seed" in params and "random_state" not in params:
            params["random_state"] = params.pop("random_seed")
        elif "random_seed" in params:
            params.pop("random_seed")
        if params.get("verbose") is False or params.get("verbose") is True:
            params["verbose"] = -1 if not params["verbose"] else 1
        elif "verbose" not in params:
            params["verbose"] = -1

        super().__init__(
            model_family="lightgbm",
            task_type="regression",
            model_name="LightGBM Regressor",
            hyperparameters=params,
        )
        self.min_clamp_mgdl = min_clamp_mgdl
        self.max_clamp_mgdl = max_clamp_mgdl

    def fit(
        self,
        X: Union[np.ndarray, pd.DataFrame],
        y: Union[np.ndarray, pd.Series],
        eval_set: Optional[List[Tuple[Union[np.ndarray, pd.DataFrame], Union[np.ndarray, pd.Series]]]] = None,
        early_stopping_rounds: Optional[int] = None,
    ) -> "LightGBMRegressorWrapper":
        X_arr, feature_names = self._prepare_inputs(X)
        self.feature_names_ = feature_names
        y_arr = np.asarray(y, dtype=float)

        valid = ~np.isnan(y_arr)
        X_clean = X_arr[valid]
        y_clean = y_arr[valid]

        callbacks = []
        if early_stopping_rounds:
            callbacks.append(lgb.early_stopping(stopping_rounds=early_stopping_rounds, verbose=False))

        self.model = lgb.LGBMRegressor(
            objective="regression",
            **self.hyperparameters,
        )

        formatted_eval_set = None
        if eval_set:
            formatted_eval_set = []
            for ev_x, ev_y in eval_set:
                arr_x, _ = self._prepare_inputs(ev_x)
                arr_y = np.asarray(ev_y, dtype=float)
                val_mask = ~np.isnan(arr_y)
                formatted_eval_set.append((arr_x[val_mask], arr_y[val_mask]))

        self.model.fit(
            X_clean,
            y_clean,
            eval_set=formatted_eval_set,
            callbacks=callbacks,
        )

        raw_importances = self.model.feature_importances_
        self.feature_importances_ = {
            name: float(val) for name, val in zip(self.feature_names_, raw_importances)
        }
        self.is_fitted = True
        return self

    def predict(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Model must be fitted before predict.")
        X_arr, _ = self._prepare_inputs(X)
        preds = self.model.predict(X_arr)
        if self.min_clamp_mgdl is not None and self.max_clamp_mgdl is not None:
            preds = np.clip(preds, self.min_clamp_mgdl, self.max_clamp_mgdl)
        return np.nan_to_num(preds, nan=120.0)


class LightGBMClassifierWrapper(BaseBoostingModel):
    """LightGBM Classifier for binary event prediction with automatic class weighting."""

    def __init__(
        self,
        n_estimators: int = 150,
        learning_rate: float = 0.05,
        max_depth: int = 4,
        num_leaves: int = 15,
        subsample: float = 0.8,
        colsample_bytree: float = 0.8,
        reg_alpha: float = 0.1,
        reg_lambda: float = 1.0,
        use_balanced_weights: bool = True,
        class_weight: Optional[Union[str, Dict]] = "balanced",
        random_state: int = 42,
        n_jobs: int = 4,
        hyperparameters: Optional[Dict[str, Any]] = None,
    ):
        params = dict(hyperparameters) if hyperparameters else {
            "n_estimators": n_estimators,
            "learning_rate": learning_rate,
            "max_depth": max_depth,
            "num_leaves": num_leaves,
            "subsample": subsample,
            "colsample_bytree": colsample_bytree,
            "reg_alpha": reg_alpha,
            "reg_lambda": reg_lambda,
            "random_state": random_state,
            "n_jobs": n_jobs,
            "verbose": -1,
        }
        if "iterations" in params and "n_estimators" not in params:
            params["n_estimators"] = params.pop("iterations")
        elif "iterations" in params:
            params.pop("iterations")
        if "random_seed" in params and "random_state" not in params:
            params["random_state"] = params.pop("random_seed")
        elif "random_seed" in params:
            params.pop("random_seed")
        if params.get("verbose") is False or params.get("verbose") is True:
            params["verbose"] = -1 if not params["verbose"] else 1
        elif "verbose" not in params:
            params["verbose"] = -1

        super().__init__(
            model_family="lightgbm",
            task_type="classification",
            model_name="LightGBM Classifier",
            hyperparameters=params,
        )
        self.use_balanced_weights = use_balanced_weights
        self.class_weight = class_weight

    def fit(
        self,
        X: Union[np.ndarray, pd.DataFrame],
        y: Union[np.ndarray, pd.Series],
        eval_set: Optional[List[Tuple[Union[np.ndarray, pd.DataFrame], Union[np.ndarray, pd.Series]]]] = None,
        early_stopping_rounds: Optional[int] = None,
    ) -> "LightGBMClassifierWrapper":
        X_arr, feature_names = self._prepare_inputs(X)
        self.feature_names_ = feature_names
        y_arr = np.asarray(y, dtype=float)

        valid = ~np.isnan(y_arr)
        X_clean = X_arr[valid]
        y_clean = y_arr[valid].astype(int)

        callbacks = []
        if early_stopping_rounds:
            callbacks.append(lgb.early_stopping(stopping_rounds=early_stopping_rounds, verbose=False))

        model_params = dict(self.hyperparameters)
        if self.use_balanced_weights and self.class_weight is not None:
            model_params["class_weight"] = self.class_weight

        self.model = lgb.LGBMClassifier(
            objective="binary",
            **model_params,
        )

        formatted_eval_set = None
        if eval_set:
            formatted_eval_set = []
            for ev_x, ev_y in eval_set:
                arr_x, _ = self._prepare_inputs(ev_x)
                arr_y = np.asarray(ev_y, dtype=float)
                val_mask = ~np.isnan(arr_y)
                formatted_eval_set.append((arr_x[val_mask], arr_y[val_mask].astype(int)))

        self.model.fit(
            X_clean,
            y_clean,
            eval_set=formatted_eval_set,
            callbacks=callbacks,
        )

        raw_importances = self.model.feature_importances_
        self.feature_importances_ = {
            name: float(val) for name, val in zip(self.feature_names_, raw_importances)
        }
        self.is_fitted = True
        return self

    def predict(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Model must be fitted before predict.")
        X_arr, _ = self._prepare_inputs(X)
        return self.model.predict(X_arr)

    def predict_proba(self, X: Union[np.ndarray, pd.DataFrame]) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Model must be fitted before predict_proba.")
        X_arr, _ = self._prepare_inputs(X)
        return self.model.predict_proba(X_arr)
