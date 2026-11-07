"""MIND-DM: Multi-Channel Medication-Aware Temporal Fusion Package (V2-P29)."""

from mind_dm.models.fusion.medication_channel import (
    BetaBinomialAdherenceEngine,
    BetaBinomialAdherenceEstimate,
    MedicationEvidenceTier,
    MedicationFeaturePipeline,
    MedicationTemporalIntervals,
    SemanticDiscordanceCalculator,
    SemanticDiscordanceMetrics,
    MEDICATION_TIER_EVIDENCE_WEIGHTS,
)
from mind_dm.models.fusion.medication_temporal_fusion import (
    AblationBenchmarkEngine,
    AblationMetricsRecord,
    AblationVariant,
    FEATURE_CHANNELS,
    MedicationTemporalFusionModel,
    compute_expected_calibration_error,
)

__all__ = [
    "MedicationEvidenceTier",
    "MEDICATION_TIER_EVIDENCE_WEIGHTS",
    "BetaBinomialAdherenceEngine",
    "BetaBinomialAdherenceEstimate",
    "SemanticDiscordanceMetrics",
    "SemanticDiscordanceCalculator",
    "MedicationTemporalIntervals",
    "MedicationFeaturePipeline",
    "AblationVariant",
    "FEATURE_CHANNELS",
    "AblationMetricsRecord",
    "MedicationTemporalFusionModel",
    "AblationBenchmarkEngine",
    "compute_expected_calibration_error",
]
