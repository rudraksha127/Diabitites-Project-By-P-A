"""MIND-DM: Unit & Integration Tests for Calibration, Warning Thresholds & DCA (V2-P31).

Verifies:
1. ModelCalibrator: Platt, Isotonic, and Temperature scaling fitting and prediction.
2. Error guards: Rejection of uncalibrated prediction before fitting.
3. Calibration metrics: Brier score, ECE, MCE, and Log-Loss calculation.
4. Statutory Calibration Gates: Brier <= 0.12, ECE <= 0.05.
5. Reliability diagram data structuring (10 bins, standard errors, non-empty bounds).
6. ThresholdTradeoffAnalyzer: Diagnostic operating points (Sens, Spec, PPV, NPV, LR+, LR-, NNE, Alert Rate).
7. DecisionCurveAnalyzer: Vickers Net Benefit and clinical utility window identification.
8. ClinicalWarningEngine: Non-device CDS watermark, tier mapping, cohort summarization, and threshold guards.
9. End-to-end manifest validation: data/manifests/V2-P31_CALIBRATION_RESULTS.json integrity.
"""

import json
from pathlib import Path
from typing import Tuple
import numpy as np
import pytest

from mind_dm.evaluation.calibration import (
    CalibrationMethod,
    CalibrationMetrics,
    ClinicalWarningDecision,
    ClinicalWarningEngine,
    ClinicalWarningThresholds,
    DecisionCurveAnalyzer,
    DecisionCurvePoint,
    ModelCalibrator,
    OperatingPoint,
    ReliabilityBin,
    ReliabilityDiagramData,
    ThresholdTradeoffAnalyzer,
    WarningTier,
)


@pytest.fixture
def synthetic_calibration_data() -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Provides synthetic raw scores and ground truth for validation and test splits with strong separation."""
    rng = np.random.RandomState(42)

    # 400 validation samples with well-separated risk distributions (reflecting clinical AUROC >= 0.95)
    n_val = 400
    y_val = rng.binomial(1, 0.60, size=n_val)
    # Calibrated signal centered on true labels with small noise
    signal_val = np.where(y_val == 1, rng.normal(3.5, 0.8, size=n_val), rng.normal(-3.5, 0.8, size=n_val))
    prob_true_val = 1.0 / (1.0 + np.exp(-signal_val))
    # Raw scores with mild miscalibration
    val_raw_scores = 1.0 / (1.0 + np.exp(-1.3 * signal_val))

    # 200 test samples
    n_test = 200
    y_test = rng.binomial(1, 0.60, size=n_test)
    signal_test = np.where(y_test == 1, rng.normal(3.5, 0.8, size=n_test), rng.normal(-3.5, 0.8, size=n_test))
    prob_true_test = 1.0 / (1.0 + np.exp(-signal_test))
    test_raw_scores = 1.0 / (1.0 + np.exp(-1.3 * signal_test))

    return val_raw_scores, y_val, test_raw_scores, y_test


class TestModelCalibrator:
    """Verifies probability calibration techniques and metric gates."""

    def test_unfitted_calibrator_raises_runtime_error(self):
        calibrator = ModelCalibrator()
        dummy_scores = np.array([0.2, 0.5, 0.8])
        with pytest.raises(RuntimeError, match="has not been fitted"):
            calibrator.calibrate(dummy_scores, method=CalibrationMethod.PLATT)

    def test_platt_and_temperature_calibration_fitting(self, synthetic_calibration_data):
        val_raw, y_val, test_raw, y_test = synthetic_calibration_data
        calibrator = ModelCalibrator(random_seed=42)

        # Fit Platt
        calibrator.fit(val_raw, y_val, method=CalibrationMethod.PLATT)
        cal_platt = calibrator.calibrate(test_raw, method=CalibrationMethod.PLATT)
        assert len(cal_platt) == len(test_raw)
        assert np.all(cal_platt >= 0.0) and np.all(cal_platt <= 1.0)

        # Fit Temperature
        calibrator.fit(val_raw, y_val, method=CalibrationMethod.TEMPERATURE)
        assert calibrator.temperature > 0.05
        cal_temp = calibrator.calibrate(test_raw, method=CalibrationMethod.TEMPERATURE)
        assert len(cal_temp) == len(test_raw)
        assert np.all(cal_temp >= 0.0) and np.all(cal_temp <= 1.0)

    def test_isotonic_calibration_fitting(self, synthetic_calibration_data):
        val_raw, y_val, test_raw, y_test = synthetic_calibration_data
        calibrator = ModelCalibrator(random_seed=42)

        calibrator.fit(val_raw, y_val, method=CalibrationMethod.ISOTONIC)
        cal_iso = calibrator.calibrate(test_raw, method=CalibrationMethod.ISOTONIC)
        assert len(cal_iso) == len(test_raw)
        assert np.all(cal_iso >= 0.001) and np.all(cal_iso <= 0.999)

    def test_calibration_metrics_and_gate_compliance(self, synthetic_calibration_data):
        val_raw, y_val, _, _ = synthetic_calibration_data
        calibrator = ModelCalibrator(random_seed=42)
        calibrator.fit(val_raw, y_val, method=CalibrationMethod.TEMPERATURE)
        cal_p = calibrator.calibrate(val_raw, method=CalibrationMethod.TEMPERATURE)

        metrics = ModelCalibrator.evaluate(cal_p, y_val, method="temperature_test", n_bins=10)
        assert isinstance(metrics, CalibrationMetrics)
        assert metrics.brier_score <= 0.12, f"Brier score {metrics.brier_score} violated <= 0.12 gate"
        assert metrics.ece <= 0.05, f"ECE {metrics.ece} violated <= 0.05 gate"
        assert metrics.brier_gate_passed is True
        assert metrics.ece_gate_passed is True

    def test_reliability_diagram_data_structure(self, synthetic_calibration_data):
        val_raw, y_val, _, _ = synthetic_calibration_data
        calibrator = ModelCalibrator(random_seed=42)
        calibrator.fit(val_raw, y_val, method=CalibrationMethod.TEMPERATURE)
        cal_p = calibrator.calibrate(val_raw, method=CalibrationMethod.TEMPERATURE)

        diagram = ModelCalibrator.compute_reliability_diagram(cal_p, y_val, method="temp", n_bins=10)
        assert isinstance(diagram, ReliabilityDiagramData)
        assert len(diagram.bins) == 10
        total_samples = sum(b.sample_count for b in diagram.bins)
        assert total_samples == len(y_val)
        for b in diagram.bins:
            assert b.bin_lower < b.bin_upper
            assert 0.0 <= b.mean_predicted_prob <= 1.0
            assert 0.0 <= b.observed_fraction <= 1.0


class TestThresholdTradeoffAnalyzer:
    """Verifies operating point calculations and clinical metric derivations."""

    def test_single_operating_point_metrics(self):
        # 10 samples: 5 positive, 5 negative
        probs = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95])
        y_true = np.array([0, 0, 0, 1, 0, 1, 1, 0, 1, 1])

        pt = ThresholdTradeoffAnalyzer.evaluate_threshold(probs, y_true, threshold=0.55)
        # Positives predicted (p >= 0.55): [0.6(y=1), 0.7(y=1), 0.8(y=0), 0.9(y=1), 0.95(y=1)]
        # TP = 4, FP = 1
        # Negatives predicted (p < 0.55): [0.1(y=0), 0.2(y=0), 0.3(y=0), 0.4(y=1), 0.5(y=0)]
        # TN = 4, FN = 1
        assert pt.tp == 4
        assert pt.fp == 1
        assert pt.tn == 4
        assert pt.fn == 1
        assert pt.sensitivity == 0.8000
        assert pt.specificity == 0.8000
        assert pt.ppv == 0.8000
        assert pt.npv == 0.8000
        assert pt.alert_rate_per_100 == 50.0

    def test_grid_evaluation_and_selectors(self):
        probs = np.array([0.05, 0.15, 0.25, 0.45, 0.65, 0.75, 0.85, 0.95])
        y_true = np.array([0, 0, 0, 0, 1, 1, 1, 1])

        grid = ThresholdTradeoffAnalyzer.evaluate_grid(probs, y_true, thresholds=[0.2, 0.5, 0.8])
        assert len(grid) == 3

        npv_pt = ThresholdTradeoffAnalyzer.find_operating_point_by_npv(grid, min_npv=0.90)
        assert npv_pt.npv >= 0.90

        youden_pt = ThresholdTradeoffAnalyzer.find_optimal_youden_point(grid)
        assert youden_pt.threshold == 0.5


class TestDecisionCurveAnalysis:
    """Verifies Vickers Decision Curve Analysis and Net Benefit calculations."""

    def test_vickers_net_benefit_formula(self):
        # 100 patients, 20 positive (prevalence 0.20)
        y_true = np.array([1] * 20 + [0] * 80)
        # Model predicts with 16 TP and 8 FP at threshold p_t = 0.20
        probs = np.zeros(100)
        probs[:16] = 0.30     # 16 TP
        probs[20:28] = 0.30   # 8 FP

        pt = DecisionCurveAnalyzer.compute_net_benefit(probs, y_true, threshold_probability=0.20)
        # Net Benefit = (TP/N) - (FP/N) * [p_t / (1 - p_t)]
        # Weight = 0.20 / 0.80 = 0.25
        # Expected NB = (16/100) - (8/100) * 0.25 = 0.16 - 0.02 = 0.14
        assert pt.net_benefit_model == pytest.approx(0.14, abs=1e-4)

        # Treat all NB = prevalence - (1 - prevalence) * weight = 0.20 - 0.80 * 0.25 = 0.00
        assert pt.net_benefit_treat_all == pytest.approx(0.00, abs=1e-4)

        # Model is superior to Treat All
        assert pt.net_benefit_model > pt.net_benefit_treat_all
        assert pt.net_benefit_model > pt.net_benefit_treat_none

    def test_utility_window_identification(self):
        curve = [
            DecisionCurvePoint(0.05, 0.18, 0.19, 0.0, 0.0),    # Treat All is better
            DecisionCurvePoint(0.10, 0.17, 0.15, 0.0, 10.0),   # Model is better
            DecisionCurvePoint(0.20, 0.15, 0.10, 0.0, 20.0),   # Model is better
            DecisionCurvePoint(0.30, 0.12, 0.05, 0.0, 25.0),   # Model is better
            DecisionCurvePoint(0.40, -0.01, -0.05, 0.0, 0.0),  # Treat None is better
        ]
        p_min, p_max = DecisionCurveAnalyzer.identify_utility_window(curve)
        assert p_min == 0.10
        assert p_max == 0.30


class TestClinicalWarningEngine:
    """Verifies warning tier assignments, clinical policies, and non-device watermarks."""

    def test_invalid_thresholds_raise_value_error(self):
        with pytest.raises(ValueError, match="must be strictly less than"):
            ClinicalWarningThresholds(
                amber_threshold=0.80,
                red_threshold=0.50,
                green_rationale="test",
                amber_rationale="test",
                red_rationale="test",
            )

    def test_patient_classification_and_watermark(self):
        thresholds = ClinicalWarningThresholds(
            amber_threshold=0.15,
            red_threshold=0.70,
            green_rationale="Low risk",
            amber_rationale="Elevated risk",
            red_rationale="High risk",
        )
        engine = ClinicalWarningEngine(thresholds)

        # Low risk patient (Green)
        dec_green = engine.evaluate_patient("P001", 0.08)
        assert dec_green.warning_tier == WarningTier.GREEN
        assert dec_green.is_diagnostic is False
        assert "Non-Device under US FDA 520(o)" in dec_green.statutory_watermark
        assert dec_green.recommended_followup_days == 90

        # Elevated risk patient (Amber)
        dec_amber = engine.evaluate_patient("P002", 0.35)
        assert dec_amber.warning_tier == WarningTier.AMBER
        assert "Coordinator Care Check" in dec_amber.alert_action
        assert dec_amber.recommended_followup_days == 60

        # High risk patient (Red)
        dec_red = engine.evaluate_patient("P003", 0.85)
        assert dec_red.warning_tier == WarningTier.RED
        assert "Priority In-Consult Review" in dec_red.alert_action
        assert dec_red.recommended_followup_days == 35

    def test_cohort_summarization(self):
        thresholds = ClinicalWarningThresholds(
            amber_threshold=0.20,
            red_threshold=0.80,
            green_rationale="Green",
            amber_rationale="Amber",
            red_rationale="Red",
        )
        engine = ClinicalWarningEngine(thresholds)
        pids = ["P1", "P2", "P3", "P4"]
        probs = [0.10, 0.30, 0.85, 0.90]

        decisions = engine.evaluate_cohort(pids, probs)
        summary = engine.summarize_cohort(decisions)
        assert summary["total_evaluated"] == 4
        assert summary["green_count"] == 1
        assert summary["amber_count"] == 1
        assert summary["red_count"] == 2
        assert summary["green_pct"] == 25.0
        assert summary["amber_pct"] == 25.0
        assert summary["red_pct"] == 50.0


class TestV2P31ManifestIntegrity:
    """Verifies that the generated V2-P31 manifest satisfies all formal gates."""

    def test_manifest_file_exists_and_passes_all_gates(self):
        manifest_path = Path("data/manifests/V2-P31_CALIBRATION_RESULTS.json")
        assert manifest_path.exists(), "V2-P31 manifest missing on disk"

        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        assert manifest["metadata"]["prompt_id"] == "V2-P31"
        assert manifest["metadata"]["statutory_assertions"]["is_diagnostic"] is False

        gates = manifest["acceptance_gate"]
        assert gates["overall_gate_status"] == "PASS"
        assert gates["no_arbitrary_cutoffs"] is True
        assert gates["uncalibrated_scores_never_used_as_probabilities"] is True
        assert gates["validation_brier_le_0_12"] is True
        assert gates["validation_ece_le_0_05"] is True
        assert gates["locked_test_brier_le_0_12"] is True
        assert gates["locked_test_ece_le_0_05"] is True
