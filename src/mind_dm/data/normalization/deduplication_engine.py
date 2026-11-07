"""MIND-DM: Clinical Deduplication Engine & Provenance Auditor.

Differentiates:
1. EXACT_TRANSMISSION_DUPLICATE: Re-sent identical packet or identical file row -> Filtered safely.
2. VALID_REPEATED_MEASUREMENT: True longitudinal clinical monitoring over time -> Retained intact!
3. CONCURRENT_DISTINCT_MEASUREMENTS: Simultaneous distinct tests from the same encounter -> Retained intact!
4. CONFLICTING_SIMULTANEOUS_OBSERVATION: Contradictory values for the same analyte at the same instant -> Flagged for audit.
"""

from enum import Enum
import hashlib
from typing import Any, Dict, List, Optional, Set, Tuple


class DuplicateClassification(str, Enum):
    """Categorization of record pairs or duplicate events."""
    EXACT_TRANSMISSION_DUPLICATE = "EXACT_TRANSMISSION_DUPLICATE"
    VALID_REPEATED_MEASUREMENT = "VALID_REPEATED_MEASUREMENT"
    CONCURRENT_DISTINCT_MEASUREMENTS = "CONCURRENT_DISTINCT_MEASUREMENTS"
    CONFLICTING_SIMULTANEOUS_OBSERVATION = "CONFLICTING_SIMULTANEOUS_OBSERVATION"
    DISTINCT_PATIENT_RECORDS = "DISTINCT_PATIENT_RECORDS"


class DeduplicationEngine:
    """Clinical-aware deduplication and provenance verification engine."""

    @staticmethod
    def classify_pair(
        rec_a: Dict[str, Any],
        rec_b: Dict[str, Any],
    ) -> DuplicateClassification:
        """Classifies the clinical and provenance relationship between two records."""
        pat_a = rec_a.get("patient_id") or rec_a.get("patient_key")
        pat_b = rec_b.get("patient_id") or rec_b.get("patient_key")
        if pat_a != pat_b:
            return DuplicateClassification.DISTINCT_PATIENT_RECORDS

        time_a = rec_a.get("effective_time") or rec_a.get("event_time") or rec_a.get("timestamp")
        time_b = rec_b.get("effective_time") or rec_b.get("event_time") or rec_b.get("timestamp")

        # Longitudinal dimension: Different timestamps represent true clinical series
        if time_a != time_b:
            return DuplicateClassification.VALID_REPEATED_MEASUREMENT

        # Same timestamp dimension: Inspect analyte or drug identity
        type_a = rec_a.get("observation_type") or rec_a.get("measurement_name") or rec_a.get("medication_name")
        type_b = rec_b.get("observation_type") or rec_b.get("measurement_name") or rec_b.get("medication_name")

        if type_a != type_b:
            return DuplicateClassification.CONCURRENT_DISTINCT_MEASUREMENTS

        # Same patient, same timestamp, same analyte: Inspect values
        val_a = rec_a.get("canonical_value") or rec_a.get("value")
        val_b = rec_b.get("canonical_value") or rec_b.get("value")

        if val_a == val_b:
            return DuplicateClassification.EXACT_TRANSMISSION_DUPLICATE

        return DuplicateClassification.CONFLICTING_SIMULTANEOUS_OBSERVATION

    @classmethod
    def filter_batch(
        cls,
        records: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Separates valid unique events, repeated clinical measurements, and network duplicates.
        
        Returns:
            Dict containing:
                - retained_records: List of records to commit
                - duplicate_transmissions: List of filtered duplicate records
                - conflicting_records: List of records with conflicting values for audit
        """
        seen_exact_signatures: Set[str] = set()
        seen_timestamp_analyte: Dict[Tuple[str, str, str], Dict[str, Any]] = {}

        retained: List[Dict[str, Any]] = []
        duplicates: List[Dict[str, Any]] = []
        conflicts: List[Dict[str, Any]] = []

        for rec in records:
            pat_id = str(rec.get("patient_id") or rec.get("patient_key") or "")
            ts = str(rec.get("effective_time") or rec.get("event_time") or rec.get("timestamp") or "")
            item_type = str(rec.get("observation_type") or rec.get("measurement_name") or rec.get("medication_name") or "")
            val = str(rec.get("canonical_value") if rec.get("canonical_value") is not None else rec.get("value", ""))
            src_file = str(rec.get("source_file", ""))
            src_idx = str(rec.get("source_row_index", ""))

            # Signature for exact transmission duplicate
            sig = f"{pat_id}|{ts}|{item_type}|{val}|{src_file}|{src_idx}"
            if sig in seen_exact_signatures:
                duplicates.append(rec)
                continue
            seen_exact_signatures.add(sig)

            # Check for simultaneous observation on same analyte
            ta_key = (pat_id, ts, item_type)
            if ta_key in seen_timestamp_analyte:
                prior = seen_timestamp_analyte[ta_key]
                prior_val = str(prior.get("canonical_value") if prior.get("canonical_value") is not None else prior.get("value", ""))
                if prior_val != val:
                    # Conflicting simultaneous measurement: flag for clinical audit
                    conflicts.append(rec)
                    continue
                else:
                    # Exact value re-transmitted under different file or row reference
                    duplicates.append(rec)
                    continue

            seen_timestamp_analyte[ta_key] = rec
            retained.append(rec)

        return {
            "retained_records": retained,
            "duplicate_transmissions": duplicates,
            "conflicting_records": conflicts,
            "total_processed": len(records),
            "retained_count": len(retained),
            "duplicate_count": len(duplicates),
            "conflict_count": len(conflicts),
        }
