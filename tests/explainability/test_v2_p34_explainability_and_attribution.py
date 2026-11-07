"""Tests for MIND-DM Explainability, TreeSHAP Attribution, and Temporal Provenance Service (V2-P34)."""

import re
import pytest
from catboost import CatBoostClassifier
import numpy as np
import pandas as pd

from mind_dm.evaluation.explainability import (
    CausalLanguageViolationError,
    EvidenceProvenance,
    ExplanationStabilityEvaluator,
    FeatureAttribution,
    GlobalExplanation,
    PatientExplanation,
    StabilityMetrics,
    TreeShapExplainer,
    assert_non_causal_language,
    FEATURE_CHANNEL_MAP,
    FEATURE_CLINICAL_LABELS,
)


@pytest.fixture
def mock_dataset_and_model():
    """Generates synthetic dataset and fits a compact CatBoost model for testing."""
    np.random.seed(42)
    feature_names = [
        "baseline_hba1c",
        "mean_fasting_glucose",
        "std_fasting_glucose",
        "hba1c_drift_pre_index",
        "age",
        "gender",
        "systolic_bp",
        "diastolic_bp",
        "has_metformin",
        "pdc_adherence_180d",
        "adherence_ci_width_95",
        "tier1_prescription_count",
    ]

    n_samples = 100
    X = pd.DataFrame(
        {
            "baseline_hba1c": np.random.uniform(5.5, 11.5, n_samples),
            "mean_fasting_glucose": np.random.uniform(90.0, 240.0, n_samples),
            "std_fasting_glucose": np.random.uniform(5.0, 45.0, n_samples),
            "hba1c_drift_pre_index": np.random.uniform(-1.0, 2.0, n_samples),
            "age": np.random.uniform(30.0, 75.0, n_samples),
            "gender": np.random.choice([0.0, 1.0], n_samples),
            "systolic_bp": np.random.uniform(110.0, 160.0, n_samples),
            "diastolic_bp": np.random.uniform(70.0, 95.0, n_samples),
            "has_metformin": np.random.choice([0.0, 1.0], n_samples),
            "pdc_adherence_180d": np.random.uniform(0.2, 1.0, n_samples),
            "adherence_ci_width_95": np.random.uniform(0.05, 0.35, n_samples),
            "tier1_prescription_count": np.random.randint(1, 10, n_samples).astype(float),
        }
    )

    # Risk function strongly aligned with baseline_hba1c and glucose
    logits = (
        0.8 * (X["baseline_hba1c"] - 7.0)
        + 0.01 * (X["mean_fasting_glucose"] - 130.0)
        - 1.5 * (X["pdc_adherence_180d"] - 0.8)
    )
    probs = 1.0 / (1.0 + np.exp(-logits))
    y = (probs >= 0.5).astype(int)

    model = CatBoostClassifier(iterations=20, depth=3, learning_rate=0.1, random_seed=42, verbose=False)
    model.fit(X, y)

    return model, feature_names, X, y


@pytest.fixture
def mock_history_df():
    """Generates synthetic patient history with 4-tier timestamps and medication semantics."""
    return pd.DataFrame(
        [
            {
                "patient_id": "PAT-TEST-001",
                "encounter_id": "ENC-001",
                "effective_time": "2023-01-15T09:30:00Z",
                "recorded_time": "2023-01-15T09:35:00Z",
                "hba1c_percent": 6.8,
                "fasting_glucose_mg_dl": 128.0,
                "systolic_bp": 124.0,
                "diastolic_bp": 82.0,
                "semantic_tier": "1_PRESCRIPTION",
                "is_diagnostic": False,
            },
            {
                "patient_id": "PAT-TEST-001",
                "encounter_id": "ENC-002",
                "effective_time": "2023-06-20T11:00:00Z",
                "recorded_time": "2023-06-20T11:15:00Z",
                "hba1c_percent": 8.6,
                "fasting_glucose_mg_dl": 182.0,
                "systolic_bp": 138.0,
                "diastolic_bp": 88.0,
                "semantic_tier": "2_DISPENSING",
                "is_diagnostic": False,
            },
        ]
    )


class TestExplainabilityAndAttribution:
    """Test suite for V2-P34 explainability and temporal attribution invariants."""

    def test_exact_shapley_additivity(self, mock_dataset_and_model):
        """Confirms exact Shapley additivity: sum(phi_j) + phi_0 == f(x) (residual < 1e-5)."""
        model, feature_names, X, _ = mock_dataset_and_model
        explainer = TreeShapExplainer(
            model=model,
            feature_names=feature_names,
            reference_cohort=X,
        )

        for i in range(5):
            pat_row = X.iloc[i]
            exp = explainer.explain_patient(
                patient_id=f"PAT-{i}",
                x_row=pat_row,
            )
            assert exp.shapley_additivity_error < 1e-5, f"Additivity error {exp.shapley_additivity_error} exceeds 1e-5"
            assert np.isclose(exp.raw_model_score, sum(a.shap_value for a in exp.all_attributions) + exp.base_value, atol=1e-5)

    def test_accelerators_and_decelerators_partitioning(self, mock_dataset_and_model):
        """Confirms risk accelerators (phi > 0) and decelerators (phi < 0) are properly classified."""
        model, feature_names, X, _ = mock_dataset_and_model
        explainer = TreeShapExplainer(
            model=model,
            feature_names=feature_names,
            reference_cohort=X,
        )

        exp = explainer.explain_patient(patient_id="PAT-TEST", x_row=X.iloc[0])

        for acc in exp.top_accelerators:
            assert acc.direction == "ACCELERATOR"
            assert acc.shap_value > 0

        for dec in exp.top_decelerators:
            assert dec.direction == "DECELERATOR"
            assert dec.shap_value < 0

    def test_relative_importance_percentage_sum(self, mock_dataset_and_model):
        """Confirms relative importance percentages sum to approximately 100%."""
        model, feature_names, X, _ = mock_dataset_and_model
        explainer = TreeShapExplainer(
            model=model,
            feature_names=feature_names,
            reference_cohort=X,
        )

        exp = explainer.explain_patient(patient_id="PAT-TEST", x_row=X.iloc[0])
        total_pct = sum(a.relative_importance_pct for a in exp.all_attributions)
        assert np.isclose(total_pct, 100.0, atol=1.0)

    def test_evidence_provenance_resolution(self, mock_dataset_and_model, mock_history_df):
        """Confirms feature provenance successfully links to encounter ID, timestamps, and model version."""
        model, feature_names, X, _ = mock_dataset_and_model
        explainer = TreeShapExplainer(
            model=model,
            feature_names=feature_names,
            reference_cohort=X,
            model_version="v2.0-test-version",
        )

        exp = explainer.explain_patient(
            patient_id="PAT-TEST-001",
            x_row=X.iloc[0],
            raw_history_df=mock_history_df,
        )

        hba1c_att = next(a for a in exp.all_attributions if a.feature_name == "baseline_hba1c")
        assert hba1c_att.provenance.encounter_id == "ENC-001"
        assert hba1c_att.provenance.effective_time == "2023-01-15T09:30:00Z"
        assert hba1c_att.provenance.model_version == "v2.0-test-version"
        assert "Laboratory" in hba1c_att.provenance.source_record_type

    def test_non_causal_language_guard_catches_violations(self):
        """Confirms assert_non_causal_language raises CausalLanguageViolationError on forbidden terms."""
        forbidden_phrases = [
            "The elevated HbA1c caused the patient deterioration.",
            "High glucose causes severe cardiovascular damage.",
            "Risk increased due to non-adherence.",
            "Lack of medication led to hyperglycemia.",
            "Adverse outcome was the result of low PDC.",
            "The score was elevated because of age.",
        ]

        for phrase in forbidden_phrases:
            with pytest.raises(CausalLanguageViolationError):
                assert_non_causal_language(phrase)

    def test_non_causal_language_guard_passes_approved_terms(self):
        """Confirms assert_non_causal_language passes valid statistical attribution terminology."""
        approved_phrases = [
            "Baseline HbA1c is statistically associated with higher estimated risk score.",
            "Continuous PDC adherence identified as an empirical risk decelerator.",
            "Model feature weights reflect empirical correlation across longitudinal cohort.",
            "Statistical attribution indicates elevated risk trajectory.",
        ]

        for phrase in approved_phrases:
            assert_non_causal_language(phrase)  # Should not raise

    def test_glanceable_summary_format(self, mock_dataset_and_model):
        """Confirms glanceable clinical summary is concise, non-causal, and informative."""
        model, feature_names, X, _ = mock_dataset_and_model
        explainer = TreeShapExplainer(
            model=model,
            feature_names=feature_names,
            reference_cohort=X,
        )

        exp = explainer.explain_patient(
            patient_id="PAT-TEST-99",
            x_row=X.iloc[0],
            predicted_prob=0.85,
        )

        assert "CDS RISK GLANCE" in exp.clinical_glance_summary
        assert "ELEVATED RISK" in exp.clinical_glance_summary
        assert len(exp.clinical_glance_summary) < 500
        assert_non_causal_language(exp.clinical_glance_summary)

    def test_perturbation_stability_metric_evaluation(self, mock_dataset_and_model):
        """Confirms explanation stability evaluator measures Spearman rank correlation under perturbation."""
        model, feature_names, X, _ = mock_dataset_and_model
        explainer = TreeShapExplainer(
            model=model,
            feature_names=feature_names,
            reference_cohort=X,
        )

        stability = ExplanationStabilityEvaluator.evaluate_perturbation_stability(
            explainer=explainer,
            X_eval=X.iloc[:30],
            epsilons=[0.01, 0.05],
            random_seed=42,
        )

        assert "noise_eps_01pct" in stability
        assert "noise_eps_05pct" in stability
        assert stability["noise_eps_01pct"].mean_spearman_rho >= 0.90
        assert stability["noise_eps_01pct"].top_k_jaccard_overlap >= 0.80

    def test_bootstrap_rank_stability(self, mock_dataset_and_model):
        """Confirms bootstrap resampling rank stability returns high agreement (rho >= 0.90)."""
        model, feature_names, X, _ = mock_dataset_and_model
        explainer = TreeShapExplainer(
            model=model,
            feature_names=feature_names,
            reference_cohort=X,
        )

        boot_rho = ExplanationStabilityEvaluator.evaluate_bootstrap_stability(
            explainer=explainer,
            X_eval=X,
            n_bootstraps=10,
            random_seed=42,
        )

        assert boot_rho >= 0.90

    def test_global_explanation(self, mock_dataset_and_model):
        """Confirms global explanation correctly ranks top features and computes channel share."""
        model, feature_names, X, _ = mock_dataset_and_model
        explainer = TreeShapExplainer(
            model=model,
            feature_names=feature_names,
            reference_cohort=X,
        )

        glob = explainer.explain_global(X)
        assert len(glob.top_predictive_features) <= 10
        assert len(glob.mean_abs_shap) == len(feature_names)
        assert "baseline_hba1c" in glob.top_predictive_features

    def test_statutory_non_diagnostic_invariant(self, mock_dataset_and_model):
        """Confirms statutory non-device CDS invariant is_diagnostic: false is permanently asserted."""
        model, feature_names, X, _ = mock_dataset_and_model
        explainer = TreeShapExplainer(
            model=model,
            feature_names=feature_names,
            reference_cohort=X,
        )

        exp = explainer.explain_patient(patient_id="PAT-TEST", x_row=X.iloc[0])
        assert exp.is_diagnostic is False
        assert "NON-DEVICE CLINICAL DECISION SUPPORT" in exp.statutory_disclaimer
