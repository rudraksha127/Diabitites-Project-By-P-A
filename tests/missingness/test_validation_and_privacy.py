"""Unit tests for Missingness Validation, Non-Imputation Invariants, and Privacy Protection.

Verifies mathematical consistency of (X, M, Delta), guarantees zero imputation occurred,
and verifies no PHI is leaked into analytical outputs.
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from mind_dm.data_engineering.missingness.validation import MissingnessValidator


class TestMissingnessValidationAndPrivacy:
    """Test suite for validation, invariant enforcement, and privacy guarantees."""

    def test_validate_x_m_delta_consistency_valid(self):
        x = np.array([120.0, np.nan, 135.0])
        m = np.array([1, 0, 1])
        delta = np.array([0.0, 15.0, 30.0])

        valid, errors = MissingnessValidator.validate_x_m_delta_consistency(x, m, delta)
        assert valid is True
        assert len(errors) == 0

    def test_validate_x_m_delta_consistency_detects_nan_under_mask_one(self):
        # Violation: X is NaN but M asserts observed (1)
        x = np.array([120.0, np.nan, 135.0])
        m = np.array([1, 1, 1])
        delta = np.array([0.0, 15.0, 30.0])

        valid, errors = MissingnessValidator.validate_x_m_delta_consistency(x, m, delta)
        assert valid is False
        assert any("NaN where mask M=1" in e for e in errors)

    def test_validate_x_m_delta_consistency_detects_negative_delta(self):
        x = np.array([120.0, 125.0])
        m = np.array([1, 1])
        delta = np.array([0.0, -15.0])  # Negative delta violation

        valid, errors = MissingnessValidator.validate_x_m_delta_consistency(x, m, delta)
        assert valid is False
        assert any("Negative elapsed time" in e for e in errors)

    def test_verify_zero_not_treated_as_missing(self):
        vals = np.array([0.0, 1.2, 0.5])
        mask_valid = np.array([1, 1, 1])  # 0.0 is observed (ketone 0.0 mmol/L)
        ok, msg = MissingnessValidator.verify_zero_not_treated_as_missing(vals, mask_valid, "ketone")
        assert ok is True

        mask_err = np.array([0, 1, 1])  # Erroneously masked zero
        ok_err, msg_err = MissingnessValidator.verify_zero_not_treated_as_missing(vals, mask_err, "ketone")
        assert ok_err is False
        assert "zero values coded as missing" in msg_err

    def test_non_imputation_invariant(self):
        orig_df = pd.DataFrame({"col_a": [1.0, np.nan, 3.0, np.nan]})
        # Invariant preserved: missing count is identical
        unmodified_df = pd.DataFrame({"col_a": [1.0, np.nan, 3.0, np.nan]})
        ok, _ = MissingnessValidator.verify_non_imputation_invariant(orig_df, unmodified_df, ["col_a"])
        assert ok is True

        # Invariant violated: someone applied forward-fill
        imputed_df = pd.DataFrame({"col_a": [1.0, 1.0, 3.0, 3.0]})
        ok_viol, viols = MissingnessValidator.verify_non_imputation_invariant(orig_df, imputed_df, ["col_a"])
        assert ok_viol is False
        assert len(viols) == 1
        assert "Imputation detected" in viols[0]

    def test_privacy_guarantee_no_phi_in_summary(self):
        summary_path = Path("data/missingness/missingness_summary.json")
        if not summary_path.exists():
            pytest.skip("missingness_summary.json not yet generated")

        with open(summary_path, "r", encoding="utf-8") as f:
            content = f.read().lower()

        forbidden_keys = ["mrn", "ssn", "social_security", "patient_name", "first_name", "last_name", "address"]
        for k in forbidden_keys:
            assert f'"{k}"' not in content, f"Forbidden PHI key found in summary: {k}"
