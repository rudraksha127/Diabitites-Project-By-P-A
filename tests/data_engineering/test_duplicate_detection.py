"""Unit tests for Multi-Level Duplicate Detection module.

Verifies exact row duplicate filtering, semantic candidate duplicate classification,
and conflicting observation tagging.
"""

from pathlib import Path
import pytest

from mind_dm.data_engineering.detect_duplicates import DuplicateDetector


class TestDuplicateDetector:
    """Test suite for DuplicateDetector."""

    def test_filter_exact_duplicates(self):
        records = [
            {"id": "1", "val": 100},
            {"id": "2", "val": 105},
            {"id": "1", "val": 100},  # Exact duplicate key
            {"id": "3", "val": 110},
        ]
        uniques, dupes = DuplicateDetector.filter_exact_duplicates(records, key_fields=["id", "val"])
        assert len(uniques) == 3
        assert len(dupes) == 1
        assert dupes[0]["id"] == "1"

    def test_classify_distinct_patients(self):
        rec_a = {"patient_key": "PAT_01", "event_time": "2021-07-30T10:00:00", "canonical_value": 110}
        rec_b = {"patient_key": "PAT_02", "event_time": "2021-07-30T10:00:00", "canonical_value": 110}
        assert DuplicateDetector.classify_observation_pair(rec_a, rec_b) == "DISTINCT_PATIENTS"

    def test_classify_valid_repeated_observation(self):
        # Same value at distinct timestamps is a valid physiological observation
        rec_a = {"patient_key": "PAT_01", "event_time": "2021-07-30T10:00:00", "canonical_value": 110}
        rec_b = {"patient_key": "PAT_01", "event_time": "2021-07-30T10:15:00", "canonical_value": 110}
        assert DuplicateDetector.classify_observation_pair(rec_a, rec_b) == "VALID_REPEATED_OBSERVATION"

    def test_classify_candidate_semantic_duplicate(self):
        # Same patient, same timestamp, same measurement, same value, different source ref
        rec_a = {
            "patient_key": "PAT_01",
            "event_time": "2021-07-30T10:00:00",
            "measurement_name": "CGM",
            "canonical_value": 110,
            "source_record_reference": "sheet1:row_1",
        }
        rec_b = {
            "patient_key": "PAT_01",
            "event_time": "2021-07-30T10:00:00",
            "measurement_name": "CGM",
            "canonical_value": 110,
            "source_record_reference": "sheet2:row_1",
        }
        assert DuplicateDetector.classify_observation_pair(rec_a, rec_b) == "CANDIDATE_SEMANTIC_DUPLICATE"

    def test_classify_conflicting_record(self):
        # Same patient, same timestamp, same measurement, DIFFERENT value
        rec_a = {
            "patient_key": "PAT_01",
            "event_time": "2021-07-30T10:00:00",
            "measurement_name": "CGM",
            "canonical_value": 110,
        }
        rec_b = {
            "patient_key": "PAT_01",
            "event_time": "2021-07-30T10:00:00",
            "measurement_name": "CGM",
            "canonical_value": 165,
        }
        assert DuplicateDetector.classify_observation_pair(rec_a, rec_b) == "CONFLICTING_RECORD"
