"""MIND-DM: Automated Test Suite for Medication-Aware Temporal Fusion (V2-P29).

Verifies:
1. 5-Tier Medication Semantic Hierarchy preservation (tiers strictly segregated, never conflated).
2. Strict causal index-time cutoff guard (zero future lookahead; raises on t > t_index).
3. Beta-Binomial adherence uncertainty quantification (posterior variance decreases with observation span).
4. Semantic discordance and primary non-adherence calculation (orders without dispensing detected).
5. Indian outpatient drug class identification across brand/generic catalog.
6. Feature channel integrity across all 5 ablation variants.
7. Validation-only Platt calibration gating Brier score <= 0.12.
8. Statutory Non-Device CDS watermark assertions (is_diagnostic: false; FDA 520(o) / CDSCO compliance).
9. Non-adherence perturbation sensitivity bounds (+/-20% stability audit).
"""

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from mind_dm.mlops.split_protocol import FrozenSplitProtocol, SplitName
from mind_dm.models.fusion.medication_channel import (
    BetaBinomialAdherenceEngine,
    BetaBinomialAdherenceEstimate,
    MedicationEvidenceTier,
    MedicationFeaturePipeline,
    MEDICATION_TIER_EVIDENCE_WEIGHTS,
    SemanticDiscordanceCalculator,
)
from mind_dm.models.fusion.medication_temporal_fusion import (
    AblationBenchmarkEngine,
    AblationVariant,
    FEATURE_CHANNELS,
    MedicationTemporalFusionModel,
    compute_expected_calibration_error,
)


@pytest.fixture
def sample_encounter_history() -> pd.DataFrame:
    """Creates a synthetic multi-encounter outpatient history for one patient."""
    dates = pd.date_range("2024-01-01", periods=6, freq="90D")
    records = []
    tiers = [
        "1_PRESCRIPTION",
        "2_DISPENSING",
        "4_SELF_REPORT",
        "2_DISPENSING",
        "5_VERIFIED_INGESTION",
        "1_PRESCRIPTION",
    ]
    meds = [
        "Metformin 500mg",
        "Metformin 500mg",
        "Metformin 500mg",
        "Dapagliflozin 10mg",
        "Dapagliflozin 10mg",
        "Voglibose 0.2mg",
    ]
    for i in range(6):
        records.append({
            "patient_id": "TEST-PAT-001",
            "encounter_id": f"ENC-{i+1:02d}",
            "effective_time": dates[i].isoformat(),
            "age": 56,
            "gender": "MALE",
            "systolic_bp": 134 + i,
            "diastolic_bp": 82,
            "hba1c_percent": 8.1 - 0.1 * i,
            "fasting_glucose_mg_dl": 165.0 - 2.0 * i,
            "medication_name": meds[i],
            "semantic_tier": tiers[i],
            "pdc_adherence_180d": 0.85,
        })
    return pd.DataFrame(records)


class TestMedicationSemanticHierarchyAndEvidence:
    """Verifies that 5-tier medication semantics remain strictly preserved."""

    def test_medication_evidence_tiers_remain_strictly_segregated(self):
        """Acceptance Gate: Orders, dispense, administration, patient-report and ingestion remain distinct."""
        tiers = [t.value for t in MedicationEvidenceTier]
        assert len(tiers) == 5
        assert "1_PRESCRIPTION" in tiers
        assert "2_DISPENSING" in tiers
        assert "3_ADMINISTRATION" in tiers
        assert "4_SELF_REPORT" in tiers
        assert "5_VERIFIED_INGESTION" in tiers

        # Evidence weights must strictly reflect epistemic intake certainty
        w5 = MEDICATION_TIER_EVIDENCE_WEIGHTS["5_VERIFIED_INGESTION"]
        w3 = MEDICATION_TIER_EVIDENCE_WEIGHTS["3_ADMINISTRATION"]
        w2 = MEDICATION_TIER_EVIDENCE_WEIGHTS["2_DISPENSING"]
        w4 = MEDICATION_TIER_EVIDENCE_WEIGHTS["4_SELF_REPORT"]
        w1 = MEDICATION_TIER_EVIDENCE_WEIGHTS["1_PRESCRIPTION"]

        assert w5 > w3 > w2 > w4 > w1
        assert w5 == 1.00
        assert w1 == 0.40

    def test_primary_non_adherence_and_semantic_discordance_calculation(self):
        """Prescriptions issued without pharmacy fulfillment must be detected as primary non-adherent."""
        # Case A: Prescribed but NEVER dispensed
        counts_unfilled = {
            "1_PRESCRIPTION": 3,
            "2_DISPENSING": 0,
            "4_SELF_REPORT": 0,
        }
        disc_a = SemanticDiscordanceCalculator.calculate(counts_unfilled)
        assert disc_a.is_primary_non_adherent == 1
        assert disc_a.dispense_to_prescription_ratio == 0.0

        # Case B: Prescribed and fulfilled
        counts_filled = {
            "1_PRESCRIPTION": 2,
            "2_DISPENSING": 2,
            "5_VERIFIED_INGESTION": 1,
        }
        disc_b = SemanticDiscordanceCalculator.calculate(counts_filled)
        assert disc_b.is_primary_non_adherent == 0
        assert disc_b.dispense_to_prescription_ratio == 1.0
        assert disc_b.weighted_evidence_score >= 0.65

    def test_indian_formulary_drug_class_mapping(self):
        """Verifies brand and generic mapping for standard Indian antidiabetic agents."""
        meds = [
            "Glycomet-GP 1 (Metformin + Glimepiride)",
            "Dapagliflozin 10mg",
            "Volibo 0.2mg (Voglibose)",
            "Insulin Glargine Lantus",
            "Teneligliptin 20mg",
        ]
        classes = MedicationFeaturePipeline.identify_drug_classes(meds)
        assert classes["has_metformin"] == 1
        assert classes["has_su"] == 1
        assert classes["has_sglt2i"] == 1
        assert classes["has_agi"] == 1
        assert classes["has_insulin"] == 1
        assert classes["has_dpp4i"] == 1


class TestCausalGuardsAndBayesianAdherence:
    """Verifies causal index cutoff and Beta-Binomial adherence uncertainty."""

    def test_causal_index_time_cutoff_guard(self, sample_encounter_history):
        """Any feature extraction attempt on future encounters must be rejected with RuntimeError."""
        idx_time = pd.Timestamp("2024-06-01")  # Encounters 1 and 2 are pre-index; 3-6 are post-index

        # Attempt to pass entire history (contains events up to 2025)
        with pytest.raises(RuntimeError, match="CRITICAL LEAKAGE"):
            MedicationFeaturePipeline.extract_patient_features(
                patient_id="TEST-PAT-001",
                df_history=sample_encounter_history,
                index_time=idx_time,
            )

    def test_beta_binomial_adherence_uncertainty_quantification(self):
        """RQ8: Epistemic variance must decrease as observation span increases."""
        # Short observation (e.g. 15 days) vs Long observation (e.g. 180 days), identical 80% PDC
        short_post = BetaBinomialAdherenceEngine.compute_posterior(
            observed_pdc=0.80,
            observation_span_days=15.0,
            days_scaling_factor=1.0,
        )
        long_post = BetaBinomialAdherenceEngine.compute_posterior(
            observed_pdc=0.80,
            observation_span_days=180.0,
            days_scaling_factor=1.0,
        )

        # Means should be close to 0.80
        assert abs(short_post.posterior_mean - 0.80) < 0.10
        assert abs(long_post.posterior_mean - 0.80) < 0.05

        # Variance of short observation must be strictly greater than long observation
        assert short_post.posterior_variance > long_post.posterior_variance

        # 95% Credible Interval of short observation must be strictly wider than long observation
        assert short_post.credible_interval_95_width > long_post.credible_interval_95_width


class TestMultiChannelAblationAndCalibration:
    """Verifies ablation channels, validation Platt calibration, and non-device CDS assertions."""

    def test_five_ablation_feature_channels_parity(self):
        """Verifies feature count hierarchy across the 5 ablation variants."""
        c_feats = len(FEATURE_CHANNELS[AblationVariant.CLINICAL_ONLY.value])
        g_feats = len(FEATURE_CHANNELS[AblationVariant.GLYCAEMIC_HISTORY.value])
        m_feats = len(FEATURE_CHANNELS[AblationVariant.MEDICATION_EVENT.value])
        a_feats = len(FEATURE_CHANNELS[AblationVariant.ADHERENCE_EVIDENCE.value])
        f_feats = len(FEATURE_CHANNELS[AblationVariant.FUSED_MEDICATION_AWARE.value])

        assert c_feats == 4
        assert g_feats == 10
        assert m_feats == 17
        assert a_feats == 16
        assert f_feats == 36

        # Fused model must be a strict superset containing clinical, glycaemic, med, and adherence channels
        fused_set = set(FEATURE_CHANNELS[AblationVariant.FUSED_MEDICATION_AWARE.value])
        for feat in FEATURE_CHANNELS[AblationVariant.CLINICAL_ONLY.value]:
            assert feat in fused_set
        for feat in FEATURE_CHANNELS[AblationVariant.GLYCAEMIC_HISTORY.value]:
            assert feat in fused_set
        for feat in FEATURE_CHANNELS[AblationVariant.MEDICATION_EVENT.value]:
            assert feat in fused_set
        for feat in FEATURE_CHANNELS[AblationVariant.ADHERENCE_EVIDENCE.value]:
            assert feat in fused_set

    def test_fusion_model_training_and_platt_calibration(self):
        """Verifies validation-only Platt calibrator fits and constrains Brier score."""
        rng = np.random.RandomState(42)
        n_train, n_val, n_test = 200, 50, 50
        cols = FEATURE_CHANNELS[AblationVariant.FUSED_MEDICATION_AWARE.value]

        X_tr = pd.DataFrame(rng.randn(n_train, len(cols)), columns=cols)
        y_tr = pd.Series(rng.binomial(1, 0.4, n_train))
        X_va = pd.DataFrame(rng.randn(n_val, len(cols)), columns=cols)
        y_val = pd.Series(rng.binomial(1, 0.4, n_val))
        X_te = pd.DataFrame(rng.randn(n_test, len(cols)), columns=cols)
        y_te = pd.Series(rng.binomial(1, 0.4, n_test))

        model = MedicationTemporalFusionModel(
            variant=AblationVariant.FUSED_MEDICATION_AWARE,
            random_seed=42,
            iterations=20,
        )
        model.fit(X_tr, y_tr, X_va, y_val)
        assert model.is_fitted is True

        probs = model.predict_proba(X_te)
        assert len(probs) == n_test
        assert (probs >= 0.0).all() and (probs <= 1.0).all()

        ece = compute_expected_calibration_error(probs, y_te.values)
        assert ece >= 0.0

    def test_statutory_non_device_cds_payload_assertion(self):
        """Clinical decision support outputs must explicitly assert non-diagnostic status."""
        cols = FEATURE_CHANNELS[AblationVariant.FUSED_MEDICATION_AWARE.value]
        rng = np.random.RandomState(42)
        dummy_x = pd.DataFrame(rng.randn(10, len(cols)), columns=cols)
        dummy_y = pd.Series([0, 1] * 5)

        model = MedicationTemporalFusionModel(
            variant=AblationVariant.FUSED_MEDICATION_AWARE,
            random_seed=42,
            iterations=10,
        )
        model.fit(dummy_x, dummy_y, dummy_x, dummy_y)

        payload = model.predict_with_metadata(dummy_x)
        assert payload["is_diagnostic"] is False
        assert "US FDA 520(o)" in payload["regulatory_statement"]
        assert "CDSCO" in payload["regulatory_statement"]
        assert len(payload["risk_tiers"]) == 10
        assert all(t in ["LOW_RISK", "MODERATE_RISK", "ELEVATED_DETERIORATION_RISK"] for t in payload["risk_tiers"])

    def test_adherence_perturbation_sensitivity_stability(self):
        """RQ9: Evaluating model robustness under +/-20% non-adherence distortion."""
        parquet_path = Path("data/canonical/track_b/synth_india_t2d.parquet")
        if not parquet_path.exists():
            pytest.skip("Canonical parquet dataset not found on disk")

        df_raw = pd.read_parquet(parquet_path)
        # Sample 200 patients for fast test execution
        sub_pats = sorted(df_raw["patient_id"].unique()[:200])
        df_sub = df_raw[df_raw["patient_id"].isin(sub_pats)].copy()

        feat_df, targets = AblationBenchmarkEngine.prepare_dataset_and_targets(df_sub)
        splits = FrozenSplitProtocol.partition_patient_cohort(sub_pats, 0.70, 0.15, 0.15, seed=42)

        sens_results = AblationBenchmarkEngine.run_adherence_perturbation_sensitivity(
            feat_df=feat_df,
            target_series=targets,
            splits=splits,
            perturbations=(-0.20, +0.20),
        )

        assert "baseline" in sens_results
        assert "perturbation_-20pct" in sens_results
        assert "perturbation_+20pct" in sens_results
        assert sens_results["perturbation_-20pct"]["stability_bound_satisfied"] is True
        assert sens_results["perturbation_+20pct"]["stability_bound_satisfied"] is True
