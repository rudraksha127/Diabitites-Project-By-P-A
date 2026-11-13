"""MIND-DM: Multi-Level Duplicate Detection & Reconciliation Module.

Detects exact file duplicates, exact row duplicates, candidate semantic duplicates,
and conflicting clinical observations without destructive record removal.
"""

import hashlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple


class DuplicateDetector:
    """Classifies duplicate relationships across raw and canonical data records."""

    @staticmethod
    def compute_file_hash(file_path: Path) -> str:
        """Level 1: Compute SHA-256 hash of a raw data file."""
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                hasher.update(chunk)
        return hasher.hexdigest()

    @staticmethod
    def classify_observation_pair(
        rec_a: Dict[str, Any],
        rec_b: Dict[str, Any],
    ) -> str:
        """Classify duplication or conflict state between two records."""
        # Check patient identity
        if rec_a.get("patient_key") != rec_b.get("patient_key"):
            return "DISTINCT_PATIENTS"

        # Check timestamp
        same_time = rec_a.get("event_time") == rec_b.get("event_time")
        same_measurement = rec_a.get("measurement_name") == rec_b.get("measurement_name")
        same_val = rec_a.get("canonical_value") == rec_b.get("canonical_value")

        if not same_time:
            # Identical value at different timestamps is a valid repeated observation
            return "VALID_REPEATED_OBSERVATION"

        # Same patient and same event_time
        if same_measurement and same_val:
            # Check source context
            if rec_a.get("source_record_reference") == rec_b.get("source_record_reference"):
                return "CONFIRMED_EXACT_DUPLICATE"
            return "CANDIDATE_SEMANTIC_DUPLICATE"

        if same_measurement and not same_val:
            return "CONFLICTING_RECORD"

        # Different measurement at same timestamp (e.g. glucose and ketone drawn simultaneously)
        return "CONCURRENT_DISTINCT_MEASUREMENTS"

    @classmethod
    def filter_exact_duplicates(
        cls,
        records: List[Dict[str, Any]],
        key_fields: List[str],
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Separate unique records from exact duplicates based on key_fields.
        
        Returns:
            Tuple of (unique_records, duplicate_records)
        """
        seen_keys: Set[Tuple[Any, ...]] = set()
        uniques: List[Dict[str, Any]] = []
        duplicates: List[Dict[str, Any]] = []

        for rec in records:
            composite_key = tuple(rec.get(k) for k in key_fields)
            if composite_key in seen_keys:
                duplicates.append(rec)
            else:
                seen_keys.add(composite_key)
                uniques.append(rec)

        return uniques, duplicates
