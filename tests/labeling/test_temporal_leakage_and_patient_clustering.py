"""Unit tests for temporal anti-leakage audits and patient split isolation."""

import json
from pathlib import Path
import pandas as pd
import pytest

from mind_dm.labeling.leakage_checks import LabelLeakageAuditor


class TestTemporalLeakageAndPatientIsolation:
    def test_temporal_boundary_audit_clean(self):
        index_time = pd.Timestamp("2026-01-01 12:00:00")
        lookback = pd.date_range("2026-01-01 10:00:00", "2026-01-01 12:00:00", freq="15min")
        targets = pd.date_range("2026-01-01 12:15:00", "2026-01-01 13:00:00", freq="15min")

        is_valid, errs = LabelLeakageAuditor.audit_temporal_boundary(lookback, index_time, targets)
        assert is_valid is True
        assert len(errs) == 0

    def test_temporal_leakage_detected(self):
        index_time = pd.Timestamp("2026-01-01 12:00:00")
        # Contaminated lookback contains reading at 12:15:00 (after index!)
        contaminated_lookback = pd.to_datetime(["2026-01-01 11:45:00", "2026-01-01 12:15:00"])

        is_valid, errs = LabelLeakageAuditor.audit_temporal_boundary(contaminated_lookback, index_time)
        assert is_valid is False
        assert len(errs) == 1
        assert "LEAKAGE DETECTED" in errs[0]

    def test_target_boundary_error_detected(self):
        index_time = pd.Timestamp("2026-01-01 12:00:00")
        lookback = pd.to_datetime(["2026-01-01 11:45:00", "2026-01-01 12:00:00"])
        # Target recorded at index time 12:00:00 (not future!)
        bad_target = pd.to_datetime(["2026-01-01 12:00:00"])

        is_valid, errs = LabelLeakageAuditor.audit_temporal_boundary(lookback, index_time, bad_target)
        assert is_valid is False
        assert len(errs) == 1
        assert "TARGET BOUNDARY ERROR" in errs[0]

    def test_patient_split_isolation_audit(self):
        train_pats = {"P1", "P2", "P3"}
        val_pats = {"P4", "P5"}
        test_pats = {"P6", "P7"}

        is_clean, errs = LabelLeakageAuditor.audit_patient_split_isolation(train_pats, val_pats, test_pats)
        assert is_clean is True
        assert len(errs) == 0

        # Contaminated: P3 in train and val
        is_bad, bad_errs = LabelLeakageAuditor.audit_patient_split_isolation(train_pats, {"P3", "P4"}, test_pats)
        assert is_bad is False
        assert len(bad_errs) == 1
        assert "Patient overlap between train and validation" in bad_errs[0]

    def test_master_labels_manifest_integrity(self):
        manifest_path = Path("data/model_ready/labels_manifest.json")
        assert manifest_path.exists()

        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        assert manifest["manifest_name"] == "MIND_DM_PREDICTION_LABELS_MANIFEST"
        assert "task_feasibility_matrix" in manifest
        assert "track_a_labels" in manifest
        assert "track_b_labels" in manifest
        assert "shanghai_t1dm" in manifest["track_a_labels"]
        assert "shanghai_t2dm" in manifest["track_a_labels"]
        assert "uci_130" in manifest["track_b_labels"]

        # Check safety verification
        assert manifest["safety_verification"]["zero_models_trained"] is True
        assert manifest["safety_verification"]["zero_synthetic_interpolation_used"] is True
