"""Unit tests for P16 vs P17 Statistical Comparison Engine."""

from pathlib import Path
import pytest
import pandas as pd
from mind_dm.experiments.boosting.compare_with_p16 import BoostingP16Comparator


def test_p16_comparator_initialization():
    comp = BoostingP16Comparator()
    assert isinstance(comp.p16_data, dict)
    assert "track_a_regression_results" in comp.p16_data
    assert "track_b_classification_results" in comp.p16_data


def test_compare_track_a_regression():
    comp = BoostingP16Comparator()
    dummy_p17_reg = [
        {
            "dataset": "shanghai_t2dm",
            "track": "track_a",
            "task_id": "TASK_A1",
            "horizon_minutes": 30,
            "model_family": "lightgbm",
            "model_name": "LightGBM Regressor",
            "mae": 11.2,
            "rmse": 15.4,
            "clarke_zone_a_pct": 88.0,
        }
    ]
    df_cmp = comp.compare_track_a_regression(dummy_p17_reg)
    assert not df_cmp.empty
    assert "delta_mae_vs_best_p16" in df_cmp.columns
    assert "relative_improvement_best_pct" in df_cmp.columns
    row = df_cmp.iloc[0]
    assert row["boosting_model"] == "LightGBM Regressor"
    assert row["dataset"] == "shanghai_t2dm"
    assert row["horizon_minutes"] == 30


def test_compare_track_b_readmission():
    comp = BoostingP16Comparator()
    dummy_p17_cls = [
        {
            "dataset": "uci_130",
            "track": "track_b",
            "task_id": "TASK_B4",
            "model_variant": "MODEL_A_CLINICAL",
            "model_family": "xgboost",
            "model_name": "XGBoost Classifier",
            "auroc": 0.635,
            "auprc": 0.175,
            "brier_score": 0.088,
        },
        {
            "dataset": "uci_130",
            "track": "track_b",
            "task_id": "TASK_B4",
            "model_variant": "MODEL_B_MED_ENRICHED",
            "model_family": "xgboost",
            "model_name": "XGBoost Classifier",
            "auroc": 0.665,
            "auprc": 0.205,
            "brier_score": 0.085,
        },
    ]
    df_cmp = comp.compare_track_b_readmission(dummy_p17_cls)
    assert not df_cmp.empty
    assert "delta_auroc" in df_cmp.columns
    assert "delta_auprc" in df_cmp.columns


def test_medication_feature_delta():
    comp = BoostingP16Comparator()
    dummy_p17_cls = [
        {
            "task_id": "TASK_B4",
            "model_family": "lightgbm",
            "model_name": "LightGBM Classifier",
            "model_variant": "MODEL_A_CLINICAL",
            "n_features": 62,
            "auroc": 0.630,
            "auprc": 0.170,
        },
        {
            "task_id": "TASK_B4",
            "model_family": "lightgbm",
            "model_name": "LightGBM Classifier",
            "model_variant": "MODEL_B_MED_ENRICHED",
            "n_features": 70,
            "auroc": 0.672,
            "auprc": 0.215,
        },
    ]
    df_delta = comp.compute_medication_feature_delta(dummy_p17_cls)
    assert len(df_delta) == 1
    row = df_delta.iloc[0]
    assert row["model_family"] == "lightgbm"
    assert row["model_a_features"] == 62
    assert row["model_b_features"] == 70
    assert row["delta_auroc"] == pytest.approx(0.042, abs=1e-4)
    assert row["delta_auprc"] == pytest.approx(0.045, abs=1e-4)
    assert bool(row["clinical_benefit_confirmed"]) is True
