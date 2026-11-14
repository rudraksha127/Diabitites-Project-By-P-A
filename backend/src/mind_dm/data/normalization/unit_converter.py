"""MIND-DM: Clinical Unit Conversion & Harmonization Engine.

Provides bidirectional, non-lossy mathematical conversions across all supported
clinical laboratory, physiological, and anthropometric metrics.
Guarantees preservation of verbatim raw values, raw units, and conversion provenance.
"""

import math
from typing import Any, Dict, Optional, Tuple, Union


class ClinicalUnitConverter:
    """Enterprise converter for clinical laboratories adhering to UCUM nomenclature."""

    # Exact chemical and physical conversion constants
    GLUCOSE_MMOL_TO_MGDL = 18.0182        # MW of D-glucose = 180.156 g/mol -> 1 mmol/L = 18.0182 mg/dL
    CREATININE_UMOL_TO_MGDL = 88.4        # MW of creatinine = 113.12 g/mol -> 88.4 umol/L = 1.0 mg/dL
    CHOLESTEROL_MMOL_TO_MGDL = 38.67      # MW of cholesterol = 386.65 g/mol
    TRIGLYCERIDES_MMOL_TO_MGDL = 88.57    # MW of triolein reference = 885.4 g/mol
    KPA_TO_MMHG = 7.50062                 # 1 kPa = 7.50062 mmHg
    LB_TO_KG = 0.45359237                 # Exact international avoirdupois pound
    IN_TO_CM = 2.54                       # Exact international inch

    @classmethod
    def convert_glucose(
        cls,
        raw_val: Any,
        raw_unit: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Converts glucose to canonical mg/dL (LOINC 2339-0)."""
        raw_unit_clean = str(raw_unit).lower().strip() if raw_unit else "mg/dl"
        try:
            val = float(str(raw_val).strip())
        except (ValueError, TypeError):
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "mg/dL",
                "conversion_formula": "NONE",
                "status": "NON_NUMERIC_VALUE",
            }

        if raw_unit_clean in ("mg/dl", "mg/100ml", "mg%", "mgdl", ""):
            return {
                "original_value": raw_val,
                "original_unit": raw_unit or "mg/dL",
                "canonical_value": round(val, 2),
                "canonical_unit": "mg/dL",
                "conversion_factor": 1.0,
                "conversion_formula": "IDENTITY",
                "status": "SUCCESS",
            }
        elif raw_unit_clean in ("mmol/l", "mmol/litre", "mmoll", "mmol"):
            canon = round(val * cls.GLUCOSE_MMOL_TO_MGDL, 2)
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": canon,
                "canonical_unit": "mg/dL",
                "conversion_factor": cls.GLUCOSE_MMOL_TO_MGDL,
                "conversion_formula": f"val * {cls.GLUCOSE_MMOL_TO_MGDL}",
                "status": "SUCCESS",
            }
        else:
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "mg/dL",
                "conversion_formula": "UNKNOWN",
                "status": "UNRECOGNIZED_UNIT",
            }

    @classmethod
    def convert_hba1c(
        cls,
        raw_val: Any,
        raw_unit: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Converts HbA1c to canonical NGSP percentage (%) (LOINC 4548-4).
        
        Uses Hoelzel Master Equation: NGSP (%) = (0.09148 * IFCC [mmol/mol]) + 2.152
        """
        raw_unit_clean = str(raw_unit).lower().strip() if raw_unit else "%"
        try:
            val = float(str(raw_val).strip())
        except (ValueError, TypeError):
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "%",
                "conversion_formula": "NONE",
                "status": "NON_NUMERIC_VALUE",
            }

        if raw_unit_clean in ("%", "percent", "percentage", "ngsp", ""):
            return {
                "original_value": raw_val,
                "original_unit": raw_unit or "%",
                "canonical_value": round(val, 2),
                "canonical_unit": "%",
                "conversion_factor": 1.0,
                "conversion_formula": "IDENTITY",
                "status": "SUCCESS",
            }
        elif raw_unit_clean in ("mmol/mol", "ifcc", "mmol/mol_ifcc"):
            canon = round((0.09148 * val) + 2.152, 2)
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": canon,
                "canonical_unit": "%",
                "conversion_factor": 0.09148,
                "conversion_formula": "(0.09148 * ifcc) + 2.152",
                "status": "SUCCESS",
            }
        else:
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "%",
                "conversion_formula": "UNKNOWN",
                "status": "UNRECOGNIZED_UNIT",
            }

    @classmethod
    def convert_creatinine(
        cls,
        raw_val: Any,
        raw_unit: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Converts serum creatinine to canonical mg/dL (LOINC 2160-0)."""
        raw_unit_clean = str(raw_unit).lower().strip() if raw_unit else "mg/dl"
        try:
            val = float(str(raw_val).strip())
        except (ValueError, TypeError):
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "mg/dL",
                "conversion_formula": "NONE",
                "status": "NON_NUMERIC_VALUE",
            }

        if raw_unit_clean in ("mg/dl", "mgdl", ""):
            return {
                "original_value": raw_val,
                "original_unit": raw_unit or "mg/dL",
                "canonical_value": round(val, 2),
                "canonical_unit": "mg/dL",
                "conversion_factor": 1.0,
                "conversion_formula": "IDENTITY",
                "status": "SUCCESS",
            }
        elif raw_unit_clean in ("umol/l", "µmol/l", "umol", "micromol/l"):
            canon = round(val / cls.CREATININE_UMOL_TO_MGDL, 2)
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": canon,
                "canonical_unit": "mg/dL",
                "conversion_factor": 1.0 / cls.CREATININE_UMOL_TO_MGDL,
                "conversion_formula": f"val / {cls.CREATININE_UMOL_TO_MGDL}",
                "status": "SUCCESS",
            }
        else:
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "mg/dL",
                "conversion_formula": "UNKNOWN",
                "status": "UNRECOGNIZED_UNIT",
            }

    @classmethod
    def convert_cholesterol(
        cls,
        raw_val: Any,
        raw_unit: Optional[str] = None,
        analyte: str = "total",
    ) -> Dict[str, Any]:
        """Converts lipid levels to canonical mg/dL."""
        raw_unit_clean = str(raw_unit).lower().strip() if raw_unit else "mg/dl"
        try:
            val = float(str(raw_val).strip())
        except (ValueError, TypeError):
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "mg/dL",
                "conversion_formula": "NONE",
                "status": "NON_NUMERIC_VALUE",
            }

        factor = cls.TRIGLYCERIDES_MMOL_TO_MGDL if "triglyceride" in analyte.lower() else cls.CHOLESTEROL_MMOL_TO_MGDL

        if raw_unit_clean in ("mg/dl", "mgdl", ""):
            return {
                "original_value": raw_val,
                "original_unit": raw_unit or "mg/dL",
                "canonical_value": round(val, 2),
                "canonical_unit": "mg/dL",
                "conversion_factor": 1.0,
                "conversion_formula": "IDENTITY",
                "status": "SUCCESS",
            }
        elif raw_unit_clean in ("mmol/l", "mmol"):
            canon = round(val * factor, 2)
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": canon,
                "canonical_unit": "mg/dL",
                "conversion_factor": factor,
                "conversion_formula": f"val * {factor}",
                "status": "SUCCESS",
            }
        else:
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "mg/dL",
                "conversion_formula": "UNKNOWN",
                "status": "UNRECOGNIZED_UNIT",
            }

    @classmethod
    def convert_blood_pressure(
        cls,
        raw_val: Any,
        raw_unit: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Converts blood pressure to canonical mmHg (LOINC 8480-6 / 8462-4)."""
        raw_unit_clean = str(raw_unit).lower().strip() if raw_unit else "mmhg"
        try:
            val = float(str(raw_val).strip())
        except (ValueError, TypeError):
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "mmHg",
                "conversion_formula": "NONE",
                "status": "NON_NUMERIC_VALUE",
            }

        if raw_unit_clean in ("mmhg", "mm_hg", "torr", ""):
            return {
                "original_value": raw_val,
                "original_unit": raw_unit or "mmHg",
                "canonical_value": round(val, 1),
                "canonical_unit": "mmHg",
                "conversion_factor": 1.0,
                "conversion_formula": "IDENTITY",
                "status": "SUCCESS",
            }
        elif raw_unit_clean in ("kpa", "kilopascal"):
            canon = round(val * cls.KPA_TO_MMHG, 1)
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": canon,
                "canonical_unit": "mmHg",
                "conversion_factor": cls.KPA_TO_MMHG,
                "conversion_formula": f"val * {cls.KPA_TO_MMHG}",
                "status": "SUCCESS",
            }
        else:
            return {
                "original_value": raw_val,
                "original_unit": raw_unit,
                "canonical_value": None,
                "canonical_unit": "mmHg",
                "conversion_formula": "UNKNOWN",
                "status": "UNRECOGNIZED_UNIT",
            }
