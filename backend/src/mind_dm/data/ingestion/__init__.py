"""MIND-DM: Data Ingestion & Canonical Event Architecture.

Provides raw-to-canonical ingestion pipelines, decoupled 4-tier timestamps,
5-tier medication semantic tracking, cryptographic provenance, and zero-loss quarantine.
"""

from mind_dm.data.ingestion.adapters.cgm_adapter import CGMAdapter
from mind_dm.data.ingestion.adapters.ehr_adapter import EHRAdapter
from mind_dm.data.ingestion.canonical_pipeline import CanonicalEventPipeline
from mind_dm.data.ingestion.models import (
    BatchIngestionSummary,
    CanonicalMedication,
    CanonicalObservation,
    DecoupledTimestamps,
    MedicationTier,
    ObservationType,
    QuarantineReasonCode,
    QuarantineRecord,
    RawRecord,
)
from mind_dm.data.ingestion.pii_scrubber import PIIScrubbingFormatter, scrub_payload, scrub_string

__all__ = [
    "BatchIngestionSummary",
    "CanonicalEventPipeline",
    "CanonicalMedication",
    "CanonicalObservation",
    "CGMAdapter",
    "DecoupledTimestamps",
    "EHRAdapter",
    "MedicationTier",
    "ObservationType",
    "PIIScrubbingFormatter",
    "QuarantineReasonCode",
    "QuarantineRecord",
    "RawRecord",
    "scrub_payload",
    "scrub_string",
]
