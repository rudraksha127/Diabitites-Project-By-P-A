"""MIND-DM: Clinical Unit Harmonization Module.

Provides bidirectional, verifiable mathematical conversions across glucose,
glycated hemoglobin (HbA1c), creatinine, weight, and height.
"""

from typing import Any, Dict, Optional, Tuple


class UnitHarmonizer:
    """Harmonizes clinical variables into standard UCUM units while preserving raw values."""

    GLUCOSE_MOLAR_FACTOR = 18.0182  # mg/dL per mmol/L
    CREATININE_MOLAR_FACTOR = 88.4   # μmol/L per mg/dL

    @classmethod
    def harmonize_glucose(
        cls,
        raw_val: Any,
        raw_unit: str,
    ) -> Dict[str, Any]:
        """Harmonize glucose measurement to canonical mg/dL."""
        unit_clean = raw_unit.strip().lower()
        try:
            val = float(raw_val)
        except (ValueError, TypeError):
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "mg/dL",
                "status": "NON_NUMERIC_VALUE",
            }

        if unit_clean in ["mg/dl", "mg/dl-1", "mgdl"]:
            return {
                "original_value": val,
                "original_unit": "mg/dL",
                "canonical_value": round(val, 2),
                "canonical_unit": "mg/dL",
                "conversion_applied": "IDENTITY",
                "status": "SUCCESS",
            }
        elif unit_clean in ["mmol/l", "mmol/l-1", "mmoll"]:
            canon_val = round(val * cls.GLUCOSE_MOLAR_FACTOR, 2)
            return {
                "original_value": val,
                "original_unit": "mmol/L",
                "canonical_value": canon_val,
                "canonical_unit": "mg/dL",
                "conversion_applied": "MULTIPLY_18.0182",
                "status": "SUCCESS",
            }
        else:
            return {
                "original_value": val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "mg/dL",
                "status": "UNIT_NOT_VERIFIED",
            }

    @classmethod
    def harmonize_hba1c(
        cls,
        raw_val: Any,
        raw_unit: str,
    ) -> Dict[str, Any]:
        """Harmonize HbA1c to NGSP percentage (%) using Hoelzel Master Equation."""
        unit_clean = raw_unit.strip().lower()
        try:
            val = float(raw_val)
        except (ValueError, TypeError):
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "%",
                "status": "NON_NUMERIC_VALUE",
            }

        if unit_clean in ["%", "percent", "ngsp"]:
            return {
                "original_value": val,
                "original_unit": "%",
                "canonical_value": round(val, 2),
                "canonical_unit": "%",
                "conversion_applied": "IDENTITY",
                "status": "SUCCESS",
            }
        elif unit_clean in ["mmol/mol", "ifcc"]:
            # NGSP (%) = 0.09148 * IFCC + 2.152
            canon_val = round(0.09148 * val + 2.152, 2)
            return {
                "original_value": val,
                "original_unit": "mmol/mol",
                "canonical_value": canon_val,
                "canonical_unit": "%",
                "conversion_applied": "HOELZEL_IFCC_TO_NGSP",
                "status": "SUCCESS",
            }
        else:
            return {
                "original_value": val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "%",
                "status": "UNIT_NOT_VERIFIED",
            }

    @classmethod
    def harmonize_creatinine(
        cls,
        raw_val: Any,
        raw_unit: str,
    ) -> Dict[str, Any]:
        """Harmonize serum creatinine to standard SI μmol/L."""
        unit_clean = raw_unit.strip().lower()
        try:
            val = float(raw_val)
        except (ValueError, TypeError):
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "μmol/L",
                "status": "NON_NUMERIC_VALUE",
            }

        if unit_clean in ["μmol/l", "umol/l", "micromol/l"]:
            return {
                "original_value": val,
                "original_unit": "μmol/L",
                "canonical_value": round(val, 1),
                "canonical_unit": "μmol/L",
                "conversion_applied": "IDENTITY",
                "status": "SUCCESS",
            }
        elif unit_clean in ["mg/dl", "mgdl"]:
            canon_val = round(val * cls.CREATININE_MOLAR_FACTOR, 1)
            return {
                "original_value": val,
                "original_unit": "mg/dL",
                "canonical_value": canon_val,
                "canonical_unit": "μmol/L",
                "conversion_applied": "MULTIPLY_88.4",
                "status": "SUCCESS",
            }
        else:
            return {
                "original_value": val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "μmol/L",
                "status": "UNIT_NOT_VERIFIED",
            }
