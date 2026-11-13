"""MIND-DM: XGBoost Regressor and Classifier Wrappers.

Provides standardized integration with XGBoost for prospective continuous forecasting
and discrete glycemic/clinical event classification.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd
import xgboost as xgb

from mind_dm.models.boosting.base_boosting import BaseBoostingModel


class XGBoostRegressorWrapper(BaseBoostingModel):
    """XGBoost Regressor for continuous glycemic trajectory forecasting."""

    def __init__(
        self,
        n_estimators: int = 150,
        learning_rate: float = 0.05,
        max_depth: int = 4,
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
            "subsample": subsample,
            "colsample_bytree": colsample_bytree,
            "reg_alpha": reg_alpha,
            "reg_lambda": reg_lambda,
            "random_state": random_state,
            "n_jobs": n_jobs,
        }
        if "iterations" in params and "n_estimators" not in params:
            params["n_estimators"] = params.pop("iterations")
        elif "iterations" in params:
            params.pop("iterations")
        if "depth" in params and "max_depth" not in params:
            params["max_depth"] = params.pop("depth")
        elif "depth" in params:
            params.pop("depth")
        if "random_seed" in params and "random_state" not in params:
            params["random_state"] = params.pop("random_seed")
        elif "random_seed" in params:
            params.pop("random_seed")
        params.pop("verbose", None)

        super().__init__(
            model_family="xgboost",
            task_type="regression",
            model_name="XGBoost Regressor",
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
    ) -> "XGBoostRegressorWrapper":
        X_arr, feature_names = self._prepare_inputs(X)
        self.feature_names_ = feature_names
        y_arr = np.asarray(y, dtype=float)

        # Remove rows where target is NaN
        valid = ~np.isnan(y_arr)
        X_clean = X_arr[valid]
        y_clean = y_arr[valid]

        self.model = xgb.XGBRegressor(
            objective="reg:squarederror",
            eval_metric="rmse",
            early_stopping_rounds=early_stopping_rounds,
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
            verbose=False,
        )

        # Record feature importances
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


class XGBoostClassifierWrapper(BaseBoostingModel):
    """XGBoost Classifier for binary event prediction with automatic class weighting."""

    def __init__(
        self,
        n_estimators: int = 150,
        learning_rate: float = 0.05,
        max_depth: int = 4,
        subsample: float = 0.8,
        colsample_bytree: float = 0.8,
        reg_alpha: float = 0.1,
        reg_lambda: float = 1.0,
        use_scale_pos_weight: bool = True,
        scale_pos_weight: Optional[float] = None,
        random_state: int = 42,
        n_jobs: int = 4,
        hyperparameters: Optional[Dict[str, Any]] = None,
    ):
        params = dict(hyperparameters) if hyperparameters else {
            "n_estimators": n_estimators,
            "learning_rate": learning_rate,
            "max_depth": max_depth,
            "subsample": subsample,
            "colsample_bytree": colsample_bytree,
            "reg_alpha": reg_alpha,
            "reg_lambda": reg_lambda,
            "random_state": random_state,
            "n_jobs": n_jobs,
        }
        if "iterations" in params and "n_estimators" not in params:
            params["n_estimators"] = params.pop("iterations")
        elif "iterations" in params:
            params.pop("iterations")
        if "depth" in params and "max_depth" not in params:
            params["max_depth"] = params.pop("depth")
        elif "depth" in params:
            params.pop("depth")
        if "random_seed" in params and "random_state" not in params:
            params["random_state"] = params.pop("random_seed")
        elif "random_seed" in params:
            params.pop("random_seed")
        params.pop("verbose", None)

        super().__init__(
            model_family="xgboost",
            task_type="classification",
            model_name="XGBoost Classifier",
            hyperparameters=params,
        )
        self.use_scale_pos_weight = use_scale_pos_weight
        self.scale_pos_weight = scale_pos_weight

    def fit(
        self,
        X: Union[np.ndarray, pd.DataFrame],
        y: Union[np.ndarray, pd.Series],
        eval_set: Optional[List[Tuple[Union[np.ndarray, pd.DataFrame], Union[np.ndarray, pd.Series]]]] = None,
        early_stopping_rounds: Optional[int] = None,
    ) -> "XGBoostClassifierWrapper":
        X_arr, feature_names = self._prepare_inputs(X)
        self.feature_names_ = feature_names
        y_arr = np.asarray(y, dtype=float)

        valid = ~np.isnan(y_arr)
        X_clean = X_arr[valid]
        y_clean = y_arr[valid].astype(int)

        n_pos = int(np.sum(y_clean == 1))
        n_neg = int(np.sum(y_clean == 0))

        spw = self.scale_pos_weight
        if spw is None and self.use_scale_pos_weight and n_pos > 0:
            spw = float(n_neg / n_pos)
        elif spw is None:
            spw = 1.0

        model_params = dict(self.hyperparameters)
        model_params["scale_pos_weight"] = spw

        self.model = xgb.XGBClassifier(
            objective="binary:logistic",
            eval_metric="logloss",
            early_stopping_rounds=early_stopping_rounds,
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
            verbose=False,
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
