"""MIND-DM: Data Consistency & Clinical Plausibility Validator.

Validates structural schema conformance, chronological sequence ordering,
physiological plausibility ranges, and referential integrity without deleting extreme events.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple


class ConsistencyValidator:
    """Enforces biomedical and structural validation rules on clinical records."""

    @staticmethod
    def validate_cgm_consistency(rec: Dict[str, Any]) -> Tuple[str, Optional[str]]:
        """Validate Track A CGM observation record.
        
        Returns:
            Tuple of (status, reason):
                - VALID_RECORD
                - POTENTIAL_CLINICAL_EXTREME
                - POTENTIAL_MEASUREMENT_ERROR
                - INVALID_RECORD
        """
        # 1. Structural check
        required = ["patient_key", "event_time", "glucose_canonical_value"]
        for req in required:
            if rec.get(req) is None:
                return "INVALID_RECORD", f"Missing required field: {req}"

        g = rec["glucose_canonical_value"]
        if not isinstance(g, (int, float)):
            return "INVALID_RECORD", f"Glucose value not numeric: {g}"

        # 2. Hard physical bounds (<20 or >600 mg/dL)
        if g < 20.0 or g > 600.0:
            return "INVALID_RECORD", f"Glucose out of physical bounds [20, 600]: {g}"

        # 3. Rate of change feasibility (|ROC| > 5.0 mg/dL/min)
        roc = rec.get("rate_of_change")
        if roc is not None and abs(roc) > 5.0:
            return "POTENTIAL_MEASUREMENT_ERROR", f"Rate of change exceeds physical threshold: {roc} mg/dL/min"

        # 4. Clinical extremes (Severe Hypo < 54 or Severe Hyper > 250)
        if g < 54.0 or g > 250.0:
            return "POTENTIAL_CLINICAL_EXTREME", f"Genuine clinical extreme: {g} mg/dL"

        return "VALID_RECORD", None

    @staticmethod
    def validate_inpatient_encounter_consistency(rec: Dict[str, Any]) -> Tuple[str, Optional[str]]:
        """Validate Track B hospital encounter record.
        
        Returns:
            Tuple of (status, reason)
        """
        required = ["encounter_id", "patient_key", "length_of_stay_days"]
        for req in required:
            if rec.get(req) is None:
                return "INVALID_RECORD", f"Missing required encounter field: {req}"

        los = rec["length_of_stay_days"]
        if los < 1.0 or los > 14.0:
            return "INVALID_RECORD", f"Length of stay outside eligible criteria [1, 14]: {los}"

        admit = rec.get("admit_time")
        discharge = rec.get("discharge_time")
        if isinstance(admit, datetime) and isinstance(discharge, datetime):
            if discharge < admit:
                return "INVALID_RECORD", f"Chronological violation: discharge {discharge} before admit {admit}"

        return "VALID_RECORD", None
