"""MIND-DM: Comprehensive Test Suite for Temporal Normalization, Units & Terminology.

Stage: V2-P19 — Temporal Normalization Units Terminology
Verifies:
1. Timezone-Aware Timestamp Standardization (IST, CST, EST, UTC).
2. Prohibition of Blind Timezone Assumptions.
3. Decoupled 4-Tier Timestamps Ordering.
4. Precision Classification (EXACT_SECOND, MINUTE_ONLY, DATE_ONLY).
5. Lossless Clinical Unit Conversions (Glucose, HbA1c Hoelzel, Creatinine, Cholesterol, BP).
6. Standard Terminology Crosswalk (LOINC, RxNorm, ICD-10).
7. Deduplication Rules:
   - Filtering Exact Transmission Duplicates
   - Preserving Valid Repeated Clinical Measurements
   - Preserving Concurrent Distinct Panel Assays
   - Flagging Conflicting Simultaneous Observations
"""

from datetime import date, datetime, timezone, timedelta
import math
import pytest

from mind_dm.data.normalization.temporal_normalizer import PrecisionTier, TemporalNormalizer
from mind_dm.data.normalization.unit_converter import ClinicalUnitConverter
from mind_dm.data.normalization.terminology_mapper import TerminologyMapper
from mind_dm.data.normalization.deduplication_engine import (
    DeduplicationEngine,
    DuplicateClassification,
)


class TestTemporalNormalization:

    def test_timezone_aware_parsing_and_conversion(self):
        norm = TemporalNormalizer()
        
        # 1. Indian Outpatient (Asia/Kolkata: UTC+05:30)
        # 08:30 AM IST on 2026-11-01 -> 03:00 AM UTC
        res_ist = norm.normalize_timestamp(
            "2026-11-01 08:30:00",
            source_system="INDIAN_OUTPATIENT",
        )
        assert res_ist["status"] == "SUCCESS"
        assert res_ist["utc_datetime"].hour == 3
        assert res_ist["utc_datetime"].minute == 0
        assert res_ist["precision"] == PrecisionTier.EXACT_SECOND

        # 2. Shanghai CGM (Asia/Shanghai: UTC+08:00)
        # 08:00 AM CST on 2026-11-01 -> 00:00 AM UTC
        res_cst = norm.normalize_timestamp(
            "2026-11-01 08:00:00",
            source_system="SHANGHAI_CGM",
        )
        assert res_cst["status"] == "SUCCESS"
        assert res_cst["utc_datetime"].hour == 0
        assert res_cst["utc_datetime"].minute == 0

        # 3. Explicit ISO string with offset
        res_iso = norm.normalize_timestamp("2026-11-01T12:00:00+05:30")
        assert res_iso["status"] == "SUCCESS"
        assert res_iso["utc_datetime"].hour == 6
        assert res_iso["utc_datetime"].minute == 30

    def test_prohibition_of_blind_timezone_assumptions(self):
        norm = TemporalNormalizer()
        # When require_verified_tz is True, naive strings with unknown source must be blocked
        res = norm.normalize_timestamp(
            "2026-11-01 10:00:00",
            source_system=None,
            require_verified_tz=True,
        )
        assert res["status"] == "UNVERIFIED_TIMEZONE_BLOCKED"
        assert res["utc_datetime"] is None
        assert res["is_timezone_assumed"] is True

    def test_decoupled_four_tier_timestamps_causality(self):
        norm = TemporalNormalizer()
        eff = "2026-10-15T09:00:00+00:00"
        rec = "2026-10-15T09:15:00+00:00"
        ts = norm.create_decoupled_timestamps(effective_raw=eff, recorded_raw=rec)
        assert ts.validate_temporal_order() is True
        assert ts.effective_time <= ts.recorded_time
        assert ts.recorded_time <= ts.received_time
        assert ts.received_time <= ts.available_time

    def test_precision_classification(self):
        norm = TemporalNormalizer()
        
        # Second level
        r_sec = norm.normalize_timestamp("2026-11-01 08:15:32", source_system="DEFAULT_INDIA")
        assert r_sec["precision"] == PrecisionTier.EXACT_SECOND

        # Minute level
        r_min = norm.normalize_timestamp("2026-11-01 08:15", source_system="DEFAULT_INDIA")
        assert r_min["precision"] == PrecisionTier.MINUTE_ONLY

        # Date only
        r_date = norm.normalize_timestamp(date(2026, 11, 1), source_system="DEFAULT_INDIA")
        assert r_date["precision"] == PrecisionTier.DATE_ONLY


class TestClinicalUnitConverter:

    def test_glucose_unit_conversion_lossless(self):
        # 10.0 mmol/L -> 180.18 mg/dL
        res = ClinicalUnitConverter.convert_glucose("10.0", "mmol/L")
        assert res["status"] == "SUCCESS"
        assert res["original_value"] == "10.0"
        assert res["original_unit"] == "mmol/L"
        assert math.isclose(res["canonical_value"], 180.18, abs_tol=0.1)
        assert res["canonical_unit"] == "mg/dL"
        assert res["conversion_factor"] == ClinicalUnitConverter.GLUCOSE_MMOL_TO_MGDL

        # Identity mg/dL
        res_id = ClinicalUnitConverter.convert_glucose(125.0, "mg/dL")
        assert res_id["canonical_value"] == 125.0

        # Unrecognized unit
        res_unrec = ClinicalUnitConverter.convert_glucose(125.0, "furlongs/fortnight")
        assert res_unrec["status"] == "UNRECOGNIZED_UNIT"

    def test_hba1c_hoelzel_master_equation(self):
        # IFCC 48 mmol/mol -> NGSP: (0.09148 * 48) + 2.152 = 4.391 + 2.152 = 6.54%
        res = ClinicalUnitConverter.convert_hba1c("48.0", "mmol/mol")
        assert res["status"] == "SUCCESS"
        assert math.isclose(res["canonical_value"], 6.54, abs_tol=0.05)
        assert res["canonical_unit"] == "%"

        # Identity %
        res_pct = ClinicalUnitConverter.convert_hba1c(7.2, "%")
        assert res_pct["canonical_value"] == 7.2

    def test_creatinine_molar_conversion(self):
        # 88.4 umol/L -> 1.0 mg/dL
        res = ClinicalUnitConverter.convert_creatinine(88.4, "umol/L")
        assert res["status"] == "SUCCESS"
        assert math.isclose(res["canonical_value"], 1.0, abs_tol=0.05)
        assert res["canonical_unit"] == "mg/dL"

    def test_lipid_conversions(self):
        # Total Cholesterol 5.0 mmol/L -> 193.35 mg/dL
        res_chol = ClinicalUnitConverter.convert_cholesterol(5.0, "mmol/L", analyte="total")
        assert res_chol["status"] == "SUCCESS"
        assert math.isclose(res_chol["canonical_value"], 193.35, abs_tol=0.1)

        # Triglycerides 2.0 mmol/L -> 177.14 mg/dL
        res_trig = ClinicalUnitConverter.convert_cholesterol(2.0, "mmol/L", analyte="triglyceride")
        assert res_trig["status"] == "SUCCESS"
        assert math.isclose(res_trig["canonical_value"], 177.14, abs_tol=0.1)

    def test_blood_pressure_conversion(self):
        # 16.0 kPa -> 120.0 mmHg
        res_bp = ClinicalUnitConverter.convert_blood_pressure(16.0, "kPa")
        assert res_bp["status"] == "SUCCESS"
        assert math.isclose(res_bp["canonical_value"], 120.0, abs_tol=0.2)
        assert res_bp["canonical_unit"] == "mmHg"


class TestTerminologyMapper:

    def test_analyte_mapping(self):
        fpg = TerminologyMapper.map_analyte("fasting_glucose")
        assert fpg is not None
        assert fpg["loinc"] == "1558-6"
        assert fpg["unit"] == "mg/dL"

        hba1c = TerminologyMapper.map_analyte("HbA1c")
        assert hba1c is not None
        assert hba1c["loinc"] == "4548-4"

    def test_medication_mapping(self):
        met = TerminologyMapper.map_medication("Metformin Hydrochloride 500mg")
        assert met is not None
        assert met["cui"] == "6809"
        assert met["class"] == "Biguanide"

        glim = TerminologyMapper.map_medication("Glimepiride 2mg")
        assert glim is not None
        assert glim["cui"] == "25789"
        assert glim["class"] == "Sulfonylurea"

    def test_diagnosis_mapping(self):
        diag = TerminologyMapper.map_diagnosis("250.00")
        assert diag is not None
        assert diag["icd10"] == "E11.9"


class TestDeduplicationEngine:

    def test_distinguish_exact_duplicate_from_repeated_measurement(self):
        rec1 = {
            "patient_id": "PAT-001",
            "effective_time": "2026-03-01T09:00:00Z",
            "observation_type": "LAB_HBA1C",
            "canonical_value": 7.8,
            "source_file": "q1_labs.csv",
            "source_row_index": 5,
        }
        # Rec 2: Identical patient, identical value, but 3 MONTHS LATER
        rec2 = {
            "patient_id": "PAT-001",
            "effective_time": "2026-06-01T09:00:00Z",
            "observation_type": "LAB_HBA1C",
            "canonical_value": 7.8,
            "source_file": "q2_labs.csv",
            "source_row_index": 12,
        }
        # Rec 3: Re-transmitted identical packet (Exact duplicate)
        rec3 = {
            "patient_id": "PAT-001",
            "effective_time": "2026-03-01T09:00:00Z",
            "observation_type": "LAB_HBA1C",
            "canonical_value": 7.8,
            "source_file": "q1_labs.csv",
            "source_row_index": 5,
        }

        # Pair 1 vs 2: Must be VALID_REPEATED_MEASUREMENT
        cls_repeated = DeduplicationEngine.classify_pair(rec1, rec2)
        assert cls_repeated == DuplicateClassification.VALID_REPEATED_MEASUREMENT

        # Pair 1 vs 3: Must be EXACT_TRANSMISSION_DUPLICATE
        cls_duplicate = DeduplicationEngine.classify_pair(rec1, rec3)
        assert cls_duplicate == DuplicateClassification.EXACT_TRANSMISSION_DUPLICATE

    def test_concurrent_distinct_measurements(self):
        # Two assays drawn at the exact same venipuncture
        rec_glu = {
            "patient_id": "PAT-002",
            "effective_time": "2026-11-01T08:00:00Z",
            "observation_type": "LAB_FPG",
            "canonical_value": 134.0,
        }
        rec_creat = {
            "patient_id": "PAT-002",
            "effective_time": "2026-11-01T08:00:00Z",
            "observation_type": "LAB_CREATININE",
            "canonical_value": 1.1,
        }
        res = DeduplicationEngine.classify_pair(rec_glu, rec_creat)
        assert res == DuplicateClassification.CONCURRENT_DISTINCT_MEASUREMENTS

    def test_conflicting_simultaneous_observation(self):
        # Contradictory values for the same analyte at the exact same instant
        rec_a = {
            "patient_id": "PAT-003",
            "effective_time": "2026-11-01T08:00:00Z",
            "observation_type": "LAB_FPG",
            "canonical_value": 140.0,
        }
        rec_b = {
            "patient_id": "PAT-003",
            "effective_time": "2026-11-01T08:00:00Z",
            "observation_type": "LAB_FPG",
            "canonical_value": 190.0,
        }
        res = DeduplicationEngine.classify_pair(rec_a, rec_b)
        assert res == DuplicateClassification.CONFLICTING_SIMULTANEOUS_OBSERVATION

    def test_filter_batch_workflow(self):
        batch = [
            {"patient_id": "P1", "effective_time": "2026-01-01", "observation_type": "HbA1c", "canonical_value": 7.0, "source_file": "f1", "source_row_index": 1},
            {"patient_id": "P1", "effective_time": "2026-04-01", "observation_type": "HbA1c", "canonical_value": 7.0, "source_file": "f2", "source_row_index": 1}, # Valid repeat
            {"patient_id": "P1", "effective_time": "2026-01-01", "observation_type": "HbA1c", "canonical_value": 7.0, "source_file": "f1", "source_row_index": 1}, # Re-transmission
            {"patient_id": "P1", "effective_time": "2026-01-01", "observation_type": "Creatinine", "canonical_value": 1.0, "source_file": "f1", "source_row_index": 2}, # Concurrent distinct
            {"patient_id": "P1", "effective_time": "2026-01-01", "observation_type": "Creatinine", "canonical_value": 2.5, "source_file": "f1", "source_row_index": 3}, # Conflicting simultaneous
        ]
        res = DeduplicationEngine.filter_batch(batch)
        assert res["total_processed"] == 5
        assert res["retained_count"] == 3  # (Jan HbA1c, Apr HbA1c, Jan Creatinine)
        assert res["duplicate_count"] == 1 # (Jan HbA1c repeat)
        assert res["conflict_count"] == 1  # (Jan Creatinine 2.5 conflicting)
