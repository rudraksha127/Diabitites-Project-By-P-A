"""MIND-DM: Integrated Pipeline Stage Registry.

Defines the 9 formal stages of the preprocessing pipeline DAG, execution prerequisites,
and stage validation contracts.
"""

from enum import Enum
from typing import Any, Dict, List, Optional


class PipelineStage(str, Enum):
    """The 9 formal stages of the MIND-DM preprocessing pipeline."""

    STAGE_01_SCHEMA_VALIDATION = "STAGE_01_SCHEMA_VALIDATION"
    STAGE_02_CANONICAL_MAPPING = "STAGE_02_CANONICAL_MAPPING"
    STAGE_03_TIMESTAMP_UNIT_NORMALIZATION = "STAGE_03_TIMESTAMP_UNIT_NORMALIZATION"
    STAGE_04_MISSINGNESS_REPRESENTATION = "STAGE_04_MISSINGNESS_REPRESENTATION"
    STAGE_05_TEMPORAL_SEQUENCE_ENGINEERING = "STAGE_05_TEMPORAL_SEQUENCE_ENGINEERING"
    STAGE_06_SIGNAL_QUALITY_ASSESSMENT = "STAGE_06_SIGNAL_QUALITY_ASSESSMENT"
    STAGE_07_SPLIT_AWARE_NORMALIZATION = "STAGE_07_SPLIT_AWARE_NORMALIZATION"
    STAGE_08_MODEL_READY_ADAPTER_DISPATCH = "STAGE_08_MODEL_READY_ADAPTER_DISPATCH"
    STAGE_09_MANIFEST_AND_LINEAGE = "STAGE_09_MANIFEST_AND_LINEAGE"


STAGE_METADATA: Dict[PipelineStage, Dict[str, Any]] = {
    PipelineStage.STAGE_01_SCHEMA_VALIDATION: {
        "name": "Dataset & Schema Validation",
        "upstream": [],
        "description": "Verifies presence and schema compatibility of input raw datasets.",
    },
    PipelineStage.STAGE_02_CANONICAL_MAPPING: {
        "name": "Canonical Record Mapping",
        "upstream": [PipelineStage.STAGE_01_SCHEMA_VALIDATION],
        "description": "Maps source-specific variables to MIND-DM canonical schemas.",
    },
    PipelineStage.STAGE_03_TIMESTAMP_UNIT_NORMALIZATION: {
        "name": "Timestamp Normalization & Unit Harmonization",
        "upstream": [PipelineStage.STAGE_02_CANONICAL_MAPPING],
        "description": "Converts timestamps to UTC ISO-8601 and units to canonical standards.",
    },
    PipelineStage.STAGE_04_MISSINGNESS_REPRESENTATION: {
        "name": "Deep Missingness Representation",
        "upstream": [PipelineStage.STAGE_03_TIMESTAMP_UNIT_NORMALIZATION],
        "description": "Computes explicit observation masks and time-delta decay matrices.",
    },
    PipelineStage.STAGE_05_TEMPORAL_SEQUENCE_ENGINEERING: {
        "name": "Irregular Temporal Sequence Engineering",
        "upstream": [PipelineStage.STAGE_04_MISSINGNESS_REPRESENTATION],
        "description": "Extracts leakage-free historical lookback sequences and sessions.",
    },
    PipelineStage.STAGE_06_SIGNAL_QUALITY_ASSESSMENT: {
        "name": "Signal Quality Assessment",
        "upstream": [PipelineStage.STAGE_05_TEMPORAL_SEQUENCE_ENGINEERING],
        "description": "Annotates measurement reliability, PISA suspicion, and noise flags.",
    },
    PipelineStage.STAGE_07_SPLIT_AWARE_NORMALIZATION: {
        "name": "Split-Aware Normalization & Scaling",
        "upstream": [PipelineStage.STAGE_06_SIGNAL_QUALITY_ASSESSMENT],
        "description": "Fits scalers and encoders strictly on training partitions.",
    },
    PipelineStage.STAGE_08_MODEL_READY_ADAPTER_DISPATCH: {
        "name": "Model-Ready Adapter Dispatch",
        "upstream": [PipelineStage.STAGE_07_SPLIT_AWARE_NORMALIZATION],
        "description": "Formats tensors for Tabular, LSTM/GRU, GRU-D, Transformer, and Event models.",
    },
    PipelineStage.STAGE_09_MANIFEST_AND_LINEAGE: {
        "name": "Artifact Manifestation & Lineage Audit",
        "upstream": [PipelineStage.STAGE_08_MODEL_READY_ADAPTER_DISPATCH],
        "description": "Generates verifiable manifests, checksums, and record reconciliation.",
    },
}
