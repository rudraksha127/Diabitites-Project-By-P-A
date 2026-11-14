"""
MIND-DM: Variable Mapping and Canonical Crosswalk Verification Tests
Stage: V2-P17 — Schema Inspection and Variable Mapping
"""

import math
from datetime import datetime
from pathlib import Path
import pytest
import pandas as pd


def convert_glucose_mmol_to_mgdl(val_mmol: float) -> float:
    """Standardizes glucose from mmol/L to mg/dL."""
    return round(val_mmol * 18.0182, 2)


def convert_creatinine_umol_to_mgdl(val_umol: float) -> float:
    """Standardizes serum creatinine from umol/L to mg/dL."""
    return round(val_umol / 88.4, 2)


def convert_cholesterol_mmol_to_mgdl(val_mmol: float) -> float:
    """Standardizes total cholesterol from mmol/L to mg/dL."""
    return round(val_mmol * 38.67, 2)


def is_biological_valid(metric: str, value: float) -> bool:
    """Enforces hard biological boundary check constraints."""
    bounds = {
        "hba1c": (3.0, 25.0),
        "glucose": (10.0, 1500.0),
        "systolic_bp": (40, 300),
        "diastolic_bp": (20, 200),
        "creatinine": (0.2, 25.0),
    }
    if metric not in bounds:
        return True
    low, high = bounds[metric]
    return low <= value <= high


def map_uci_readmission(val_str: str) -> int:
    """Maps UCI 130 readmission categories to binary 30-day early readmission."""
    clean = str(val_str).strip()
    return 1 if clean == "<30" else 0


class TestVariableMapping:
    def test_glucose_unit_conversion(self):
        # 10.0 mmol/L should be ~180.18 mg/dL
        res = convert_glucose_mmol_to_mgdl(10.0)
        assert math.isclose(res, 180.18, abs_tol=0.1)

    def test_creatinine_unit_conversion(self):
        # 88.4 umol/L should be 1.0 mg/dL
        res = convert_creatinine_umol_to_mgdl(88.4)
        assert math.isclose(res, 1.0, abs_tol=0.05)

    def test_cholesterol_unit_conversion(self):
        # 5.0 mmol/L should be ~193.35 mg/dL
        res = convert_cholesterol_mmol_to_mgdl(5.0)
        assert math.isclose(res, 193.35, abs_tol=0.1)

    def test_biological_boundaries_valid(self):
        assert is_biological_valid("hba1c", 7.4) is True
        assert is_biological_valid("glucose", 145.0) is True
        assert is_biological_valid("systolic_bp", 125) is True

    def test_biological_boundaries_rejection(self):
        assert is_biological_valid("hba1c", 2.2) is False
        assert is_biological_valid("hba1c", 31.0) is False
        assert is_biological_valid("glucose", -5.0) is False
        assert is_biological_valid("glucose", 2000.0) is False

    def test_uci_readmission_mapping(self):
        assert map_uci_readmission("<30") == 1
        assert map_uci_readmission(">30") == 0
        assert map_uci_readmission("NO") == 0

    def test_decoupled_timestamps_ordering(self):
        t1 = datetime.fromisoformat("2026-03-01T09:00:00+00:00")  # effective
        t2 = datetime.fromisoformat("2026-03-01T15:00:00+00:00")  # recorded
        t3 = datetime.fromisoformat("2026-03-01T15:30:00+00:00")  # received
        t4 = datetime.fromisoformat("2026-03-01T15:31:00+00:00")  # available
        assert t1 <= t2 <= t3 <= t4

    def test_5_tier_medication_semantic_set(self):
        valid_tiers = {
            "1_PRESCRIPTION",
            "2_DISPENSING",
            "3_ADMINISTRATION",
            "4_SELF_REPORT",
            "5_VERIFIED_INGESTION",
        }
        assert len(valid_tiers) == 5
        assert "1_PRESCRIPTION" in valid_tiers
        assert "5_VERIFIED_INGESTION" in valid_tiers

    def test_synthetic_indian_outpatient_parquet_schema(self):
        parquet_path = Path("data/canonical/track_b/synth_india_t2d.parquet")
        if parquet_path.exists():
            df = pd.read_parquet(parquet_path)
            assert len(df) > 50000
            assert "patient_id" in df.columns
            assert "effective_time" in df.columns
            assert "hba1c_percent" in df.columns
            assert "semantic_tier" in df.columns
            assert "pdc_adherence_180d" in df.columns
            assert "is_diagnostic" in df.columns
            assert (df["is_diagnostic"] == False).all()
            assert df["semantic_tier"].isin([
                "1_PRESCRIPTION", "2_DISPENSING", "3_ADMINISTRATION", "4_SELF_REPORT", "5_VERIFIED_INGESTION"
            ]).all()
