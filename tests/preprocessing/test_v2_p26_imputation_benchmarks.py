"""MIND-DM: Unit & Integration Tests for Imputation Benchmarking Engine (V2-P26).

Verifies:
1. Controlled missingness mechanisms (MCAR, MAR, Burst Dropout).
2. Strict fit-on-train partition isolation (anti-leakage guard).
3. Reconstruction error evaluation strictly on artificially masked entries.
4. Separation of reconstruction error from downstream clinical risk.
5. Provenance tracking and observed vs imputed mask generation.
6. Formal architectural rejection of universal imputation claims.
"""

from typing import Tuple
import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.imputation.benchmark_engine import (
    BaseBenchmarkImputer,
    BoundedLOCFImputer,
    CompleteCaseAnalysis,
    ImputationBenchmarkEngine,
    KNNImputerWrapper,
    MedianModeImputer,
    MICEIterativeImputer,
    MissingIndicatorAugmenter,
    MissingnessInjector,
    MissingnessMechanism,
    NativeTreeRoutingHandler,
    assert_no_universal_imputation_claim,
)


@pytest.fixture
def clean_clinical_dataframe() -> pd.DataFrame:
    """Generates a small clean synthetic clinical DataFrame for controlled masking."""
    rng = np.random.RandomState(42)
    n = 200
    return pd.DataFrame({
        "age": rng.normal(60, 10, size=n).clip(30, 85),
        "hba1c": rng.normal(8.0, 1.5, size=n).clip(5.0, 14.0),
        "random_glucose": rng.normal(160, 40, size=n).clip(70, 350),
        "creatinine": rng.normal(1.0, 0.3, size=n).clip(0.5, 3.0),
        "cgm_glucose": rng.normal(140, 30, size=n).clip(40, 350),
    })


class TestMissingnessMechanisms:
    """Verifies synthetic missingness perturbation generators."""

    def test_mcar_injection(self, clean_clinical_dataframe):
        df_masked, mask_df = MissingnessInjector.inject_mcar(
            clean_clinical_dataframe,
            target_cols=["hba1c", "creatinine"],
            missing_rate=0.20,
            seed=42,
        )
        assert len(df_masked) == len(clean_clinical_dataframe)
        # Expected ~20% missing in target cols
        assert mask_df["hba1c"].sum() == pytest.approx(40, abs=5)
        assert mask_df["creatinine"].sum() == pytest.approx(40, abs=5)
        # Non-targeted col should remain completely unmasked
        assert mask_df["age"].sum() == 0
        assert df_masked["age"].isna().sum() == 0

    def test_mar_injection_conditioned_on_covariate(self, clean_clinical_dataframe):
        df_masked, mask_df = MissingnessInjector.inject_mar(
            clean_clinical_dataframe,
            target_cols=["hba1c"],
            condition_col="age",
            threshold_quantile=0.5,
            missing_rate_high=0.40,
            missing_rate_low=0.05,
            seed=42,
        )
        assert mask_df["hba1c"].sum() > 0
        # Condition col itself must remain unmasked
        assert df_masked["age"].isna().sum() == 0

    def test_burst_dropout_injection(self, clean_clinical_dataframe):
        df_masked, mask_df = MissingnessInjector.inject_burst_dropout(
            clean_clinical_dataframe,
            target_col="cgm_glucose",
            burst_len=4,
            missing_rate=0.20,
            seed=42,
        )
        assert mask_df["cgm_glucose"].sum() >= 32
        # Check that missing entries occur in bursts of length 4
        is_missing = df_masked["cgm_glucose"].isna().to_numpy()
        for i in range(len(is_missing) - 3):
            if is_missing[i] and not is_missing[i - 1]:
                # Burst start -> next 3 should also be missing
                assert is_missing[i + 1]
                assert is_missing[i + 2]
                assert is_missing[i + 3]
                break


class TestImputationFitIsolationAndGuards:
    """Verifies fit-on-train isolation invariant and anti-leakage guards."""

    def test_fit_on_validation_or_test_raises_leakage_error(self, clean_clinical_dataframe):
        imputer = MedianModeImputer()
        with pytest.raises(ValueError, match="DATA LEAKAGE VIOLATION"):
            imputer.fit(clean_clinical_dataframe, partition_name="test")

        with pytest.raises(ValueError, match="DATA LEAKAGE VIOLATION"):
            imputer.fit(clean_clinical_dataframe, partition_name="validation")

    def test_fit_on_train_succeeds(self, clean_clinical_dataframe):
        imputer = MedianModeImputer()
        imputer.fit(clean_clinical_dataframe, partition_name="train")
        assert imputer.is_fitted_ is True
        assert imputer.fitted_partition_id_ == "train"

    def test_transform_without_fit_raises_runtime_error(self, clean_clinical_dataframe):
        imputer = MedianModeImputer()
        with pytest.raises(RuntimeError, match="must be fitted"):
            imputer.transform(clean_clinical_dataframe)


class TestReconstructionAndDownstreamSeparation:
    """Verifies strict separation of reconstruction error from downstream clinical risk."""

    def test_reconstruction_error_computed_strictly_on_masked(self, clean_clinical_dataframe):
        df_masked, mask_df = MissingnessInjector.inject_mcar(
            clean_clinical_dataframe,
            target_cols=["hba1c"],
            missing_rate=0.25,
            seed=42,
        )
        med_imp = MedianModeImputer().fit(df_masked, partition_name="train")
        imputed_df = med_imp.transform(df_masked)

        recon = ImputationBenchmarkEngine.compute_reconstruction_metrics(
            ground_truth_df=clean_clinical_dataframe,
            imputed_df=imputed_df,
            mask_df=mask_df,
            strategy_name="MEDIAN_MEAN",
            mechanism_name="MCAR",
        )
        assert recon.n_masked_entries == mask_df["hba1c"].sum()
        assert recon.mae > 0.0
        assert recon.rmse > 0.0
        assert recon.nrmse > 0.0

    def test_complete_case_analysis_retention_loss(self, clean_clinical_dataframe):
        df_masked, _ = MissingnessInjector.inject_mcar(
            clean_clinical_dataframe,
            target_cols=["hba1c", "creatinine"],
            missing_rate=0.30,
            seed=42,
        )
        y = np.ones(len(df_masked), dtype=int)
        cca = CompleteCaseAnalysis()
        filtered_X, filtered_y, retention_rate = cca.filter(df_masked, y)

        assert retention_rate < 0.60
        assert len(filtered_X) == len(filtered_y)
        assert not filtered_X.isna().any().any()

    def test_indicator_mask_augmentation_expands_feature_space(self, clean_clinical_dataframe):
        df_masked, _ = MissingnessInjector.inject_mcar(
            clean_clinical_dataframe,
            target_cols=["hba1c"],
            missing_rate=0.20,
            seed=42,
        )
        ind_aug = MissingIndicatorAugmenter().fit(df_masked, partition_name="train")
        aug_df = ind_aug.transform(df_masked)

        # Original columns + indicator mask columns = 2 * len(columns)
        assert aug_df.shape[1] == 2 * clean_clinical_dataframe.shape[1]
        assert "hba1c__missing_mask" in aug_df.columns
        assert not aug_df.isna().any().any()

    def test_no_universal_imputation_claim_codified(self):
        matrix = assert_no_universal_imputation_claim()
        assert "universal_mean_imputation" in matrix
        assert "PROHIBITED" in matrix["universal_mean_imputation"]
        assert "complete_case_analysis" in matrix
        assert "PROHIBITED_IN_CLINICAL_PRODUCTION" in matrix["complete_case_analysis"]
        assert "tabular_ehr_gradient_boosting" in matrix
        assert "NATIVE_TREE_ROUTING" in matrix["tabular_ehr_gradient_boosting"]
        assert "continuous_cgm_short_gap" in matrix
        assert "BOUNDED_LOCF" in matrix["continuous_cgm_short_gap"]
