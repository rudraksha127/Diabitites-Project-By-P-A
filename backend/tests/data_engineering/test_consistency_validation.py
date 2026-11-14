"""Unit tests for Data Consistency & Clinical Plausibility Validator.

Verifies physiological bounds enforcement, rate-of-change screening,
clinical extreme preservation, and encounter chronological validity.
"""

from datetime import datetime
import pytest

from mind_dm.data_engineering.validate_consistency import ConsistencyValidator


class TestConsistencyValidator:
    """Test suite for ConsistencyValidator."""

    def test_cgm_valid_in_range(self):
        rec = {
            "patient_key": "PAT_01",
            "event_time": datetime(2021, 7, 30, 10, 0),
            "glucose_canonical_value": 120.0,
            "rate_of_change": 0.5,
        }
        status, reason = ConsistencyValidator.validate_cgm_consistency(rec)
        assert status == "VALID_RECORD"
        assert reason is None

    def test_cgm_out_of_physical_bounds(self):
        # Physical lower bound is 20 mg/dL, upper bound is 600 mg/dL
        rec_low = {
            "patient_key": "PAT_01",
            "event_time": datetime(2021, 7, 30, 10, 0),
            "glucose_canonical_value": 15.0,
        }
        status_low, _ = ConsistencyValidator.validate_cgm_consistency(rec_low)
        assert status_low == "INVALID_RECORD"

        rec_high = {
            "patient_key": "PAT_01",
            "event_time": datetime(2021, 7, 30, 10, 0),
            "glucose_canonical_value": 650.0,
        }
        status_high, _ = ConsistencyValidator.validate_cgm_consistency(rec_high)
        assert status_high == "INVALID_RECORD"

    def test_cgm_clinical_extreme_preservation(self):
        # Severe Hypoglycemia (<54) must be tagged POTENTIAL_CLINICAL_EXTREME and never deleted
        rec_hypo = {
            "patient_key": "PAT_01",
            "event_time": datetime(2021, 7, 30, 10, 0),
            "glucose_canonical_value": 48.0,
        }
        status, reason = ConsistencyValidator.validate_cgm_consistency(rec_hypo)
        assert status == "POTENTIAL_CLINICAL_EXTREME"

        # Severe Hyperglycemia (>250)
        rec_hyper = {
            "patient_key": "PAT_01",
            "event_time": datetime(2021, 7, 30, 10, 0),
            "glucose_canonical_value": 310.0,
        }
        status_hyper, _ = ConsistencyValidator.validate_cgm_consistency(rec_hyper)
        assert status_hyper == "POTENTIAL_CLINICAL_EXTREME"

    def test_cgm_rate_of_change_jump(self):
        # ROC > 5.0 mg/dL/min is physiologically impossible and flagged as sensor jump
        rec_jump = {
            "patient_key": "PAT_01",
            "event_time": datetime(2021, 7, 30, 10, 0),
            "glucose_canonical_value": 180.0,
            "rate_of_change": 7.5,
        }
        status, reason = ConsistencyValidator.validate_cgm_consistency(rec_jump)
        assert status == "POTENTIAL_MEASUREMENT_ERROR"

    def test_inpatient_los_bounds(self):
        rec_valid = {
            "encounter_id": "ENC_01",
            "patient_key": "PAT_01",
            "length_of_stay_days": 4.0,
        }
        status, _ = ConsistencyValidator.validate_inpatient_encounter_consistency(rec_valid)
        assert status == "VALID_RECORD"

        rec_out_of_bounds = {
            "encounter_id": "ENC_02",
            "patient_key": "PAT_01",
            "length_of_stay_days": 18.0,  # > 14 days
        }
        status_inv, _ = ConsistencyValidator.validate_inpatient_encounter_consistency(rec_out_of_bounds)
        assert status_inv == "INVALID_RECORD"

    def test_inpatient_chronological_violation(self):
        rec_chrono = {
            "encounter_id": "ENC_03",
            "patient_key": "PAT_01",
            "length_of_stay_days": 3.0,
            "admit_time": datetime(2005, 5, 10),
            "discharge_time": datetime(2005, 5, 5),  # Before admit!
        }
        status, reason = ConsistencyValidator.validate_inpatient_encounter_consistency(rec_chrono)
        assert status == "INVALID_RECORD"
        assert "Chronological violation" in reason
