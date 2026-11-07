"""Tests for MIND-DM External Validation, Multi-Site Evaluation, and Formal Research Decision (V2-P35)."""

import pytest
from catboost import CatBoostClassifier
import numpy as np
import pandas as pd

from mind_dm.evaluation.calibration import CalibrationMethod, ModelCalibrator
from mind_dm.evaluation.external_validation import (
    CohortValidationResult,
    CohortValidationType,
    ExternalValidationEngine,
    FalseAlertBurdenMetrics,
    FormalResearchDecision,
    ResearchRecommendation,
)


@pytest.fixture
def mock_validation_setup():
    """Generates synthetic dataset, fitted CatBoost model, and calibrator for testing."""
    np.random.seed(42)
    features = [
        "baseline_hba1c",
        "mean_fasting_glucose",
        "std_fasting_glucose",
        "hba1c_drift_pre_index",
        "age",
        "gender",
        "systolic_bp",
        "pdc_adherence_180d",
        "adherence_ci_width_95",
        "tier1_prescription_count",
    ]

    n_samples = 200
    X = pd.DataFrame(
        {
            "baseline_hba1c": np.random.uniform(5.5, 11.5, n_samples),
            "mean_fasting_glucose": np.random.uniform(90.0, 240.0, n_samples),
            "std_fasting_glucose": np.random.uniform(5.0, 45.0, n_samples),
            "hba1c_drift_pre_index": np.random.uniform(-1.0, 2.0, n_samples),
            "age": np.random.uniform(30.0, 75.0, n_samples),
            "gender": np.random.choice([0.0, 1.0], n_samples),
            "systolic_bp": np.random.uniform(110.0, 160.0, n_samples),
            "pdc_adherence_180d": np.random.uniform(0.2, 1.0, n_samples),
            "adherence_ci_width_95": np.random.uniform(0.05, 0.35, n_samples),
            "tier1_prescription_count": np.random.randint(1, 10, n_samples).astype(float),
        }
    )

    logits = 0.8 * (X["baseline_hba1c"] - 7.0) + 0.01 * (X["mean_fasting_glucose"] - 130.0)
    probs = 1.0 / (1.0 + np.exp(-logits))
    y = (probs >= 0.5).astype(int)

    cat_model = CatBoostClassifier(iterations=20, depth=3, learning_rate=0.1, random_seed=42, verbose=False)
    cat_model.fit(X, y)

    raw_probs = cat_model.predict_proba(X)[:, 1]
    calibrator = ModelCalibrator(random_seed=42).fit(raw_probs, y, method=CalibrationMethod.TEMPERATURE)

    return cat_model, calibrator, features, X, y


class TestExternalValidationAndDecision:
    """Test suite for V2-P35 external validation invariants and formal research decisions."""

    def test_internal_random_split_cannot_claim_external_validation(self, mock_validation_setup):
        """Inviolable Acceptance Gate: Internal random split must NEVER claim external validation."""
        cat_model, calibrator, features, X, y = mock_validation_setup

        res = ExternalValidationEngine.evaluate_cohort(
            cat_model=cat_model,
            calibrator=calibrator,
            features=features,
            X_df=X,
            y_arr=y,
            cohort_name="Internal Random Holdout",
            validation_type=CohortValidationType.INTERNAL_RANDOM_SPLIT,
        )

        assert res.is_external_validation_claim is False
        assert res.validation_type == CohortValidationType.INTERNAL_RANDOM_SPLIT

    def test_temporal_cohort_evaluation(self, mock_validation_setup):
        """Confirms temporal split evaluation between early and late cohorts."""
        cat_model, calibrator, features, X, y = mock_validation_setup

        # Construct synthetic chronological patient records
        patient_ids = [f"PAT-{i:03d}" for i in range(len(X))]
        feat_df = X.copy()
        feat_df["patient_id"] = patient_ids
        feat_df["deterioration_event"] = y

        raw_df = pd.DataFrame(
            {
                "patient_id": patient_ids,
                "effective_time": ["2024-03-01"] * 100 + ["2024-09-01"] * 100,
            }
        )

        res_early, res_late = ExternalValidationEngine.evaluate_temporal_cohort(
            cat_model=cat_model,
            calibrator=calibrator,
            features=features,
            feat_df=feat_df,
            raw_df=raw_df,
            split_date="2024-06-30",
        )

        assert res_early.n_patients == 100
        assert res_late.n_patients == 100
        assert res_early.validation_type == CohortValidationType.TEMPORAL_SPLIT
        assert res_late.validation_type == CohortValidationType.TEMPORAL_SPLIT
        assert res_early.auroc >= 0.85
        assert res_late.auroc >= 0.85

    def test_cross_domain_negative_finding_preservation(self, mock_validation_setup):
        """Inviolable Acceptance Gate: Must preserve negative findings on out-of-domain transfer."""
        cat_model, calibrator, features, _, _ = mock_validation_setup

        res = ExternalValidationEngine.evaluate_cross_domain_transfer(
            cat_model=cat_model,
            calibrator=calibrator,
            features=features,
            n_samples=100,
            random_seed=42,
        )

        assert res.validation_type == CohortValidationType.CROSS_DOMAIN_INDEPENDENT
        assert res.is_external_validation_claim is False  # Denied due to domain shift
        assert res.domain_shift_severity == "SEVERE"
        assert "NEGATIVE FINDING" in res.notes
        assert res.auroc < 0.65  # Expected collapse under cross-domain mismatch

    def test_false_alert_burden_metrics(self, mock_validation_setup):
        """Confirms clinician alert burden is bounded under operational warning thresholds."""
        cat_model, calibrator, features, X, y = mock_validation_setup

        alert_metrics = ExternalValidationEngine.evaluate_false_alert_burden(
            cat_model=cat_model,
            calibrator=calibrator,
            features=features,
            X_test=X,
            y_test=y,
        )

        assert "AMBER_ROUTINE_MONITORING" in alert_metrics
        assert "ORANGE_EARLY_INTERVENTION" in alert_metrics
        assert "RED_INTENSIVE_SPECIALIST" in alert_metrics

        red = alert_metrics["RED_INTENSIVE_SPECIALIST"]
        assert red.false_alerts_per_100_consults <= 10.0
        assert red.burden_acceptable is True

    def test_formal_research_decision_synthesis_pass(self, mock_validation_setup):
        """Confirms formal research decision synthesizes CONTINUE_TO_PILOT when gates pass."""
        cat_model, calibrator, features, X, y = mock_validation_setup

        res_internal = ExternalValidationEngine.evaluate_cohort(
            cat_model=cat_model,
            calibrator=calibrator,
            features=features,
            X_df=X,
            y_arr=y,
            cohort_name="Internal Holdout",
            validation_type=CohortValidationType.INTERNAL_RANDOM_SPLIT,
        )
        res_cross = ExternalValidationEngine.evaluate_cross_domain_transfer(
            cat_model=cat_model,
            calibrator=calibrator,
            features=features,
            n_samples=50,
            random_seed=42,
        )
        alert_metrics = ExternalValidationEngine.evaluate_false_alert_burden(
            cat_model=cat_model,
            calibrator=calibrator,
            features=features,
            X_test=X,
            y_test=y,
        )

        decision = ExternalValidationEngine.synthesize_formal_decision(
            validation_results=[res_internal, res_cross],
            alert_burden=alert_metrics,
            workflow_readiness_score=0.92,
        )

        assert decision.decision == ResearchRecommendation.CONTINUE_TO_PILOT
        assert decision.gate_id == "G6_INDEPENDENT_VALIDATION"
        assert decision.phase_5_disposition == "PHASE_5_CLOSED_APPROVED"
        assert len(decision.mandatory_operational_conditions) >= 5
        assert len(decision.prohibited_deployment_modes) >= 3
        assert decision.is_diagnostic is False

    def test_statutory_non_diagnostic_watermark_in_decision(self, mock_validation_setup):
        """Confirms statutory Non-Device CDS watermark is permanently asserted."""
        cat_model, calibrator, features, X, y = mock_validation_setup

        res_internal = ExternalValidationEngine.evaluate_cohort(
            cat_model=cat_model,
            calibrator=calibrator,
            features=features,
            X_df=X,
            y_arr=y,
            cohort_name="Internal Holdout",
            validation_type=CohortValidationType.INTERNAL_RANDOM_SPLIT,
        )
        res_cross = ExternalValidationEngine.evaluate_cross_domain_transfer(
            cat_model=cat_model,
            calibrator=calibrator,
            features=features,
            n_samples=50,
            random_seed=42,
        )
        alert_metrics = ExternalValidationEngine.evaluate_false_alert_burden(
            cat_model=cat_model,
            calibrator=calibrator,
            features=features,
            X_test=X,
            y_test=y,
        )

        decision = ExternalValidationEngine.synthesize_formal_decision(
            validation_results=[res_internal, res_cross],
            alert_burden=alert_metrics,
        )

        assert decision.is_diagnostic is False
        assert "Non-Device Clinical Decision Support" in decision.regulatory_classification
