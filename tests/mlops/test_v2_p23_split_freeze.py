"""MIND-DM: Unit & Integration Tests for Split and Experiment Protocol Freeze (V2-P23).

Verifies:
1. Patient-level partition disjointness (zero patient leakage).
2. Seed invariance and reproducible partitioning (Master Seed = 42).
3. Preprocessing fit isolation on training data.
4. Validation of locked split manifest artifact (V2-P23_SPLIT_MANIFEST.json).
5. Experiment protocol YAML configuration validation.
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
import yaml

from mind_dm.mlops.split_protocol import (
    FrozenSplitProtocol,
    FrozenTrackSplitArtifact,
    PartitionMetadata,
    SplitName,
)


@pytest.fixture
def mock_patient_dataset() -> pd.DataFrame:
    """Creates synthetic patient DataFrame with multiple encounters per patient."""
    records = []
    # 50 patients, each with 2 to 5 encounters
    for p_idx in range(50):
        p_id = f"PAT_{p_idx:03d}"
        n_encs = (p_idx % 4) + 2
        for e in range(n_encs):
            records.append({
                "patient_id": p_id,
                "encounter_id": f"{p_id}_E{e}",
                "feature_x": np.random.normal(100.0, 15.0),
                "target": 1 if (p_idx % 3 == 0) else 0,
            })
    return pd.DataFrame(records)


class TestSplitProtocolDisjointnessAndInvariants:
    """Verifies that patient partitions strictly prevent data leakage."""

    def test_patient_partition_is_mutually_disjoint(self, mock_patient_dataset):
        patient_list = mock_patient_dataset["patient_id"].unique().tolist()
        splits = FrozenSplitProtocol.partition_patient_cohort(
            patient_ids=patient_list,
            train_ratio=0.70,
            val_ratio=0.15,
            test_ratio=0.15,
            seed=42,
        )

        train_s = set(splits[SplitName.TRAIN])
        val_s = set(splits[SplitName.VALIDATION])
        test_s = set(splits[SplitName.TEST])

        # Assert zero overlap between any pair
        assert len(train_s.intersection(val_s)) == 0
        assert len(train_s.intersection(test_s)) == 0
        assert len(val_s.intersection(test_s)) == 0

        # Assert full coverage of unique patients
        all_split_pats = train_s.union(val_s).union(test_s)
        assert all_split_pats == set(patient_list)
        assert len(all_split_pats) == 50

    def test_seed_invariance_produces_identical_partitions(self, mock_patient_dataset):
        pats = mock_patient_dataset["patient_id"].unique().tolist()

        run1 = FrozenSplitProtocol.partition_patient_cohort(pats, seed=42)
        run2 = FrozenSplitProtocol.partition_patient_cohort(pats, seed=42)

        assert run1[SplitName.TRAIN] == run2[SplitName.TRAIN]
        assert run1[SplitName.VALIDATION] == run2[SplitName.VALIDATION]
        assert run1[SplitName.TEST] == run2[SplitName.TEST]

    def test_invalid_split_ratios_raise_value_error(self):
        with pytest.raises(ValueError, match="Split ratios must sum to 1.0"):
            FrozenSplitProtocol.partition_patient_cohort(
                patient_ids=["P1", "P2"],
                train_ratio=0.80,
                val_ratio=0.20,
                test_ratio=0.20,  # Sum = 1.20
            )

    def test_preprocessing_isolation_audit(self):
        # Case A: Correct isolation - train scaler applied to test yields non-zero mean
        is_isolated, err = FrozenSplitProtocol.audit_preprocessing_isolation(
            train_scaler_mean=100.0,
            train_scaler_scale=15.0,
            transformed_val_mean=0.12,
            transformed_test_mean=0.08,
        )
        assert is_isolated is True
        assert err is None

        # Case B: Leakage detected - transformed test partition has mean exactly 0.0 (indicates refit on test)
        is_leaked, err_leaked = FrozenSplitProtocol.audit_preprocessing_isolation(
            train_scaler_mean=100.0,
            train_scaler_scale=15.0,
            transformed_val_mean=0.12,
            transformed_test_mean=0.0,
        )
        assert is_leaked is False
        assert "LEAKAGE DETECTED" in err_leaked


class TestSplitArtifactAndExperimentConfig:
    """Verifies the integrity of frozen manifest and YAML experiment files."""

    def test_frozen_split_manifest_loads_and_verifies(self):
        manifest_path = Path("data/manifests/V2-P23_SPLIT_MANIFEST.json")
        assert manifest_path.exists(), "Manifest V2-P23_SPLIT_MANIFEST.json must exist"

        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        assert manifest["manifest_version"] == "1.0.0"
        assert manifest["master_seed"] == 42
        assert "tracks" in manifest

        # Verify all 4 required tracks are present and marked disjoint
        for track_id in [
            "TRACK_A1_SHANGHAI_T1D",
            "TRACK_A2_SHANGHAI_T2D",
            "TRACK_B1_UCI_INPATIENT",
            "TRACK_B2_INDIA_OUTPATIENT",
        ]:
            assert track_id in manifest["tracks"]
            track_info = manifest["tracks"][track_id]
            assert track_info["is_disjoint"] is True
            assert "train" in track_info["partitions"]
            assert "validation" in track_info["partitions"]
            assert "test" in track_info["partitions"]

            # Ensure SHA-256 hashes are 64 characters long hex strings
            for part in ["train", "validation", "test"]:
                meta = track_info["partitions"][part]
                assert len(meta["patient_ids_sha256"]) == 64
                assert len(meta["target_labels_sha256"]) == 64
                assert meta["patient_count"] > 0
                assert meta["record_count"] > 0

    def test_frozen_experiment_yaml_config_loads_and_verifies(self):
        yaml_path = Path("configs/experiments/V2-P23_FROZEN_EXPERIMENT_PROTOCOL.yaml")
        assert yaml_path.exists(), "YAML experiment protocol must exist"

        with open(yaml_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)

        assert cfg["protocol_metadata"]["protocol_id"] == "EXP-PROTO-V2-P23-FROZEN"
        assert cfg["reproducibility"]["master_random_seed"] == 42
        assert cfg["partitioning_protocol"]["split_strategy"] == "PATIENT_LEVEL_CHRONOLOGICAL"
        assert cfg["partitioning_protocol"]["leakage_invariants"]["disjoint_patients_mandatory"] is True
        assert cfg["partitioning_protocol"]["leakage_invariants"]["preprocessing_fit_on_train_only"] is True
        assert cfg["calibration_gates"]["max_brier_score"] == 0.12
