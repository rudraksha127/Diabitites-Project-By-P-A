"""Unit and Integration Tests for MIND-DM Profiling Suite (Prompt 07).

Validates statistical calculation correctness, missingness categorization,
measurement quality auditing, and artifact generation integrity.
"""

import datetime
import json
from pathlib import Path
import numpy as np
import pytest

from scripts.profiling.analyze_measurement_quality import (
    evaluate_cgm_noise_and_extremes,
    evaluate_multidimensional_data_quality,
)
from scripts.profiling.analyze_missingness import run_missingness_analysis
from scripts.profiling.profile_cgm import compute_patient_cgm_profile, read_cgm_file


class TestCGMStatisticalComputation:
    """Test suite for CGM summary statistics and clinical target calculations."""

    def test_synthetic_cgm_metrics(self) -> None:
        """Verify exact mathematical computations for TIR, TBR, TAR, and GMI."""
        # 6 values:
        # 50: TBR L2 (<54)
        # 60: TBR L1 (>=54 and <70)
        # 100: TIR (>=70 and <=180)
        # 150: TIR (>=70 and <=180)
        # 200: TAR L1 (>180 and <=250)
        # 300: TAR L2 (>250)
        base_time = datetime.datetime(2026, 1, 1, 8, 0, 0)
        timestamps = [base_time + datetime.timedelta(minutes=15 * i) for i in range(6)]
        glucose = [50.0, 60.0, 100.0, 150.0, 200.0, 300.0]
        events = {"cbg": 0, "ketone": 0, "meal": 0, "insulin_sc": 0, "csii_bolus": 0}

        profile = compute_patient_cgm_profile("TEST_P01", timestamps, glucose, events)

        assert profile["total_records"] == 6
        assert profile["valid_records"] == 6
        assert profile["missing_pct"] == 0.0

        g_stats = profile["glucose_stats"]
        assert np.isclose(g_stats["mean"], np.mean(glucose), atol=1e-2)
        assert np.isclose(g_stats["median"], np.median(glucose), atol=1e-2)
        assert g_stats["min"] == 50.0
        assert g_stats["max"] == 300.0

        # Clinical targets:
        # TBR L2: 1/6 (16.67%)
        # TBR L1: 1/6 (16.67%)
        # TIR: 2/6 (33.33%)
        # TAR L1: 1/6 (16.67%)
        # TAR L2: 1/6 (16.67%)
        targets = profile["glycemic_targets"]
        assert np.isclose(targets["tbr_level2_under_54"], 100.0 / 6.0, atol=1e-2)
        assert np.isclose(targets["tbr_level1_54_69"], 100.0 / 6.0, atol=1e-2)
        assert np.isclose(targets["time_in_range_70_180"], 200.0 / 6.0, atol=1e-2)
        assert np.isclose(targets["tar_level1_181_250"], 100.0 / 6.0, atol=1e-2)
        assert np.isclose(targets["tar_level2_over_250"], 100.0 / 6.0, atol=1e-2)

        # GMI formula: 3.31 + 0.02392 * mean_glucose
        expected_gmi = 3.31 + 0.02392 * np.mean(glucose)
        assert np.isclose(targets["gmi_percent"], expected_gmi, atol=1e-2)

        # Sampling gaps: exactly 15.0 minutes
        intervals = profile["sampling_stats"]
        assert intervals["mean_gap_min"] == 15.0
        assert intervals["nominal_15m_pct"] == 100.0

    def test_missing_values_handling(self) -> None:
        """Verify behavior with missing values and empty records."""
        base_time = datetime.datetime(2026, 1, 1, 8, 0, 0)
        timestamps = [base_time + datetime.timedelta(minutes=15 * i) for i in range(4)]
        glucose = [120.0, None, 140.0, np.nan]
        events = {"cbg": 0, "ketone": 0, "meal": 0, "insulin_sc": 0, "csii_bolus": 0}

        profile = compute_patient_cgm_profile("TEST_P02", timestamps, glucose, events)
        assert profile["total_records"] == 4
        assert profile["valid_records"] == 2
        assert profile["missing_pct"] == 50.0
        assert np.isclose(profile["glucose_stats"]["mean"], 130.0)

    def test_empty_profile(self) -> None:
        """Verify behavior when no valid records exist."""
        profile = compute_patient_cgm_profile("TEST_EMPTY", [], [], {})
        assert profile["valid_records"] == 0
        assert profile["glucose_stats"] is None


class TestCGMFileReading:
    """Test reading real raw data files without mutating raw directory."""

    def test_read_real_shanghai_t1d_file(self) -> None:
        base_dir = Path("data/raw/track_a/shanghai/extracted")
        sub_folders = [d for d in base_dir.iterdir() if d.is_dir()]
        assert len(sub_folders) > 0, "Shanghai extracted root missing"
        t1d_dir = sub_folders[0] / "Shanghai_T1DM"
        files = list(t1d_dir.glob("*.xlsx")) + list(t1d_dir.glob("*.xls"))
        assert len(files) > 0, "Shanghai T1DM files not found"
        ts, g, events = read_cgm_file(files[0])
        assert len(ts) > 0
        assert len(ts) == len(g)
        assert isinstance(ts[0], datetime.datetime)
        assert any(val is not None for val in g)


class TestClinicalProfile:
    """Test clinical profile metrics and structure."""

    def test_clinical_profile_json_integrity(self) -> None:
        p_path = Path("artifacts/profiling/track_b/clinical_statistical_profile.json")
        assert p_path.exists(), "Clinical profile json missing"
        with open(p_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert "uci_diabetes_130" in data
        uci = data["uci_diabetes_130"]
        assert uci["total_encounters"] == 101766
        assert uci["unique_patients"] == 71518
        assert "outcomes" in uci
        readm = uci["outcomes"]["readmitted_30d_breakdown"]
        assert "<30" in readm and ">30" in readm and "NO" in readm


class TestMissingnessAndQualityAssessment:
    """Test missingness analysis and 8-dimensional quality framework."""

    def test_multidimensional_quality_dimensions(self) -> None:
        quality_res = evaluate_multidimensional_data_quality()
        dims = quality_res["quality_dimensions"]
        expected_dims = [
            "completeness",
            "validity",
            "consistency",
            "temporal_integrity",
            "uniqueness",
            "provenance",
            "representativeness",
            "outcome_availability",
        ]
        for dim in expected_dims:
            assert dim in dims
            assert "dimension_score_pct" in dims[dim]
            assert "status" in dims[dim]
            assert "evaluation" in dims[dim]

    def test_missingness_summary_json(self) -> None:
        m_path = Path("artifacts/profiling/missingness_summary.json")
        assert m_path.exists(), "Missingness summary json missing"
        with open(m_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert "track_a_cgm_missingness" in data
        assert "track_b_clinical_missingness" in data
        assert "mechanism_assessment" in data["track_b_clinical_missingness"]


class TestMasterProfileReportAndVisualArtifacts:
    """Test that all required JSONs and figures exist and are non-empty."""

    def test_profile_summary_json(self) -> None:
        report_path = Path("artifacts/profiling/profile_summary.json")
        assert report_path.exists(), "profile_summary.json missing"
        with open(report_path, "r", encoding="utf-8") as f:
            summary = json.load(f)

        assert summary["project"] == "MIND-DM"
        assert len(summary["profiled_datasets"]) == 3
        assert len(summary["not_profiled_datasets"]) == 6
        assert "track_a_cgm_summary" in summary
        assert "track_b_clinical_summary" in summary

    def test_all_visual_artifacts_exist(self) -> None:
        required_plots = [
            Path("artifacts/profiling/distributions/glucose_distribution_histogram.png"),
            Path("artifacts/profiling/track_a/patient_glucose_boxplots.png"),
            Path("artifacts/profiling/comparisons/time_in_range_comparison.png"),
            Path("artifacts/profiling/temporal/sampling_interval_distribution.png"),
            Path("artifacts/profiling/temporal/diurnal_glucose_profile.png"),
            Path("artifacts/profiling/temporal/day_night_coverage.png"),
            Path("artifacts/profiling/track_b/readmission_outcome_distribution.png"),
            Path("artifacts/profiling/track_b/medication_change_dynamics.png"),
            Path("artifacts/profiling/track_b/length_of_stay_summary.png"),
            Path("artifacts/profiling/missingness/clinical_missingness_rates.png"),
        ]
        for plot_path in required_plots:
            assert plot_path.exists(), f"Missing plot: {plot_path}"
            assert plot_path.stat().st_size > 1000, f"Plot file unexpectedly small/corrupt: {plot_path}"
