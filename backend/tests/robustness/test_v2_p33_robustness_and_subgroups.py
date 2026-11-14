"""Unit and integration tests for MIND-DM Subgroup Fairness, Robustness Suite, and Drift Monitoring (V2-P33)."""

import json
from pathlib import Path
import pytest
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from mind_dm.evaluation.robustness import (
    DriftAndShiftMonitor,
    DriftMetricRecord,
    DriftSeverity,
    PerturbationResult,
    PerturbationType,
    RobustnessStressSuite,
    SubgroupDisparity,
    SubgroupFairnessEvaluator,
    SubgroupMetrics,
    compute_brier_score,
    compute_expected_calibration_error,
)


@pytest.fixture
def synthetic_classification_data():
    """Generates synthetic classification dataset with demographic subgroup labels."""
    np.random.seed(42)
    n = 300
    age = np.random.uniform(25, 80, size=n)
    gender = np.random.choice(["MALE", "FEMALE"], size=n, p=[0.55, 0.45])
    glucose = np.random.normal(130, 30, size=n)

    # True probability depends on glucose and age
    logits = -3.0 + 0.02 * glucose + 0.01 * age
    probs = 1.0 / (1.0 + np.exp(-logits))
    y_true = (np.random.uniform(0, 1, size=n) < probs).astype(int)
    # Calibrated probabilities with slight noise
    y_prob = np.clip(probs + np.random.normal(0, 0.05, size=n), 0.01, 0.99)

    df = pd.DataFrame({
        "age": age,
        "gender": gender,
        "glucose": glucose,
        "y_true": y_true,
        "y_prob": y_prob,
    })
    df["age_bracket"] = pd.cut(df["age"], bins=[0, 45, 65, 120], labels=["<45", "45-65", ">=65"])
    return df


class TestSubgroupFairnessEvaluator:
    """Tests for subgroup performance estimation, confidence intervals, and fairness gates."""

    def test_evaluate_subgroup_point_estimates_and_ci(self, synthetic_classification_data):
        df = synthetic_classification_data
        evaluator = SubgroupFairnessEvaluator(n_bootstraps=100, ci_alpha=0.05, random_seed=42)

        male_mask = df["gender"] == "MALE"
        rec = evaluator.evaluate_subgroup(
            y_true=df.loc[male_mask, "y_true"].to_numpy(),
            y_prob=df.loc[male_mask, "y_prob"].to_numpy(),
            subgroup_category="gender",
            subgroup_value="MALE",
        )

        assert not rec.is_suppressed
        assert rec.sample_size == int(male_mask.sum())
        assert rec.auroc is not None
        assert 0.5 <= rec.auroc <= 1.0
        assert rec.auroc_ci_lower is not None and rec.auroc_ci_upper is not None
        assert rec.auroc_ci_lower <= rec.auroc <= rec.auroc_ci_upper
        assert rec.brier_score is not None and rec.brier_score <= 0.25
        assert rec.ece is not None and rec.ece <= 0.15
        assert rec.tpr is not None and rec.fpr is not None

    def test_subgroup_privacy_suppression_cell_count_under_10(self):
        evaluator = SubgroupFairnessEvaluator(n_bootstraps=50, random_seed=42)
        # N = 7 (under privacy threshold of 10)
        y_small = np.array([0, 1, 0, 1, 0, 0, 1])
        p_small = np.array([0.2, 0.7, 0.3, 0.8, 0.1, 0.4, 0.9])

        rec = evaluator.evaluate_subgroup(
            y_true=y_small,
            y_prob=p_small,
            subgroup_category="rare_ethnicity",
            subgroup_value="Cohort_X",
        )

        assert rec.is_suppressed is True
        assert rec.sample_size == 7
        assert rec.auroc is None
        assert rec.brier_score is None
        assert "minimum privacy threshold" in str(rec.suppression_reason)

    def test_single_class_degenerate_subgroup(self):
        evaluator = SubgroupFairnessEvaluator(n_bootstraps=50, random_seed=42)
        # All 0s
        y_all_zero = np.zeros(25, dtype=int)
        p_vals = np.full(25, 0.1)

        rec = evaluator.evaluate_subgroup(
            y_true=y_all_zero,
            y_prob=p_vals,
            subgroup_category="risk_tier",
            subgroup_value="ultra_low",
        )

        assert rec.is_suppressed is True
        assert rec.sample_size == 25
        assert "Single class present" in str(rec.suppression_reason)

    def test_compute_pairwise_disparity_and_fdr(self, synthetic_classification_data):
        df = synthetic_classification_data
        evaluator = SubgroupFairnessEvaluator(n_bootstraps=50, random_seed=42)

        subgroup_defs = {
            "gender": df["gender"],
            "age_bracket": df["age_bracket"],
        }
        records = evaluator.evaluate_all_subgroups(
            df=df,
            y_true_col="y_true",
            y_prob_col="y_prob",
            subgroup_definitions=subgroup_defs,
        )

        disp = evaluator.compute_pairwise_disparity(
            subgroup_records=records,
            category="gender",
            group_a_name="MALE",
            group_b_name="FEMALE",
            max_allowed_delta_auc=0.10,
            max_allowed_delta_tpr=0.15,
        )

        assert disp.category == "gender"
        assert disp.group_a == "MALE"
        assert disp.group_b == "FEMALE"
        assert disp.delta_auroc >= 0.0
        assert disp.delta_tpr >= 0.0
        assert 0.0 <= disp.p_value_raw <= 1.0

        # Test FDR adjustment
        disparities = [disp]
        adjusted = SubgroupFairnessEvaluator.adjust_disparities_fdr(disparities, alpha=0.05)
        assert len(adjusted) == 1
        assert adjusted[0].p_value_fdr >= adjusted[0].p_value_raw


class TestRobustnessStressSuite:
    """Tests for data corruptions, measurement noise, block gaps, and missingness gates."""

    @pytest.fixture
    def sample_features(self):
        np.random.seed(42)
        n = 100
        return pd.DataFrame({
            "age": np.random.uniform(30, 70, size=n),
            "baseline_hba1c": np.random.uniform(5.5, 11.0, size=n),
            "fasting_glucose": np.random.uniform(90, 220, size=n),
            "systolic_bp": np.random.uniform(110, 160, size=n),
            "mean_inter_visit_days": np.random.uniform(30, 120, size=n),
            "pre_index_visit_count": np.random.randint(2, 10, size=n),
            "has_metformin": np.random.choice([0, 1], size=n),
            "has_insulin": np.random.choice([0, 1], size=n),
        })

    def test_inject_missingness_mcar(self, sample_features):
        suite = RobustnessStressSuite(random_seed=42)
        X_pert = suite.inject_missingness(sample_features, rate=0.20, mechanism=PerturbationType.MISSINGNESS_MCAR)

        # Roughly 20% of numeric values should be NaN
        numeric_cols = sample_features.select_dtypes(include=[np.number]).columns
        nan_rate = X_pert[numeric_cols].isna().mean().mean()
        assert 0.15 <= nan_rate <= 0.25

    def test_inject_missingness_target_features(self, sample_features):
        suite = RobustnessStressSuite(random_seed=42)
        target_cols = ["baseline_hba1c", "fasting_glucose"]
        X_pert = suite.inject_missingness(
            sample_features,
            rate=0.30,
            mechanism=PerturbationType.MISSINGNESS_MCAR,
            target_features=target_cols,
        )

        assert X_pert["age"].isna().sum() == 0  # Untargeted column untouched
        assert X_pert[target_cols].isna().mean().mean() > 0.20

    def test_inject_gaussian_noise(self, sample_features):
        suite = RobustnessStressSuite(random_seed=42)
        orig_std = sample_features["fasting_glucose"].std()
        X_pert = suite.inject_gaussian_noise(
            sample_features,
            sigma_ratio=0.20,
            target_features=["fasting_glucose"],
        )

        pert_std = X_pert["fasting_glucose"].std()
        assert pert_std > orig_std
        # Mean should be roughly preserved (zero-mean perturbation)
        assert abs(X_pert["fasting_glucose"].mean() - sample_features["fasting_glucose"].mean()) < 5.0

    def test_inject_block_gap_dropout(self, sample_features):
        suite = RobustnessStressSuite(random_seed=42)
        orig_gap = sample_features["mean_inter_visit_days"].mean()
        X_pert = suite.inject_block_gap_dropout(sample_features, gap_severity=0.25)

        assert X_pert["mean_inter_visit_days"].mean() > orig_gap

    def test_remove_feature_channel(self, sample_features):
        suite = RobustnessStressSuite(random_seed=42)
        X_pert = suite.remove_feature_channel(sample_features, ["has_metformin", "has_insulin"])

        assert X_pert["has_metformin"].isna().all()
        assert X_pert["has_insulin"].isna().all()
        assert not X_pert["age"].isna().any()

    def test_inject_coding_errors(self, sample_features):
        suite = RobustnessStressSuite(random_seed=42)
        X_pert = suite.inject_coding_errors(sample_features, error_rate=0.10, binary_cols=["has_metformin"])

        diff_count = (X_pert["has_metformin"] != sample_features["has_metformin"]).sum()
        assert 5 <= diff_count <= 18

    def test_assert_no_real_world_mnar_inferred_valid(self):
        metadata = {
            "statutory_mnar_disclaimer": (
                "DO NOT INFER REAL-WORLD MNAR FROM SIMULATIONS: Simulated synthetic missingness and noise "
                "evaluate mathematical algorithmic stability only; real-world Missing Not At Random (MNAR) "
                "mechanisms in Indian outpatient clinics require prospective observational validation."
            )
        }
        RobustnessStressSuite.assert_no_real_world_mnar_inferred(metadata)

    def test_assert_no_real_world_mnar_inferred_raises_error_if_missing(self):
        invalid_metadata = {"statutory_mnar_disclaimer": "Simulations prove model works in real world."}
        with pytest.raises(ValueError, match="DO NOT INFER REAL-WORLD MNAR"):
            RobustnessStressSuite.assert_no_real_world_mnar_inferred(invalid_metadata)


class TestDriftAndShiftMonitor:
    """Tests for Population Stability Index, Wasserstein distance, and drift classification."""

    def test_psi_identical_distributions(self):
        np.random.seed(42)
        ref = np.random.normal(100, 15, size=1000)
        tgt = ref.copy()

        psi = DriftAndShiftMonitor.calculate_population_stability_index(ref, tgt)
        assert psi < 0.01
        assert DriftAndShiftMonitor.classify_psi(psi) == DriftSeverity.NEGLIGIBLE

    def test_psi_moderate_shift(self):
        np.random.seed(42)
        ref = np.random.normal(100, 15, size=1000)
        tgt = np.random.normal(105, 16, size=1000)  # Moderate shift

        psi = DriftAndShiftMonitor.calculate_population_stability_index(ref, tgt)
        severity = DriftAndShiftMonitor.classify_psi(psi)
        assert psi > 0.01

    def test_psi_significant_shift(self):
        np.random.seed(42)
        ref = np.random.normal(100, 15, size=1000)
        tgt = np.random.normal(130, 25, size=1000)  # Massive clinical shift

        psi = DriftAndShiftMonitor.calculate_population_stability_index(ref, tgt)
        assert psi >= 0.25
        assert DriftAndShiftMonitor.classify_psi(psi) == DriftSeverity.SIGNIFICANT

    def test_evaluate_feature_drift(self):
        np.random.seed(42)
        ref_s = pd.Series(np.random.normal(100, 10, size=500))
        tgt_s = pd.Series(np.random.normal(102, 10, size=500))

        rec = DriftAndShiftMonitor.evaluate_feature_drift(ref_s, tgt_s, feature_name="fasting_glucose")

        assert rec.feature_name == "fasting_glucose"
        assert rec.psi_score >= 0.0
        assert rec.wasserstein_distance >= 0.0
        assert 0.0 <= rec.ks_statistic <= 1.0
        assert 0.0 <= rec.ks_p_value <= 1.0
        assert rec.action_required != ""


class TestV2P33ManifestAndStatutoryInvariants:
    """Tests verifying V2-P33 manifest output, fairness gates, and Non-Device CDS constraints."""

    def test_manifest_file_exists_and_valid(self):
        manifest_path = Path("data/manifests/V2-P33_ROBUSTNESS_RESULTS.json")
        assert manifest_path.exists(), "Manifest V2-P33_ROBUSTNESS_RESULTS.json must exist"

        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        assert manifest["prompt_id"] == "V2-P33"
        assert manifest["metadata"]["is_diagnostic"] is False
        assert "Non-Device Clinical Decision Support" in manifest["metadata"]["regulatory_classification"]
        assert "DO NOT INFER REAL-WORLD MNAR FROM SIMULATIONS" in manifest["metadata"]["statutory_mnar_disclaimer"]

    def test_manifest_demographic_parity_gates(self):
        manifest_path = Path("data/manifests/V2-P33_ROBUSTNESS_RESULTS.json")
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        fairness = manifest["subgroup_fairness"]["demographic_parity_summary"]
        assert fairness["gender_parity_passed"] is True, "Gender parity gate must PASS"
        assert fairness["age_parity_passed"] is True, "Age parity gate must PASS"
        assert fairness["all_fairness_gates_passed"] is True, "All fairness gates must PASS"

    def test_manifest_missingness_robustness_gate(self):
        manifest_path = Path("data/manifests/V2-P33_ROBUSTNESS_RESULTS.json")
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        rob = manifest["robustness_perturbations"]
        assert rob["gate_30pct_missingness_passed"] is True, "30% lab missingness gate must PASS"
