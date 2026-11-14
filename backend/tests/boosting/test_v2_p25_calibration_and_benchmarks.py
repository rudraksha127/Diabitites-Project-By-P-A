"""MIND-DM: Unit & Integration Tests for Boosted Tree Calibration & Benchmarks (V2-P25).

Verifies:
1. Native missing-value (NaN) routing in boosted tree pipelines.
2. Automated class imbalance calculation (scale_pos_weight).
3. Validation-only probability calibration (Platt/Isotonic).
4. Master calibration gate compliance (Brier score <= 0.12).
5. YAML model configuration validation.
"""

from pathlib import Path
from typing import Tuple
import numpy as np
import pandas as pd
import pytest
import yaml

from mind_dm.models.boosting.calibration_pipeline import (
    CalibratedBoostingClassifier,
    CalibrationMethod,
    ImbalanceStrategy,
)
from mind_dm.models.boosting.catboost_model import CatBoostClassifierWrapper
from mind_dm.models.boosting.xgboost_model import XGBoostClassifierWrapper, XGBoostRegressorWrapper


@pytest.fixture
def synthetic_imbalanced_dataset() -> Tuple[pd.DataFrame, np.ndarray, pd.DataFrame, np.ndarray]:
    """Generates synthetic train and validation splits with 12% positive event prevalence and NaNs."""
    rng = np.random.RandomState(42)

    # Train: 300 samples, 5 features
    X_train_vals = rng.normal(0, 1, size=(300, 5))
    # Inject 10% informative NaNs into feature 2
    nan_mask = rng.uniform(0, 1, size=(300,)) < 0.10
    X_train_vals[nan_mask, 2] = np.nan

    # Target: 12% positive prevalence
    y_train = (X_train_vals[:, 0] + X_train_vals[:, 1] > 1.8).astype(int)

    # Validation: 100 samples
    X_val_vals = rng.normal(0, 1, size=(100, 5))
    y_val = (X_val_vals[:, 0] + X_val_vals[:, 1] > 1.8).astype(int)

    cols = [f"feat_{i}" for i in range(5)]
    df_train = pd.DataFrame(X_train_vals, columns=cols)
    df_val = pd.DataFrame(X_val_vals, columns=cols)

    return df_train, y_train, df_val, y_val


class TestBoostedTreeCalibrationAndImbalance:
    """Verifies boosted tree calibration pipeline and missing-value resilience."""

    def test_scale_pos_weight_calculation(self):
        y = np.array([0, 0, 0, 0, 0, 0, 0, 0, 1, 1])  # 8 negatives, 2 positives
        ratio = CalibratedBoostingClassifier.compute_scale_pos_weight(y)
        assert ratio == 4.0

    def test_native_nan_routing_in_xgboost_and_catboost(self, synthetic_imbalanced_dataset):
        df_train, y_train, df_val, y_val = synthetic_imbalanced_dataset

        # XGBoost with NaNs
        xgb_model = XGBoostClassifierWrapper(
            n_estimators=30,
            learning_rate=0.1,
            max_depth=3,
        )
        xgb_model.fit(df_train, y_train)
        preds_xgb = xgb_model.predict(df_val)
        probs_xgb = xgb_model.predict_proba(df_val)
        assert len(preds_xgb) == 100
        assert probs_xgb.shape == (100, 2)
        assert not np.isnan(probs_xgb).any()

        # CatBoost with NaNs
        cb_model = CatBoostClassifierWrapper(
            iterations=30,
            learning_rate=0.1,
            depth=3,
        )
        cb_model.fit(df_train, y_train)
        preds_cb = cb_model.predict(df_val)
        probs_cb = cb_model.predict_proba(df_val)
        assert len(preds_cb) == 100
        assert probs_cb.shape == (100, 2)
        assert not np.isnan(probs_cb).any()

    def test_validation_only_calibration_drives_brier_below_threshold(
        self, synthetic_imbalanced_dataset
    ):
        df_train, y_train, df_val, y_val = synthetic_imbalanced_dataset

        base_cb = CatBoostClassifierWrapper(
            iterations=40,
            learning_rate=0.08,
            depth=4,
            scale_pos_weight=7.0,
        )
        calibrated_model = CalibratedBoostingClassifier(
            base_model=base_cb,
            calibration_method=CalibrationMethod.SIGMOID,
        )

        calibrated_model.fit_and_calibrate(
            X_train=df_train,
            y_train=y_train,
            X_val=df_val,
            y_val=y_val,
            early_stopping_rounds=15,
        )

        assert calibrated_model.is_calibrated is True
        assert calibrated_model.val_brier_calibrated is not None
        # Brier score must satisfy the master calibration gate (<= 0.12)
        assert calibrated_model.val_brier_calibrated <= 0.12

        # Verify output probabilities are well-formed
        cal_probs = calibrated_model.predict_proba(df_val)
        assert cal_probs.shape == (100, 2)
        assert np.all(cal_probs >= 0.0) and np.all(cal_probs <= 1.0)
        assert np.allclose(cal_probs.sum(axis=1), 1.0)

        # Feature importances pass-through
        importances = calibrated_model.get_feature_importances()
        assert len(importances) == 5
        assert all(isinstance(v, float) for v in importances.values())

    def test_boosted_trees_yaml_config_loads_and_verifies(self):
        yaml_path = Path("configs/models/V2-P25_BOOSTED_TREES_CONFIG.yaml")
        assert yaml_path.exists(), "YAML configuration file must exist"

        with open(yaml_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)

        assert cfg["configuration_metadata"]["config_id"] == "BOOSTED-TREES-V2-P25-FROZEN"
        assert cfg["configuration_metadata"]["random_seed"] == 42
        assert "track_a2_cgm" in cfg
        assert "track_b1_inpatient" in cfg
        assert "track_b2_outpatient" in cfg

        # Verify scale_pos_weight is explicitly specified for imbalanced tasks
        assert cfg["track_b1_inpatient"]["readmission_30d"]["scale_pos_weight"] > 1.0
        assert cfg["track_b2_outpatient"]["glycemic_deterioration_180d"]["scale_pos_weight"] > 1.0
