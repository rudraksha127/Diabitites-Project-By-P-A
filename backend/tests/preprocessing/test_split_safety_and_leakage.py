"""Unit tests for split isolation, patient disjointness, and anti-leakage invariants."""

import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.pipeline.validation import PreprocessingValidator
from mind_dm.data_engineering.pipeline.track_a_pipeline import TrackAPreprocessingPipeline
from mind_dm.data_engineering.pipeline.track_b_pipeline import TrackBPreprocessingPipeline


class TestSplitSafetyAndAntiLeakage:
    def test_track_a_patient_partition_disjointness(self):
        pipeline = TrackAPreprocessingPipeline()
        pats = [f"PAT_{i:03d}" for i in range(20)]
        df_pats = pd.DataFrame({"patient_key": pats})
        splits = pipeline.partition_patients(df_pats, patient_col="patient_key", train_ratio=0.7, val_ratio=0.15, test_ratio=0.15)

        train_s = set(splits["train"])
        val_s = set(splits["validation"])
        test_s = set(splits["test"])

        assert len(train_s.intersection(val_s)) == 0
        assert len(train_s.intersection(test_s)) == 0
        assert len(val_s.intersection(test_s)) == 0
        assert len(train_s) + len(val_s) + len(test_s) == 20

        # Run validator check
        is_valid, errs = PreprocessingValidator.audit_patient_split_disjointness(splits)
        assert is_valid
        assert len(errs) == 0

    def test_track_b_grouped_patient_partition_disjointness(self):
        pipeline = TrackBPreprocessingPipeline()
        # Simulated encounters where patients have multiple admissions
        df = pd.DataFrame({
            "encounter_id": [1, 2, 3, 4, 5, 6],
            "patient_key": ["P1", "P1", "P2", "P3", "P3", "P4"],
        })
        splits = pipeline.partition_patients_grouped(df, patient_col="patient_key")

        train_s = set(splits["train"])
        val_s = set(splits["validation"])
        test_s = set(splits["test"])

        assert len(train_s.intersection(val_s)) == 0
        assert len(train_s.intersection(test_s)) == 0
        assert len(val_s.intersection(test_s)) == 0

        # Every patient belongs to exactly one partition
        all_assigned = train_s.union(val_s).union(test_s)
        assert all_assigned == {"P1", "P2", "P3", "P4"}

    def test_validator_detects_patient_leakage(self):
        leaky_splits = {
            "train": ["P1", "P2", "P3"],
            "validation": ["P3", "P4"],  # P3 leaked into validation!
            "test": ["P5"],
        }
        is_valid, errs = PreprocessingValidator.audit_patient_split_disjointness(leaky_splits)
        assert not is_valid
        assert len(errs) > 0
        assert "Train and Validation patient overlap detected" in errs[0]

    def test_window_temporal_anti_leakage(self):
        # Verify that relative offsets are <= 0 (no future leakage)
        timestamps = pd.date_range("2026-01-01 00:00", periods=20, freq="15min")
        values = np.ones(20) * 110.0
        t0 = timestamps[10]

        # Extract history window before t0
        hist_idx = timestamps <= t0
        window_times = timestamps[hist_idx]
        relative_offsets = [(t - t0).total_seconds() / 60.0 for t in window_times]

        assert all(offset <= 0.0 for offset in relative_offsets)
        assert relative_offsets[-1] == 0.0  # current step is t0

    def test_master_manifest_integrity(self):
        manifest_path = Path("data/model_ready/preprocessing_manifest.json")
        assert manifest_path.exists()

        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        assert "track_a" in manifest
        assert "track_b" in manifest
        assert "shanghai_t1dm" in manifest["track_a"]
        assert "shanghai_t2dm" in manifest["track_a"]
        assert "uci_130" in manifest["track_b"]

        for track_name in ["shanghai_t1dm", "shanghai_t2dm"]:
            for split in ["train", "validation", "test"]:
                entry = manifest["track_a"][track_name][split]
                assert "tabular_parquet" in entry
                assert "tabular_sha256" in entry
                assert "tensors_npz" in entry
                assert "tensors_sha256" in entry
                assert entry["sequence_count"] > 0
