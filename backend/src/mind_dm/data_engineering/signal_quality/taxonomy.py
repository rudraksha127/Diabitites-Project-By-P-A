"""MIND-DM: Signal Quality & Artefact Taxonomy Module.

Defines standardized clinical signal quality categories, validation states,
and evidence-driven observation statuses for diabetes management systems.
"""

from enum import Enum
from typing import Dict, Any


class ArtefactCategory(str, Enum):
    """Formal artefact taxonomy for biomedical time series."""

    CATEGORY_A_POTENTIAL_RANDOM_NOISE = "CATEGORY_A_POTENTIAL_RANDOM_NOISE"
    CATEGORY_B_ISOLATED_SPIKE = "CATEGORY_B_ISOLATED_SPIKE"
    CATEGORY_C_ISOLATED_DROP = "CATEGORY_C_ISOLATED_DROP"
    CATEGORY_D_PRESSURE_INDUCED_ATTENUATION = "CATEGORY_D_PRESSURE_INDUCED_ATTENUATION"
    CATEGORY_E_PLATEAU_STUCK_SIGNAL = "CATEGORY_E_PLATEAU_STUCK_SIGNAL"
    CATEGORY_F_SENSOR_DRIFT = "CATEGORY_F_SENSOR_DRIFT"
    CATEGORY_G_DISCONTINUITY = "CATEGORY_G_DISCONTINUITY"
    CATEGORY_H_SENSOR_SESSION_TRANSITION = "CATEGORY_H_SENSOR_SESSION_TRANSITION"
    CATEGORY_I_PHYSIOLOGICAL_RAPID_CHANGE = "CATEGORY_I_PHYSIOLOGICAL_RAPID_CHANGE"
    CATEGORY_J_PHYSIOLOGICAL_SENSOR_LAG = "CATEGORY_J_PHYSIOLOGICAL_SENSOR_LAG"
    CATEGORY_K_UNKNOWN_ANOMALY = "CATEGORY_K_UNKNOWN_ANOMALY"


class SignalQualityStatus(str, Enum):
    """Categorical reliability assessment for clinical observations."""

    HIGH_CONFIDENCE_OBSERVATION = "HIGH_CONFIDENCE_OBSERVATION"
    ACCEPTABLE_SIGNAL = "ACCEPTABLE_SIGNAL"
    REVIEW_RECOMMENDED = "REVIEW_RECOMMENDED"
    SUSPECTED_ARTEFACT = "SUSPECTED_ARTEFACT"
    UNCONFIRMED_SENSOR_ISSUE = "UNCONFIRMED_SENSOR_ISSUE"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


class ValidationStatus(str, Enum):
    """Validation level of a detected signal quality finding."""

    UNVERIFIED_SUSPICION = "UNVERIFIED_SUSPICION"
    SUSPECTED_PISA = "SUSPECTED_PISA"  # Mandatory for PISA without physical pressure labels
    LABELED_BENCHMARK = "LABELED_BENCHMARK"
    CLINICIAN_REVIEWED = "CLINICIAN_REVIEWED"
    REJECTED_AS_PHYSIOLOGICAL = "REJECTED_AS_PHYSIOLOGICAL"


TAXONOMY_METADATA: Dict[ArtefactCategory, Dict[str, Any]] = {
    ArtefactCategory.CATEGORY_A_POTENTIAL_RANDOM_NOISE: {
        "name": "Potential Random Noise",
        "description": "Small irregular fluctuations arising from sensor electronics or interstitial micro-environment.",
        "is_artefact": True,
        "default_validation": ValidationStatus.UNVERIFIED_SUSPICION,
    },
    ArtefactCategory.CATEGORY_B_ISOLATED_SPIKE: {
        "name": "Isolated Spike",
        "description": "Abrupt non-physiological positive excursion with immediate return to baseline.",
        "is_artefact": True,
        "default_validation": ValidationStatus.UNVERIFIED_SUSPICION,
    },
    ArtefactCategory.CATEGORY_C_ISOLATED_DROP: {
        "name": "Isolated Drop",
        "description": "Abrupt non-physiological negative excursion with immediate return to baseline.",
        "is_artefact": True,
        "default_validation": ValidationStatus.UNVERIFIED_SUSPICION,
    },
    ArtefactCategory.CATEGORY_D_PRESSURE_INDUCED_ATTENUATION: {
        "name": "Pressure-Induced Sensor Attenuation (PISA)",
        "description": "Transient false glucose decline caused by external mechanical compression on the sensor.",
        "is_artefact": True,
        "default_validation": ValidationStatus.SUSPECTED_PISA,
    },
    ArtefactCategory.CATEGORY_E_PLATEAU_STUCK_SIGNAL: {
        "name": "Plateau / Stuck Signal",
        "description": "Prolonged identical or near-zero variance readings uncharacteristic of living human glucose dynamics.",
        "is_artefact": True,
        "default_validation": ValidationStatus.UNVERIFIED_SUSPICION,
    },
    ArtefactCategory.CATEGORY_F_SENSOR_DRIFT: {
        "name": "Sensor Drift",
        "description": "Gradual systematic measurement bias over multi-day wear caused by biofouling or enzymatic decay.",
        "is_artefact": True,
        "default_validation": ValidationStatus.UNVERIFIED_SUSPICION,
    },
    ArtefactCategory.CATEGORY_G_DISCONTINUITY: {
        "name": "Signal Discontinuity",
        "description": "Abrupt level shift or step change unsupported by clinical actions or prior trends.",
        "is_artefact": True,
        "default_validation": ValidationStatus.UNVERIFIED_SUSPICION,
    },
    ArtefactCategory.CATEGORY_H_SENSOR_SESSION_TRANSITION: {
        "name": "Sensor Session Transition",
        "description": "Perturbation or instability associated with sensor insertion, warm-up, or replacement.",
        "is_artefact": False,
        "default_validation": ValidationStatus.UNVERIFIED_SUSPICION,
    },
    ArtefactCategory.CATEGORY_I_PHYSIOLOGICAL_RAPID_CHANGE: {
        "name": "Physiological Rapid Change",
        "description": "Genuine, rapid glucose excursion resulting from carbohydrate intake, insulin bolus, or exercise.",
        "is_artefact": False,
        "default_validation": ValidationStatus.REJECTED_AS_PHYSIOLOGICAL,
    },
    ArtefactCategory.CATEGORY_J_PHYSIOLOGICAL_SENSOR_LAG: {
        "name": "Physiological / Sensor Lag",
        "description": "Expected physiological transport delay between blood glucose and interstitial fluid compartment.",
        "is_artefact": False,
        "default_validation": ValidationStatus.UNVERIFIED_SUSPICION,
    },
    ArtefactCategory.CATEGORY_K_UNKNOWN_ANOMALY: {
        "name": "Unknown Anomaly",
        "description": "Unusual pattern or contradiction that cannot be attributed with confidence to defined categories.",
        "is_artefact": True,
        "default_validation": ValidationStatus.UNVERIFIED_SUSPICION,
    },
}
