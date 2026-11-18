"""MIND-DM: Measurement Noise, Sensor Artefact Detection & Signal Quality Engine.

Provides interpretable, non-destructive signal quality intelligence for diabetes research.
"""

from mind_dm.data_engineering.signal_quality.change_point_candidates import ChangePointDetector
from mind_dm.data_engineering.signal_quality.detector_validation import DetectorValidator
from mind_dm.data_engineering.signal_quality.drift_candidates import SensorDriftDetector
from mind_dm.data_engineering.signal_quality.evidence_records import (
    ArtefactEvidenceRecord,
    ObservationQualityRecord,
    QualityAuditSummary,
)
from mind_dm.data_engineering.signal_quality.pisa_candidates import PISACandidateDetector
from mind_dm.data_engineering.signal_quality.plateau_detection import PlateauDetector
from mind_dm.data_engineering.signal_quality.quality_assessment import SignalQualityAssessor
from mind_dm.data_engineering.signal_quality.rate_of_change import RateOfChangeDetector
from mind_dm.data_engineering.signal_quality.robust_statistics import RobustStatisticsDetector
from mind_dm.data_engineering.signal_quality.rolling_residuals import RollingResidualDetector
from mind_dm.data_engineering.signal_quality.signal_descriptors import SignalDescriptorExtractor
from mind_dm.data_engineering.signal_quality.taxonomy import (
    TAXONOMY_METADATA,
    ArtefactCategory,
    SignalQualityStatus,
    ValidationStatus,
)
from mind_dm.data_engineering.signal_quality.visualization import SignalQualityVisualizer

__all__ = [
    "ArtefactCategory",
    "SignalQualityStatus",
    "ValidationStatus",
    "TAXONOMY_METADATA",
    "ArtefactEvidenceRecord",
    "ObservationQualityRecord",
    "QualityAuditSummary",
    "SignalDescriptorExtractor",
    "RateOfChangeDetector",
    "RobustStatisticsDetector",
    "RollingResidualDetector",
    "PlateauDetector",
    "ChangePointDetector",
    "SensorDriftDetector",
    "PISACandidateDetector",
    "SignalQualityAssessor",
    "DetectorValidator",
    "SignalQualityVisualizer",
]
