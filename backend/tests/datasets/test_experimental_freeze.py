"""Unit and Contract Tests for Prompt 08 Experimental Dataset Freeze Specifications."""

from pathlib import Path
import yaml
import pytest


class TestExperimentalDatasetFreeze:
    """Test suite validating YAML configuration integrity and selection decisions."""

    def test_experimental_dataset_selection_yaml_integrity(self) -> None:
        path = Path("configs/datasets/experimental_dataset_selection.yaml")
        assert path.exists(), f"Missing config: {path}"
        with open(path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)

        assert cfg["selection_version"] == "1.0.0"
        assert cfg["project"] == "MIND-DM"

        summary = cfg["experimental_freeze_summary"]
        assert summary["total_candidate_datasets_evaluated"] == 9
        assert summary["datasets_frozen"] == 3
        assert summary["datasets_approved_for_selective_pull"] == 1
        assert summary["datasets_proposed_meta_benchmark"] == 1
        assert summary["datasets_blocked"] == 4

        matrix = cfg["candidate_status_matrix"]
        assert len(matrix) == 9

        # Verify frozen datasets
        assert matrix["shanghai_t1dm"]["status"] == "FROZEN"
        assert matrix["shanghai_t2dm"]["status"] == "FROZEN"
        assert matrix["uci_130_us_hospitals"]["status"] == "FROZEN"

        # Verify approved selective pull and blocked
        assert matrix["hupa_ucm"]["status"] == "APPROVED_SELECTIVE_PULL"
        assert matrix["diatrend"]["status"] == "BLOCKED"
        assert matrix["mimic_iv"]["status"] == "BLOCKED"
        assert matrix["sidiap"]["status"] == "BLOCKED"
        assert matrix["diamond_trial"]["status"] == "BLOCKED"

    def test_track_a_freeze_yaml_integrity(self) -> None:
        path = Path("configs/datasets/track_a_experimental_freeze.yaml")
        assert path.exists(), f"Missing config: {path}"
        with open(path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)

        assert cfg["track"] == "TRACK_A_CGM"
        assert cfg["freeze_status"] == "FROZEN"
        assert "cohorts" in cfg
        cohorts = cfg["cohorts"]

        # Shanghai T1D
        assert "shanghai_t1dm" in cohorts
        t1d = cohorts["shanghai_t1dm"]
        assert t1d["population"]["total_participants"] == 12
        assert t1d["observation_structure"]["total_recorded_points"] == 15695
        assert t1d["observation_structure"]["nominal_regularity_pct"] == 99.99
        assert t1d["split_strategy"]["primary"] == "DISJOINT_PATIENT"
        assert len(t1d["split_strategy"]["patient_id_partitions"]["train"]) == 8

        # Shanghai T2D
        assert "shanghai_t2dm" in cohorts
        t2d = cohorts["shanghai_t2dm"]
        assert t2d["population"]["total_participants"] == 105
        assert t2d["observation_structure"]["total_recorded_points"] == 112287
        assert t2d["split_strategy"]["primary"] == "DISJOINT_PATIENT"
        assert t2d["split_strategy"]["train_participants_count"] == 73

        # External validation
        assert "hupa_ucm" in cfg["external_validation"]
        assert cfg["external_validation"]["hupa_ucm"]["status"] == "APPROVED_SELECTIVE_PULL"

    def test_track_b_freeze_yaml_integrity(self) -> None:
        path = Path("configs/datasets/track_b_experimental_freeze.yaml")
        assert path.exists(), f"Missing config: {path}"
        with open(path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)

        assert cfg["track"] == "TRACK_B_T2D"
        assert cfg["freeze_status"] == "FROZEN"
        primary = cfg["primary_cohort"]
        assert primary["dataset_id"] == "UCI_130_US_HOSPITALS"
        assert primary["population"]["total_encounters"] == 101766
        assert primary["population"]["unique_patients"] == 71518

        # Verify time windows
        windows = primary["time_windows"]
        assert windows["prediction_horizon_days"] == 30

        # Verify target outcomes
        targets = primary["target_outcomes"]
        assert targets["primary_task"]["name"] == "acute_30d_readmission_binary"
        assert targets["primary_task"]["prevalence_pct"] == 11.16

        # Verify blocked outpatient objectives
        assert "blocked_outpatient_objectives" in cfg
        blocked = cfg["blocked_outpatient_objectives"]
        assert "chronic_hba1c_deterioration" in blocked
        assert "longitudinal_microvascular_complications" in blocked
