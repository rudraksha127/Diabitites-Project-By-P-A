"""Unit tests for Anti-Leakage Guardrails, Patient Isolation, and Chronological Invariants."""

import pandas as pd
import pytest
from pathlib import Path


def test_patient_split_isolation():
    """Verifies zero patient ID overlap across train, validation, and test splits."""
    labels_root = Path("data/model_ready/labels")

    for ds in ["shanghai_t2dm", "uci_130"]:
        ds_dir = labels_root / ds
        if not (ds_dir / "train").exists():
            continue

        train_pats = set(pd.read_parquet(ds_dir / "train" / "prediction_labels.parquet")["patient_key"])
        val_pats = set(pd.read_parquet(ds_dir / "validation" / "prediction_labels.parquet")["patient_key"])
        test_pats = set(pd.read_parquet(ds_dir / "test" / "prediction_labels.parquet")["patient_key"])

        # Strictly disjoint patient sets
        assert len(train_pats.intersection(val_pats)) == 0, f"Leakage: Train-Val patient overlap in {ds}"
        assert len(train_pats.intersection(test_pats)) == 0, f"Leakage: Train-Test patient overlap in {ds}"
        assert len(val_pats.intersection(test_pats)) == 0, f"Leakage: Val-Test patient overlap in {ds}"


def test_as_of_time_causal_enforcement():
    """Verifies that lookback timestamps strictly precede prediction index time."""
    labels_file = Path("data/model_ready/labels/shanghai_t2dm/train/prediction_labels.parquet")
    if not labels_file.exists():
        pytest.skip("Shanghai labels file not present")

    df = pd.read_parquet(labels_file)
    t0 = pd.to_datetime(df["prediction_index_time"])
    t_start = pd.to_datetime(df["lookback_start_time"])

    # Invariant: lookback_start_time < prediction_index_time
    assert (t_start < t0).all()
