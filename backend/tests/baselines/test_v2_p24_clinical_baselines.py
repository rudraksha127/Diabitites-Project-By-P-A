"""MIND-DM: Unit & Integration Tests for Statistical and Clinical Baselines (V2-P24).

Verifies:
1. Clinical heuristic classifiers (Prior admissions, HbA1c persistence, drop velocity).
2. Unified baseline benchmark runner metrics (AUROC, AUPRC, Brier score, ECE, RMSE).
3. Bootstrap confidence interval estimation (patient-clustered and empirical).
4. Calibration thresholds compliance (Brier score <= 0.12).
"""

import numpy as np
import pandas as pd
import pytest

from mind_dm.models.baselines.clinical_heuristics import (
    BenchmarkMetricSummary,
    ClinicalHeuristicClassifier,
    ClinicalRuleType,
    UnifiedBaselineBenchmarkRunner,
)


class TestClinicalHeuristicClassifiers:
    """Verifies transparent rule-based clinical decision heuristics."""

    def test_prior_admission_burden_heuristic(self):
        df = pd.DataFrame({"num_prior_admissions": [0, 1, 2, 3, 5]})
        clf = ClinicalHeuristicClassifier(
            rule_type=ClinicalRuleType.PRIOR_ADMISSION_BURDEN,
            threshold=2.0,
            feature_col="num_prior_admissions",
        )
        clf.fit(df)
        preds = clf.predict(df)
        probs = clf.predict_proba(df)

        assert np.array_equal(preds, [0, 0, 1, 1, 1])
        assert probs.shape == (5, 2)
        assert np.allclose(probs.sum(axis=1), 1.0)
        # Elevated risk for >= 2 admissions
        assert probs[2, 1] == 0.70
        assert probs[0, 1] == 0.15

    def test_glycemic_persistence_heuristic(self):
        df = pd.DataFrame({"baseline_hba1c": [6.5, 7.2, 7.9, 8.0, 9.4]})
        clf = ClinicalHeuristicClassifier(
            rule_type=ClinicalRuleType.GLYCEMIC_SEVERITY_PERSISTENCE,
            threshold=8.0,
            feature_col="baseline_hba1c",
        )
        clf.fit(df)
        preds = clf.predict(df)
        assert np.array_equal(preds, [0, 0, 0, 1, 1])

    def test_rapid_glucose_drop_velocity_heuristic(self):
        # Drop rates in mg/dL/min: -0.5, -1.0, -1.5, -2.1, +0.8
        df = pd.DataFrame({"drop_velocity": [-0.5, -1.0, -1.5, -2.1, 0.8]})
        clf = ClinicalHeuristicClassifier(
            rule_type=ClinicalRuleType.RAPID_GLUCOSE_DROP_VELOCITY,
            threshold=-1.5,
            feature_col="drop_velocity",
        )
        clf.fit(df)
        preds = clf.predict(df)
        # -1.5 and -2.1 are <= -1.5 (acute drops) -> 1
        assert np.array_equal(preds, [0, 0, 1, 1, 0])


class TestUnifiedBenchmarkRunner:
    """Verifies benchmark metric evaluation and bootstrap confidence intervals."""

    def test_evaluate_binary_model_and_calibration_gate(self):
        rng = np.random.RandomState(42)
        y_true = rng.binomial(1, 0.20, size=200)
        # Probabilities correlated with y_true
        noise = rng.normal(0, 0.15, size=200)
        y_prob = np.clip(0.20 + 0.50 * y_true + noise, 0.01, 0.99)
        patient_keys = [f"P_{i % 30:03d}" for i in range(200)]

        summary = UnifiedBaselineBenchmarkRunner.evaluate_binary_model(
            model_name="L2_Logistic_Regression",
            track_id="TRACK_B1_UCI_INPATIENT",
            endpoint_name="INPATIENT_30D_READMISSION",
            y_true=y_true,
            y_prob=y_prob,
            patient_keys=patient_keys,
            n_bootstraps=50,
            seed=42,
        )

        assert summary.primary_metric_name == "AUROC"
        assert summary.primary_metric_value > 0.70
        assert summary.ci_lower <= summary.ci_upper
        assert summary.ci_lower <= summary.primary_metric_value <= summary.ci_upper
        assert summary.brier_score is not None
        assert summary.brier_score <= 0.12  # Satisfies calibration gate
        assert summary.expected_calibration_error is not None

    def test_evaluate_continuous_model_and_bootstrap_ci(self):
        rng = np.random.RandomState(42)
        y_true = rng.normal(140.0, 30.0, size=150)
        y_pred = y_true + rng.normal(0, 15.0, size=150)

        summary = UnifiedBaselineBenchmarkRunner.evaluate_continuous_model(
            model_name="AR4_CGM_Model",
            track_id="TRACK_A2_SHANGHAI_T2D",
            endpoint_name="GLUCOSE_60M_TRAJECTORY",
            y_true=y_true,
            y_pred=y_pred,
            n_bootstraps=50,
            seed=42,
        )

        assert summary.primary_metric_name == "RMSE"
        assert summary.rmse is not None and summary.rmse > 0
        assert summary.mae is not None and summary.mae > 0
        assert summary.ci_lower <= summary.ci_upper
        assert summary.ci_lower <= summary.primary_metric_value <= summary.ci_upper
