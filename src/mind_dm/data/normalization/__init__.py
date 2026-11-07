"""MIND-DM: Data Normalization, Units, Terminology & Deduplication Engine.

Provides timezone-aware parsing, decoupled 4-tier timestamps, UCUM-standard unit
conversions, LOINC/RxNorm terminology mapping, and clinical deduplication rules.
"""

from mind_dm.data.normalization.temporal_normalizer import PrecisionTier, TemporalNormalizer
from mind_dm.data.normalization.unit_converter import ClinicalUnitConverter
from mind_dm.data.normalization.terminology_mapper import TerminologyMapper
from mind_dm.data.normalization.deduplication_engine import (
    DeduplicationEngine,
    DuplicateClassification,
)

__all__ = [
    "ClinicalUnitConverter",
    "DeduplicationEngine",
    "DuplicateClassification",
    "PrecisionTier",
    "TemporalNormalizer",
    "TerminologyMapper",
]
