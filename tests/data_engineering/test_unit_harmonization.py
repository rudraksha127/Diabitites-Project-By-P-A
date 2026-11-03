"""Unit tests for Unit Harmonization module.

Verifies bidirectional mathematical conversions for glucose, HbA1c, and creatinine.
"""

import pytest

from mind_dm.data_engineering.harmonize_units import UnitHarmonizer


class TestUnitHarmonizer:
    """Test suite for UnitHarmonizer."""

    def test_glucose_identity_mg_dl(self):
        res = UnitHarmonizer.harmonize_glucose(126.5, "mg/dL")
        assert res["status"] == "SUCCESS"
        assert res["canonical_value"] == 126.5
        assert res["canonical_unit"] == "mg/dL"
        assert res["conversion_applied"] == "IDENTITY"

    def test_glucose_conversion_mmol_to_mg_dl(self):
        # 10.0 mmol/L * 18.0182 = 180.18 mg/dL
        res = UnitHarmonizer.harmonize_glucose(10.0, "mmol/L")
        assert res["status"] == "SUCCESS"
        assert res["canonical_value"] == 180.18
        assert res["canonical_unit"] == "mg/dL"
        assert res["conversion_applied"] == "MULTIPLY_18.0182"

    def test_glucose_non_numeric(self):
        res = UnitHarmonizer.harmonize_glucose("invalid_num", "mg/dL")
        assert res["status"] == "NON_NUMERIC_VALUE"
        assert res["canonical_value"] is None

    def test_glucose_unverified_unit(self):
        res = UnitHarmonizer.harmonize_glucose(100.0, "stone/furlong")
        assert res["status"] == "UNIT_NOT_VERIFIED"
        assert res["canonical_value"] is None

    def test_hba1c_ngsp_identity(self):
        res = UnitHarmonizer.harmonize_hba1c(7.5, "%")
        assert res["status"] == "SUCCESS"
        assert res["canonical_value"] == 7.5
        assert res["canonical_unit"] == "%"

    def test_hba1c_ifcc_to_ngsp_conversion(self):
        # 53 mmol/mol -> 0.09148 * 53 + 2.152 = 4.84844 + 2.152 = 7.00 %
        res = UnitHarmonizer.harmonize_hba1c(53.0, "mmol/mol")
        assert res["status"] == "SUCCESS"
        assert res["canonical_value"] == 7.0
        assert res["canonical_unit"] == "%"
        assert res["conversion_applied"] == "HOELZEL_IFCC_TO_NGSP"

    def test_creatinine_micromol_to_mg_dl(self):
        # 88.4 μmol/L is canonical SI unit μmol/L
        res_si = UnitHarmonizer.harmonize_creatinine(88.4, "μmol/L")
        assert res_si["status"] == "SUCCESS"
        assert res_si["canonical_value"] == 88.4
        assert res_si["canonical_unit"] == "μmol/L"

        # 1.0 mg/dL converts to 88.4 μmol/L
        res_us = UnitHarmonizer.harmonize_creatinine(1.0, "mg/dL")
        assert res_us["status"] == "SUCCESS"
        assert res_us["canonical_value"] == 88.4
        assert res_us["conversion_applied"] == "MULTIPLY_88.4"
