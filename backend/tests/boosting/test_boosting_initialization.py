"""Unit tests for Boosting Model Initialization and Registry."""

import pytest
from mind_dm.models.boosting import (
    XGBoostRegressorWrapper,
    XGBoostClassifierWrapper,
    CatBoostRegressorWrapper,
    CatBoostClassifierWrapper,
    LightGBMRegressorWrapper,
    LightGBMClassifierWrapper,
    BoostingModelFactory,
    BoostingModelRegistry,
)


def test_xgboost_regressor_initialization():
    model = XGBoostRegressorWrapper(n_estimators=50, max_depth=3)
    assert model.model_family == "xgboost"
    assert model.task_type == "regression"
    assert model.hyperparameters["n_estimators"] == 50
    assert model.hyperparameters["max_depth"] == 3
    assert not model.is_fitted


def test_xgboost_classifier_initialization():
    model = XGBoostClassifierWrapper(n_estimators=40, max_depth=4)
    assert model.model_family == "xgboost"
    assert model.task_type == "classification"
    assert model.hyperparameters["n_estimators"] == 40
    assert not model.is_fitted


def test_catboost_initialization():
    reg = CatBoostRegressorWrapper(iterations=30, depth=4)
    assert reg.model_family == "catboost"
    assert reg.task_type == "regression"
    assert reg.hyperparameters["iterations"] == 30

    cls = CatBoostClassifierWrapper(iterations=30, depth=4)
    assert cls.model_family == "catboost"
    assert cls.task_type == "classification"


def test_lightgbm_initialization():
    reg = LightGBMRegressorWrapper(n_estimators=40, max_depth=3)
    assert reg.model_family == "lightgbm"
    assert reg.task_type == "regression"

    cls = LightGBMClassifierWrapper(n_estimators=40, max_depth=3)
    assert cls.model_family == "lightgbm"
    assert cls.task_type == "classification"


def test_model_factory_creation():
    m1 = BoostingModelFactory.create_model("xgboost", "regression")
    assert isinstance(m1, XGBoostRegressorWrapper)

    m2 = BoostingModelFactory.create_model("catboost", "classification")
    assert isinstance(m2, CatBoostClassifierWrapper)

    m3 = BoostingModelFactory.create_model("lightgbm", "regression")
    assert isinstance(m3, LightGBMRegressorWrapper)


def test_model_factory_invalid_family():
    with pytest.raises(ValueError, match="Unknown model family"):
        BoostingModelFactory.create_model("random_forest", "regression")


def test_model_factory_invalid_task():
    with pytest.raises(ValueError, match="Unsupported task type"):
        BoostingModelFactory.create_model("xgboost", "unsupervised_clustering")


def test_model_registry_list():
    reg = BoostingModelRegistry.list_registered_models()
    assert "xgboost_regression" in reg
    assert "catboost_classification" in reg
    assert "lightgbm_regression" in reg
    assert len(reg) >= 6
