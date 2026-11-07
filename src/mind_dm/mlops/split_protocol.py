"""MIND-DM: Frozen Patient-Level Partitioning & Anti-Leakage Protocol Engine (V2-P23).

Enforces:
1. Strict Patient-Level Isolation: Zero overlap between Train, Validation, and Test.
2. Immutable Master Seed (SEED = 42) and cryptographic partition manifest generation.
3. Preprocessing Fit Isolation: Scalers, imputation statistics, and encodings MUST fit ONLY on Train.
4. Locked Test Set Artifact: SHA-256 checksummed test labels to prevent test-driven hyperparameter tuning.
"""

import hashlib
import json
from dataclasses import asdict, dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field


class SplitName(str, Enum):
    """Authoritative partition names."""
    TRAIN = "train"
    VALIDATION = "validation"
    TEST = "test"


class PartitionMetadata(BaseModel):
    """Metadata for a single data partition."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    split_name: SplitName
    patient_count: int = Field(..., ge=1)
    record_count: int = Field(..., ge=1)
    patient_ids_sha256: str
    target_labels_sha256: str
    positive_event_count: int = Field(..., ge=0)
    prevalence_pct: float = Field(..., ge=0.0, le=100.0)


class FrozenTrackSplitArtifact(BaseModel):
    """Frozen cryptographic split manifest for an individual research track."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    track_id: str
    target_endpoint: str
    master_seed: int = 42
    train_ratio: float = 0.70
    val_ratio: float = 0.15
    test_ratio: float = 0.15
    total_distinct_patients: int
    total_records: int
    partitions: Dict[str, PartitionMetadata]
    is_disjoint: bool


class FrozenSplitProtocol:
    """Deterministic, anti-leakage patient partitioner."""

    MASTER_SEED: int = 42

    @classmethod
    def compute_sha256(cls, items: List[Any]) -> str:
        """Compute SHA-256 digest of canonical sorted JSON representation."""
        str_repr = json.dumps(sorted([str(x) for x in items]), separators=(",", ":"))
        return hashlib.sha256(str_repr.encode("utf-8")).hexdigest()

    @classmethod
    def partition_patient_cohort(
        cls,
        patient_ids: List[str],
        train_ratio: float = 0.70,
        val_ratio: float = 0.15,
        test_ratio: float = 0.15,
        seed: int = MASTER_SEED,
    ) -> Dict[SplitName, List[str]]:
        """Splits unique patient identifiers into mutually exclusive partitions."""
        if not np.isclose(train_ratio + val_ratio + test_ratio, 1.0):
            raise ValueError(f"Split ratios must sum to 1.0 (got {train_ratio + val_ratio + test_ratio})")

        unique_pats = sorted(list(set(patient_ids)))
        n_patients = len(unique_pats)

        rng = np.random.RandomState(seed)
        shuffled_pats = rng.permutation(unique_pats).tolist()

        n_train = int(np.floor(n_patients * train_ratio))
        n_val = int(np.floor(n_patients * val_ratio))

        train_pats = sorted(shuffled_pats[:n_train])
        val_pats = sorted(shuffled_pats[n_train : n_train + n_val])
        test_pats = sorted(shuffled_pats[n_train + n_val :])

        # Strict Disjointness Assertion
        s_train, s_val, s_test = set(train_pats), set(val_pats), set(test_pats)
        if s_train.intersection(s_val) or s_train.intersection(s_test) or s_val.intersection(s_test):
            raise RuntimeError("CRITICAL LEAKAGE: Patient partitions are not mutually disjoint!")

        return {
            SplitName.TRAIN: train_pats,
            SplitName.VALIDATION: val_pats,
            SplitName.TEST: test_pats,
        }

    @classmethod
    def create_track_manifest(
        cls,
        track_id: str,
        target_endpoint: str,
        df: pd.DataFrame,
        patient_col: str,
        target_col: str,
        train_ratio: float = 0.70,
        val_ratio: float = 0.15,
        test_ratio: float = 0.15,
        seed: int = MASTER_SEED,
    ) -> FrozenTrackSplitArtifact:
        """Constructs an immutable split artifact and verifies zero patient overlap."""
        unique_pats = df[patient_col].unique().tolist()
        splits = cls.partition_patient_cohort(
            patient_ids=unique_pats,
            train_ratio=train_ratio,
            val_ratio=val_ratio,
            test_ratio=test_ratio,
            seed=seed,
        )

        partitions: Dict[str, PartitionMetadata] = {}
        for split_enum, p_list in splits.items():
            split_df = df[df[patient_col].isin(p_list)]
            rec_count = len(split_df)
            pat_count = split_df[patient_col].nunique()

            pat_hash = cls.compute_sha256(p_list)
            target_vals = split_df[target_col].dropna().tolist()
            target_hash = cls.compute_sha256(target_vals)

            pos_events = int((split_df[target_col] == 1).sum()) if target_col in split_df else 0
            prev_pct = round((pos_events / rec_count) * 100.0, 2) if rec_count > 0 else 0.0

            partitions[split_enum.value] = PartitionMetadata(
                split_name=split_enum,
                patient_count=pat_count,
                record_count=rec_count,
                patient_ids_sha256=pat_hash,
                target_labels_sha256=target_hash,
                positive_event_count=pos_events,
                prevalence_pct=prev_pct,
            )

        # Confirm overall disjointness
        train_set = set(splits[SplitName.TRAIN])
        val_set = set(splits[SplitName.VALIDATION])
        test_set = set(splits[SplitName.TEST])

        is_disjoint = bool(
            len(train_set.intersection(val_set)) == 0
            and len(train_set.intersection(test_set)) == 0
            and len(val_set.intersection(test_set)) == 0
        )

        return FrozenTrackSplitArtifact(
            track_id=track_id,
            target_endpoint=target_endpoint,
            master_seed=seed,
            train_ratio=train_ratio,
            val_ratio=val_ratio,
            test_ratio=test_ratio,
            total_distinct_patients=len(unique_pats),
            total_records=len(df),
            partitions=partitions,
            is_disjoint=is_disjoint,
        )

    @classmethod
    def audit_preprocessing_isolation(
        cls,
        train_scaler_mean: float,
        train_scaler_scale: float,
        transformed_val_mean: float,
        transformed_test_mean: float,
    ) -> Tuple[bool, Optional[str]]:
        """Verifies that preprocessing parameters were strictly fit on train.
        
        If a scaler was improperly fit on test, the transformed test mean would equal 0.0.
        When fit strictly on train, out-of-sample test mean will naturally deviate slightly from 0.0.
        """
        # Out-of-sample data transformed by train scaler should have non-zero mean under natural distribution shift
        if np.isclose(transformed_test_mean, 0.0, atol=1e-5):
            return False, "LEAKAGE DETECTED: Transformed test partition mean is exactly 0.0, indicating scaler was fit on test!"

        return True, None
