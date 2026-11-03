"""MIND-DM: Preprocessed Data & Anti-Leakage Validator.

Verifies disjoint patient split integrity, as-of-time historical lookback compliance,
and tensor dimension validity.
"""

from typing import Any, Dict, List, Set, Tuple
import numpy as np


class PreprocessingValidator:
    """Audits preprocessed model-ready datasets against research invariants."""

    @staticmethod
    def audit_patient_split_disjointness(
        patient_splits: Dict[str, List[str]],
    ) -> Tuple[bool, List[str]]:
        """Verify zero patient overlap across train, validation, and test sets.
        
        Mandatory Invariant:
            Train, validation, and test patient partitions must be strictly disjoint.
        """
        errors = []
        train_set = set(patient_splits.get("train", []))
        val_set = set(patient_splits.get("validation", []))
        test_set = set(patient_splits.get("test", []))

        train_val_overlap = train_set.intersection(val_set)
        if train_val_overlap:
            errors.append(f"Train and Validation patient overlap detected: {train_val_overlap}")

        train_test_overlap = train_set.intersection(test_set)
        if train_test_overlap:
            errors.append(f"Train and Test patient overlap detected: {train_test_overlap}")

        val_test_overlap = val_set.intersection(test_set)
        if val_test_overlap:
            errors.append(f"Validation and Test patient overlap detected: {val_test_overlap}")

        return len(errors) == 0, errors

    @staticmethod
    def audit_sequence_anti_leakage(
        sample_sequences: List[Dict[str, Any]],
    ) -> Tuple[bool, List[str]]:
        """Verify that every sequence observation satisfies t <= t0."""
        errors = []
        for seq in sample_sequences:
            t0 = str(seq.get("prediction_index_timestamp", ""))
            # If sequence contains raw timestamps
            if "timestamps" in seq:
                for t in seq["timestamps"]:
                    t_str = t.isoformat() if hasattr(t, "isoformat") else str(t)
                    if t_str > t0:
                        errors.append(f"Anti-leakage failure: event at {t_str} exceeds prediction cutoff {t0}")
                        break

            # If relative times are present, must be <= 0.0
            if "relative_time_to_index" in seq:
                rel_arr = np.array(seq["relative_time_to_index"])
                if np.any(rel_arr > 1e-4):
                    errors.append(f"Anti-leakage failure: relative time > 0 detected: {rel_arr.max()}")

        return len(errors) == 0, errors

    @staticmethod
    def audit_tensor_shapes(
        tensor_dict: Dict[str, np.ndarray],
        expected_batch_size: int,
        expected_seq_len: int,
    ) -> Tuple[bool, List[str]]:
        """Verify that tensor batch dimensions match expectations."""
        errors = []
        for name, arr in tensor_dict.items():
            if arr.shape[0] != expected_batch_size:
                errors.append(f"Tensor '{name}' batch dimension {arr.shape[0]} != expected {expected_batch_size}")
            if arr.ndim >= 2 and arr.shape[1] != expected_seq_len:
                errors.append(f"Tensor '{name}' sequence dimension {arr.shape[1]} != expected {expected_seq_len}")

        return len(errors) == 0, errors
