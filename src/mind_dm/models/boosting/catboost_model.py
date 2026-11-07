"""MIND-DM: CatBoost Regressor and Classifier Wrappers.

Provides standardized integration with CatBoost for prospective continuous forecasting
and discrete glycemic/clinical event classification.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd
import catboost as cb

from mind_dm.models.boosting.base_boosting import BaseBoostingModel


class CatBoostRegressorWrapper(BaseBoostingModel):
    """CatBoost Regressor for continuous glycemic trajectory forecasting."""

    def __init__(
        self,
        iterations: int = 150,
        learning_rate: float = 0.05,
        depth: int = 5,
        l2_leaf_reg: float = 3.0,
        min_clamp_mgdl: Optional[float] = 20.0,
        max_clamp_mgdl: Optional[float] = 600.0,
        random_seed: int = 42,
        thread_count: int = 4,
        hyperparameters: Optional[Dict[str, Any]] = None,
    ):
        params = dict(hyperparameters) if hyperparameters else {
            "iterations": iterations,
            "learning_rate": learning_rate,
            "depth": depth,
            "l2_leaf_reg": l2_leaf_reg,
            "random_seed": random_seed,
            "thread_count": thread_count,
            "verbose": False,
        }
        # Normalize parameter synonyms and cross-library keys
        if "n_estimators" in params and "iterations" not in params:
            params["iterations"] = params.pop("n_estimators")
        elif "n_estimators" in params:
            params.pop("n_estimators")
        if "max_depth" in params and "depth" not in params:
            params["depth"] = params.pop("max_depth")
        elif "max_depth" in params:
            params.pop("max_depth")
        if "random_state" in params and "random_seed" in params:
            params.pop("random_state")
        elif "random_state" in params:
            params["random_seed"] = params.pop("random_state")
        super().__init__(
            model_family="catboost",
            task_type="regression",
            model_name="CatBoost Regressor",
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
    ) -> "CatBoostRegressorWrapper":
        X_arr, feature_names = self._prepare_inputs(X)
        self.feature_names_ = feature_names
        y_arr = np.asarray(y, dtype=float)

        valid = ~np.isnan(y_arr)
        X_clean = X_arr[valid]
        y_clean = y_arr[valid]

        self.model = cb.CatBoostRegressor(
            loss_function="RMSE",
            eval_metric="RMSE",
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

        raw_importances = self.model.get_feature_importance()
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


class CatBoostClassifierWrapper(BaseBoostingModel):
    """CatBoost Classifier for binary event prediction with automatic class weighting."""

    def __init__(
        self,
        iterations: int = 150,
        learning_rate: float = 0.05,
        depth: int = 5,
        l2_leaf_reg: float = 3.0,
        scale_pos_weight: Optional[float] = None,
        use_auto_class_weights: bool = True,
        auto_class_weights: str = "Balanced",
        random_seed: int = 42,
        thread_count: int = 4,
        hyperparameters: Optional[Dict[str, Any]] = None,
    ):
        params = dict(hyperparameters) if hyperparameters else {
            "iterations": iterations,
            "learning_rate": learning_rate,
            "depth": depth,
            "l2_leaf_reg": l2_leaf_reg,
            "random_seed": random_seed,
            "thread_count": thread_count,
            "verbose": False,
        }
        if scale_pos_weight is not None:
            params["scale_pos_weight"] = scale_pos_weight
            use_auto_class_weights = False
        # Normalize parameter synonyms and cross-library keys
        if "n_estimators" in params and "iterations" not in params:
            params["iterations"] = params.pop("n_estimators")
        elif "n_estimators" in params:
            params.pop("n_estimators")
        if "max_depth" in params and "depth" not in params:
            params["depth"] = params.pop("max_depth")
        elif "max_depth" in params:
            params.pop("max_depth")
        if "random_state" in params and "random_seed" in params:
            params.pop("random_state")
        elif "random_state" in params:
            params["random_seed"] = params.pop("random_state")

        super().__init__(
            model_family="catboost",
            task_type="classification",
            model_name="CatBoost Classifier",
            hyperparameters=params,
        )
        self.use_auto_class_weights = use_auto_class_weights
        self.auto_class_weights = auto_class_weights

    def fit(
        self,
        X: Union[np.ndarray, pd.DataFrame],
        y: Union[np.ndarray, pd.Series],
        eval_set: Optional[List[Tuple[Union[np.ndarray, pd.DataFrame], Union[np.ndarray, pd.Series]]]] = None,
        early_stopping_rounds: Optional[int] = None,
    ) -> "CatBoostClassifierWrapper":
        X_arr, feature_names = self._prepare_inputs(X)
        self.feature_names_ = feature_names
        y_arr = np.asarray(y, dtype=float)

        valid = ~np.isnan(y_arr)
        X_clean = X_arr[valid]
        y_clean = y_arr[valid].astype(int)

        model_params = dict(self.hyperparameters)
        if self.use_auto_class_weights:
            model_params["auto_class_weights"] = self.auto_class_weights

        self.model = cb.CatBoostClassifier(
            loss_function="Logloss",
            eval_metric="Logloss",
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

        raw_importances = self.model.get_feature_importance()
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
