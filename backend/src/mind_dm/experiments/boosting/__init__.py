"""
MIND-DM Boosting Experiments Module
Prompt 17/54: Advanced traditional gradient boosting experiments (XGBoost, CatBoost, LightGBM).
"""

from mind_dm.experiments.boosting.compare_with_p16 import BoostingP16Comparator
from mind_dm.experiments.boosting.complication_models import ComplicationBoostingAuditor
from mind_dm.experiments.boosting.error_analysis import BoostingErrorAnalyzer
from mind_dm.experiments.boosting.evaluate import (
    compute_clarke_error_grid,
    compute_expected_calibration_error,
    evaluate_classification,
    evaluate_regression,
)
from mind_dm.experiments.boosting.track_a_classification import TrackABoostingClassificationRunner
from mind_dm.experiments.boosting.track_a_regression import TrackABoostingRegressionRunner
from mind_dm.experiments.boosting.track_b_classification import TrackBBoostingClassificationRunner
from mind_dm.experiments.boosting.track_b_regression import TrackBBoostingRegressionRunner
from mind_dm.experiments.boosting.train import train_boosting_model

__all__ = [
    "TrackABoostingRegressionRunner",
    "TrackABoostingClassificationRunner",
    "TrackBBoostingRegressionRunner",
    "TrackBBoostingClassificationRunner",
    "ComplicationBoostingAuditor",
    "BoostingP16Comparator",
    "BoostingErrorAnalyzer",
    "train_boosting_model",
    "evaluate_regression",
    "evaluate_classification",
    "compute_clarke_error_grid",
    "compute_expected_calibration_error"
]
