"""MIND-DM: Missing-Code Normalization Module.

Maps heterogeneous source missing-value tokens into the canonical 10-tier
MissingnessTypology contract without imputing or altering true distributions.
"""

from typing import Any, Dict, Optional, Tuple
from mind_dm.data_engineering.canonical_schemas import MissingnessTypology


class MissingCodeNormalizer:
    """Standardizes source missing-value codes into formal MissingnessTypology."""

    MISSING_TOKENS = {"?", "none", "null", "nan", "", "data not available", "missing", "unknown"}

    @classmethod
    def map_uci_130_code(
        cls,
        field_name: str,
        raw_val: Any,
    ) -> Tuple[Any, MissingnessTypology]:
        """Normalize UCI 130 missing values."""
        if raw_val is None:
            return None, MissingnessTypology.NOT_RECORDED

        val_str = str(raw_val).strip()

        # Check for unmeasured lab tests (max_glu_serum, A1Cresult)
        if field_name in ["max_glu_serum", "A1Cresult"]:
            if val_str.lower() == "none":
                return "None", MissingnessTypology.NOT_MEASURED
            return val_str, MissingnessTypology.PRESENT

        # Check for unrecorded administrative / demographic codes
        if val_str == "?":
            if field_name == "weight":
                return None, MissingnessTypology.NOT_RECORDED
            return "UNKNOWN", MissingnessTypology.UNKNOWN

        return val_str, MissingnessTypology.PRESENT

    @classmethod
    def map_shanghai_cgm_code(
        cls,
        field_name: str,
        raw_val: Any,
    ) -> Tuple[Any, MissingnessTypology]:
        """Normalize Shanghai CGM event tokens."""
        if raw_val is None:
            if field_name == "glucose":
                return None, MissingnessTypology.SENSOR_GAP
            return None, MissingnessTypology.NOT_APPLICABLE

        val_str = str(raw_val).strip()
        if val_str.lower() in ["", "data not available"]:
            return None, MissingnessTypology.NOT_APPLICABLE

        return raw_val, MissingnessTypology.PRESENT
