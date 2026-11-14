"""MIND-DM: Unit & Integration Tests for Uncertainty, Data Sufficiency & Abstention (V2-P32).

Verifies:
1. DataSufficiencyEngine: Evaluation of encounter counts, observation spans, recency/freshness, and missing labs.
2. ConformalPredictionEngine: Split conformal calibration, quantile computation, and guaranteed empirical coverage (>= 90%).
3. OutOfDistributionDetector: Physiological boundary audits for extreme clinical outliers.
4. AbstentionDecisionEngine: Pydantic v2 QualifiedWarningCard generation, statutory non-device assertions,
   and proper routing across evaluated, qualified_uncertain, qualified_ood, and abstained states.
5. Manifest integrity: data/manifests/V2-P32_ABSTENTION_RESULTS.json conformance and gate compliance.
"""

import json
from pathlib import Path
from typing import Tuple
import numpy as np
import pytest

from mind_dm.evaluation.abstention import (
    AbstentionDecisionEngine,
    AbstentionReason,
    ConformalPredictionEngine,
    ConformalPredictionResult,
    DataSufficiencyEngine,
    DataSufficiencyReport,
    OutOfDistributionDetector,
    PredictionDeliveryStatus,
    QualifiedWarningCard,
)


@pytest.fixture
def synthetic_conformal_data() -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Provides synthetic validation calibration and test data for conformal coverage testing."""
    rng = np.random.RandomState(42)

    n_cal = 400
    y_cal = rng.binomial(1, 0.60, size=n_cal)
    signal_cal = np.where(y_cal == 1, rng.normal(3.0, 1.0, size=n_cal), rng.normal(-3.0, 1.0, size=n_cal))
    p_cal = 1.0 / (1.0 + np.exp(-signal_cal))

    n_test = 200
    y_test = rng.binomial(1, 0.60, size=n_test)
    signal_test = np.where(y_test == 1, rng.normal(3.0, 1.0, size=n_test), rng.normal(-3.0, 1.0, size=n_test))
    p_test = 1.0 / (1.0 + np.exp(-signal_test))

    return p_cal, y_cal, p_test, y_test


class TestDataSufficiencyEngine:
    """Verifies minimum longitudinal data sufficiency rules (BR-CDS-003)."""

    def test_sufficient_patient_history(self):
        report = DataSufficiencyEngine.evaluate_patient_history(
            patient_id="P_OK",
            visit_count=3,
            observation_span_days=180.0,
            recency_days=30.0,
            has_baseline_hba1c=True,
            has_glucose=True,
        )
        assert isinstance(report, DataSufficiencyReport)
        assert report.is_sufficient is True
        assert len(report.rejection_reasons) == 0
        assert "Sufficient longitudinal depth" in report.recommended_clinical_action

    def test_insufficient_visits_abstention(self):
        report = DataSufficiencyEngine.evaluate_patient_history(
            patient_id="P_SPARSE",
            visit_count=1,
            observation_span_days=0.0,
            recency_days=15.0,
        )
        assert report.is_sufficient is False
        assert AbstentionReason.INSUFFICIENT_ENCOUNTERS in report.rejection_reasons
        assert "Minimum 2 distinct longitudinal visits" in report.recommended_clinical_action

    def test_stale_data_abstention(self):
        report = DataSufficiencyEngine.evaluate_patient_history(
            patient_id="P_STALE",
            visit_count=4,
            observation_span_days=365.0,
            recency_days=580.0,  # > 540 days (18 months)
        )
        assert report.is_sufficient is False
        assert AbstentionReason.STALE_DATA in report.rejection_reasons
        assert "580 days old (> 18 mo)" in report.recommended_clinical_action

    def test_insufficient_span_abstention(self):
        report = DataSufficiencyEngine.evaluate_patient_history(
            patient_id="P_SHORT_SPAN",
            visit_count=2,
            observation_span_days=25.0,  # < 60 days
            recency_days=10.0,
        )
        assert report.is_sufficient is False
        assert AbstentionReason.INSUFFICIENT_OBSERVATION_SPAN in report.rejection_reasons
        assert "span (25 days) < 60 days" in report.recommended_clinical_action

    def test_missing_baseline_hba1c_abstention(self):
        report = DataSufficiencyEngine.evaluate_patient_history(
            patient_id="P_NO_HBA1C",
            visit_count=3,
            observation_span_days=120.0,
            recency_days=20.0,
            has_baseline_hba1c=False,
        )
        assert report.is_sufficient is False
        assert AbstentionReason.MISSING_CRITICAL_LABS in report.rejection_reasons


class TestConformalPredictionEngine:
    """Verifies conformal prediction calibration and finite-sample coverage guarantees (GATE-STA-03)."""

    def test_uncalibrated_conformal_engine_raises_error(self):
        engine = ConformalPredictionEngine(alpha=0.10)
        with pytest.raises(RuntimeError, match="must be calibrated"):
            engine.predict_conformal_set(0.75)

    def test_conformal_calibration_and_quantile(self, synthetic_conformal_data):
        p_cal, y_cal, _, _ = synthetic_conformal_data
        engine = ConformalPredictionEngine(alpha=0.10)
        engine.fit_calibration_set(p_cal, y_cal)

        assert engine.is_calibrated is True
        assert engine.conformal_quantile is not None
        assert 0.0 < engine.conformal_quantile < 1.0

    def test_conformal_prediction_set_generation(self, synthetic_conformal_data):
        p_cal, y_cal, _, _ = synthetic_conformal_data
        engine = ConformalPredictionEngine(alpha=0.10)
        engine.fit_calibration_set(p_cal, y_cal)

        # High-confidence positive
        res_high = engine.predict_conformal_set(0.98, patient_id="P_HIGH")
        assert res_high.prediction_set == {1}
        assert res_high.is_singleton is True

        # High-confidence negative
        res_low = engine.predict_conformal_set(0.02, patient_id="P_LOW")
        assert res_low.prediction_set == {0}
        assert res_low.is_singleton is True

        # Mid-range ambiguous probability (e.g. 0.50)
        res_mid = engine.predict_conformal_set(0.50, patient_id="P_MID")
        assert res_mid.prediction_set == {0, 1}
        assert res_mid.is_doubleton is True

    def test_cohort_empirical_coverage_gate(self, synthetic_conformal_data):
        p_cal, y_cal, p_test, y_test = synthetic_conformal_data
        engine = ConformalPredictionEngine(alpha=0.10)
        engine.fit_calibration_set(p_cal, y_cal)

        cohort_stats = engine.evaluate_cohort(p_test, y_test)
        assert cohort_stats["coverage_gate_passed"] is True
        assert cohort_stats["empirical_coverage_pct"] >= 90.0
        assert cohort_stats["average_set_size"] >= 1.0


class TestOutOfDistributionDetector:
    """Verifies physiological boundary checking and extreme clinical outlier detection."""

    def test_normal_patient_profile(self):
        feats = {
            "age": 55.0,
            "baseline_hba1c": 7.8,
            "mean_fasting_glucose": 135.0,
            "systolic_bp": 128.0,
            "diastolic_bp": 80.0,
        }
        is_ood, reasons = OutOfDistributionDetector.audit_patient_features(feats)
        assert is_ood is False
        assert len(reasons) == 0

    def test_extreme_boundary_violations(self):
        feats_hba1c = {"baseline_hba1c": 18.2}
        is_ood, reasons = OutOfDistributionDetector.audit_patient_features(feats_hba1c)
        assert is_ood is True
        assert any("baseline_hba1c" in r for r in reasons)

        feats_age = {"age": 108.0}
        is_ood, reasons = OutOfDistributionDetector.audit_patient_features(feats_age)
        assert is_ood is True
        assert any("age" in r for r in reasons)


class TestAbstentionDecisionEngine:
    """Verifies end-to-end clinical CDS card generation and delivery status routing."""

    @pytest.fixture
    def decision_engine(self, synthetic_conformal_data):
        p_cal, y_cal, _, _ = synthetic_conformal_data
        conformal_engine = ConformalPredictionEngine(alpha=0.10)
        conformal_engine.fit_calibration_set(p_cal, y_cal)
        return AbstentionDecisionEngine(
            conformal_engine=conformal_engine,
            amber_threshold=0.10,
            red_threshold=0.75,
        )

    def test_sparse_patient_abstention_delivery(self, decision_engine):
        card = decision_engine.evaluate_clinical_case(
            patient_id="P_SPARSE_01",
            features={"baseline_hba1c": 7.5, "mean_fasting_glucose": 130.0},
            visit_count=1,
            observation_span_days=0.0,
            recency_days=25.0,
            calibrated_probability=0.45,
        )
        assert isinstance(card, QualifiedWarningCard)
        assert card.delivery_status == PredictionDeliveryStatus.ABSTAINED_SPARSE_DATA
        assert card.calibrated_risk_probability is None
        assert card.conformal_prediction_set == []
        assert "Sparse History" in card.alert_badge
        assert card.is_diagnostic is False
        assert "Non-Device under US FDA 520(o)" in card.statutory_watermark

    def test_stale_data_abstention_delivery(self, decision_engine):
        card = decision_engine.evaluate_clinical_case(
            patient_id="P_STALE_01",
            features={"baseline_hba1c": 7.5, "mean_fasting_glucose": 130.0},
            visit_count=3,
            observation_span_days=300.0,
            recency_days=620.0,
            calibrated_probability=0.85,
        )
        assert card.delivery_status == PredictionDeliveryStatus.ABSTAINED_STALE_DATA
        assert card.data_freshness_days == 620.0
        assert "Stale Lab Record" in card.alert_badge

    def test_ood_patient_qualified_delivery(self, decision_engine):
        card = decision_engine.evaluate_clinical_case(
            patient_id="P_OOD_01",
            features={"baseline_hba1c": 19.5, "mean_fasting_glucose": 130.0},
            visit_count=3,
            observation_span_days=180.0,
            recency_days=30.0,
            calibrated_probability=0.92,
        )
        assert card.delivery_status == PredictionDeliveryStatus.QUALIFIED_OOD
        assert "Extreme Feature Boundary" in card.alert_badge

    def test_epistemically_uncertain_doubleton_delivery(self, decision_engine):
        card = decision_engine.evaluate_clinical_case(
            patient_id="P_UNCERTAIN_01",
            features={"baseline_hba1c": 7.5, "mean_fasting_glucose": 130.0},
            visit_count=3,
            observation_span_days=180.0,
            recency_days=30.0,
            calibrated_probability=0.50,
        )
        assert card.delivery_status == PredictionDeliveryStatus.QUALIFIED_UNCERTAIN
        assert card.conformal_prediction_set == [0, 1]
        assert "Epistemic Uncertainty" in card.alert_badge

    def test_evaluated_high_risk_delivery(self, decision_engine):
        card = decision_engine.evaluate_clinical_case(
            patient_id="P_HIGH_01",
            features={"baseline_hba1c": 9.2, "mean_fasting_glucose": 180.0},
            visit_count=4,
            observation_span_days=240.0,
            recency_days=20.0,
            calibrated_probability=0.95,
        )
        assert card.delivery_status == PredictionDeliveryStatus.EVALUATED
        assert card.conformal_prediction_set == [1]
        assert card.warning_tier == "red"
        assert "Imminent Glycemic Deterioration" in card.alert_badge


class TestV2P32ManifestIntegrity:
    """Verifies that the generated V2-P32 manifest satisfies all formal gates."""

    def test_manifest_file_exists_and_passes_all_gates(self):
        manifest_path = Path("data/manifests/V2-P32_ABSTENTION_RESULTS.json")
        assert manifest_path.exists(), "V2-P32 manifest missing on disk"

        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        assert manifest["metadata"]["prompt_id"] == "V2-P32"
        assert manifest["metadata"]["statutory_assertions"]["is_diagnostic"] is False

        gates = manifest["acceptance_gate"]
        assert gates["overall_gate_status"] == "PASS"
        assert gates["no_false_precision"] is True
        assert gates["system_suppresses_when_insufficient"] is True
        assert gates["system_qualifies_when_stale"] is True
        assert gates["conformal_empirical_coverage_ge_90"] is True
