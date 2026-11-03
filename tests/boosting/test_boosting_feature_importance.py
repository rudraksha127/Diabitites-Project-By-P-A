"""Unit tests for Boosting Feature Importance Extraction & Ranking."""

import numpy as np
import pytest
from mind_dm.models.boosting import (
    XGBoostRegressorWrapper,
    CatBoostRegressorWrapper,
    LightGBMRegressorWrapper,
    XGBoostClassifierWrapper,
    CatBoostClassifierWrapper,
    LightGBMClassifierWrapper,
)
from mind_dm.experiments.boosting.error_analysis import BoostingErrorAnalyzer


@pytest.fixture
def sample_feature_data():
    np.random.seed(42)
    # Feature 0 is highly predictive, Feature 3 is pure noise
    X = np.random.randn(100, 4)
    y = 5.0 * X[:, 0] + 2.0 * X[:, 1] + np.random.randn(100) * 0.5
    feature_names = ["cgm_lag_1", "cgm_lag_2", "cgm_mean", "random_noise"]
    return X, y, feature_names


@pytest.mark.parametrize("model_cls", [
    XGBoostRegressorWrapper,
    CatBoostRegressorWrapper,
    LightGBMRegressorWrapper,
])
def test_regressor_feature_importance_extraction(model_cls, sample_feature_data):
    X, y, names = sample_feature_data
    model = model_cls(hyperparameters={"n_estimators": 25, "iterations": 25, "random_state": 42, "random_seed": 42, "verbose": False})

    # Must raise before fit
    with pytest.raises(RuntimeError):
        model.get_feature_importance_dict()

    import pandas as pd
    df_X = pd.DataFrame(X, columns=names)
    model.fit(df_X, y)

    imp = model.get_feature_importance_dict()
    assert isinstance(imp, dict)
    assert len(imp) == 4
    for col in names:
        assert col in imp
        assert imp[col] >= 0.0

    # Highly predictive feature should have significant importance
    assert imp["cgm_lag_1"] > 0.0


@pytest.mark.parametrize("model_cls", [
    XGBoostClassifierWrapper,
    CatBoostClassifierWrapper,
    LightGBMClassifierWrapper,
])
def test_classifier_feature_importance_extraction(model_cls, sample_feature_data):
    X, y_reg, names = sample_feature_data
    y_cls = (y_reg > np.median(y_reg)).astype(int)
    model = model_cls(hyperparameters={"n_estimators": 25, "iterations": 25, "random_state": 42, "random_seed": 42, "verbose": False})

    import pandas as pd
    df_X = pd.DataFrame(X, columns=names)
    model.fit(df_X, y_cls)

    imp = model.get_feature_importance_dict()
    assert len(imp) == 4
    for col in names:
        assert imp[col] >= 0.0


def test_boosting_error_analyzer_feature_importance_ranking():
    analyzer = BoostingErrorAnalyzer()
    dummy_model_dict = {
        "xgboost": type("DummyModel", (), {
            "get_feature_importances": lambda self, fnames: {"feat_a": 0.8, "feat_b": 0.2, "feat_c": 0.5}
        })()
    }
    ranked = analyzer.analyze_feature_importances(dummy_model_dict, ["feat_a", "feat_b", "feat_c"], top_k=2)
    assert "xgboost" in ranked
    assert len(ranked["xgboost"]) == 2
    assert ranked["xgboost"][0]["feature"] == "feat_a"
    assert ranked["xgboost"][1]["feature"] == "feat_c"
