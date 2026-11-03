"""MIND-DM: Boosting Model Factory.

Instantiates standardized gradient boosting model wrappers across XGBoost, CatBoost,
and LightGBM for regression and classification tasks.
"""

from typing import Any, Dict, Optional
from mind_dm.models.boosting.base_boosting import BaseBoostingModel
from mind_dm.models.boosting.xgboost_model import XGBoostRegressorWrapper, XGBoostClassifierWrapper
from mind_dm.models.boosting.catboost_model import CatBoostRegressorWrapper, CatBoostClassifierWrapper
from mind_dm.models.boosting.lightgbm_model import LightGBMRegressorWrapper, LightGBMClassifierWrapper


class BoostingModelFactory:
    """Factory interface for instantiating gradient boosting algorithms."""

    @staticmethod
    def create_regressor(
        model_family: str,
        hyperparameters: Optional[Dict[str, Any]] = None,
        min_clamp_mgdl: Optional[float] = 20.0,
        max_clamp_mgdl: Optional[float] = 600.0,
    ) -> BaseBoostingModel:
        family = model_family.lower()
        if family == "xgboost":
            return XGBoostRegressorWrapper(
                hyperparameters=hyperparameters,
                min_clamp_mgdl=min_clamp_mgdl,
                max_clamp_mgdl=max_clamp_mgdl,
            )
        elif family == "catboost":
            return CatBoostRegressorWrapper(
                hyperparameters=hyperparameters,
                min_clamp_mgdl=min_clamp_mgdl,
                max_clamp_mgdl=max_clamp_mgdl,
            )
        elif family == "lightgbm":
            return LightGBMRegressorWrapper(
                hyperparameters=hyperparameters,
                min_clamp_mgdl=min_clamp_mgdl,
                max_clamp_mgdl=max_clamp_mgdl,
            )
        else:
            raise ValueError(f"Unknown boosting model family: {model_family}. Must be 'xgboost', 'catboost', or 'lightgbm'.")

    @classmethod
    def create_model(
        cls,
        model_family: str,
        task_type: str,
        hyperparams: Optional[Dict[str, Any]] = None,
        random_state: int = 42,
        **kwargs: Any,
    ) -> BaseBoostingModel:
        """General factory method creating regressor or classifier based on task_type."""
        family = model_family.lower()
        if family not in ["xgboost", "catboost", "lightgbm"]:
            raise ValueError(f"Unknown model family: {model_family}")

        tt = task_type.lower()
        params = dict(hyperparams) if hyperparams else {}
        if "random_state" not in params and "random_seed" not in params:
            if family == "catboost":
                params["random_seed"] = random_state
            else:
                params["random_state"] = random_state

        if tt in ["regression", "reg"]:
            return cls.create_regressor(family, hyperparameters=params, **kwargs)
        elif tt in ["classification", "cls"]:
            return cls.create_classifier(family, hyperparameters=params, **kwargs)
        else:
            raise ValueError(f"Unsupported task type: {task_type}. Must be 'regression' or 'classification'.")


    @staticmethod
    def create_classifier(
        model_family: str,
        hyperparameters: Optional[Dict[str, Any]] = None,
        use_class_weighting: bool = True,
    ) -> BaseBoostingModel:
        family = model_family.lower()
        if family == "xgboost":
            return XGBoostClassifierWrapper(
                hyperparameters=hyperparameters,
                use_scale_pos_weight=use_class_weighting,
            )
        elif family == "catboost":
            return CatBoostClassifierWrapper(
                hyperparameters=hyperparameters,
                use_auto_class_weights=use_class_weighting,
            )
        elif family == "lightgbm":
            return LightGBMClassifierWrapper(
                hyperparameters=hyperparameters,
                use_balanced_weights=use_class_weighting,
            )
        else:
            raise ValueError(f"Unknown boosting model family: {model_family}. Must be 'xgboost', 'catboost', or 'lightgbm'.")

    @classmethod
    def create_model(
        cls,
        model_family: str,
        task_type: str,
        hyperparams: Optional[Dict[str, Any]] = None,
        random_state: int = 42,
        **kwargs: Any,
    ) -> BaseBoostingModel:
        """General factory method creating regressor or classifier based on task_type."""
        family = model_family.lower()
        if family not in ["xgboost", "catboost", "lightgbm"]:
            raise ValueError(f"Unknown model family: {model_family}")

        tt = task_type.lower()
        params = dict(hyperparams) if hyperparams else {}
        if "random_state" not in params and "random_seed" not in params:
            if family == "catboost":
                params["random_seed"] = random_state
            else:
                params["random_state"] = random_state

        if tt in ["regression", "reg"]:
            return cls.create_regressor(family, hyperparameters=params, **kwargs)
        elif tt in ["classification", "cls"]:
            return cls.create_classifier(family, hyperparameters=params, **kwargs)
        else:
            raise ValueError(f"Unsupported task type: {task_type}. Must be 'regression' or 'classification'.")

