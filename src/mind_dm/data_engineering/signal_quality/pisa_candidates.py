"""MIND-DM: Pressure-Induced Sensor Attenuation (PISA) Candidate Screener.

Identifies transient compression artefacts while strictly upholding patient safety
and preventing the suppression of genuine hypoglycemia warnings.

Literature Reference Grounding:
- Manzoni et al. (2025), IEEE TBME, DOI: 10.1109/TBME.2025.3536805.
- Idi et al. (2025), IEEE JBHI, DOI: 10.1109/JBHI.2024.3465893.
- Lobo (2026), J Diabetes Sci Technol, DOI: 10.1177/19322968261469536.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

from mind_dm.data_engineering.signal_quality.taxonomy import ArtefactCategory, ValidationStatus
from mind_dm.data_engineering.signal_quality.evidence_records import ArtefactEvidenceRecord
from mind_dm.data_engineering.signal_quality.signal_descriptors import SignalDescriptorExtractor


class PISACandidateDetector:
    """Detects candidate Pressure-Induced Sensor Attenuation (compression drops).
    
    SAFETY MANDATE:
        Outputs must ALWAYS be labeled SUSPECTED_PISA unless direct physical pressure
        annotations exist. Hypoglycemia warnings must NEVER be suppressed based on PISA suspicion.
    """

    def __init__(
        self,
        min_drop_rate_mg_dl_per_min: float = 2.0,
        min_drop_magnitude_mg_dl: float = 30.0,
        min_duration_minutes: float = 15.0,
        max_duration_minutes: float = 180.0,
        min_rebound_rate_mg_dl_per_min: float = 1.5,
        rebound_recovery_ratio: float = 0.70,
        nocturnal_hours: List[int] = [22, 23, 0, 1, 2, 3, 4, 5, 6],
    ) -> None:
        self.min_drop_rate = min_drop_rate_mg_dl_per_min
        self.min_drop_mag = min_drop_magnitude_mg_dl
        self.min_dur_min = min_duration_minutes
        self.max_dur_min = max_duration_minutes
        self.min_rebound_rate = min_rebound_rate_mg_dl_per_min
        self.recovery_ratio = rebound_recovery_ratio
        self.nocturnal_hours = set(nocturnal_hours)

    def screen_events(
        self,
        values: np.ndarray,
        timestamps: Union[List[pd.Timestamp], pd.Series, np.ndarray],
        patient_key: str = "PATIENT",
        dataset_id: str = "SHANGHAI_CGM",
        track_id: str = "track_a",
    ) -> List[ArtefactEvidenceRecord]:
        """Screen telemetry for candidate PISA drop-nadir-rebound signatures.
        
        A PISA pattern is characterized by:
            1. An abrupt drop from a stable baseline (ROC <= -min_drop_rate)
            2. A low-glucose nadir lasting between 15 and 180 minutes
            3. A steep rebound (ROC >= min_rebound_rate) restoring >= 70% of baseline
        """
        n = len(values)
        records: List[ArtefactEvidenceRecord] = []
        if n < 5:
            return records

        dt_series = pd.Series(pd.to_datetime(timestamps))
        roc = SignalDescriptorExtractor.calculate_time_normalized_rate_of_change(
            values, dt_series, time_unit="minutes"
        )

        i = 1
        while i < n - 2:
            # 1. Check for abrupt drop onset
            if roc[i] <= -self.min_drop_rate:
                t_drop_start = dt_series.iloc[i - 1]
                val_baseline = values[i - 1]

                # Trace the drop to its local nadir
                nadir_idx = i
                while nadir_idx < n - 1 and values[nadir_idx + 1] <= values[nadir_idx]:
                    nadir_idx += 1

                val_nadir = values[nadir_idx]
                drop_mag = val_baseline - val_nadir

                if drop_mag >= self.min_drop_mag:
                    # 2. Check for rebound from nadir
                    rebound_end_idx = nadir_idx + 1
                    while rebound_end_idx < n - 1 and roc[rebound_end_idx] > 0.5:
                        rebound_end_idx += 1

                    if rebound_end_idx < n:
                        val_rebound = values[rebound_end_idx]
                        rebound_gain = val_rebound - val_nadir
                        rebound_ratio = rebound_gain / max(drop_mag, 1.0)

                        t_nadir = dt_series.iloc[nadir_idx]
                        t_rebound_end = dt_series.iloc[rebound_end_idx]
                        total_event_duration_min = (t_rebound_end - t_drop_start).total_seconds() / 60.0

                        # Check duration bounds and recovery ratio
                        if (
                            self.min_dur_min <= total_event_duration_min <= self.max_dur_min
                            and rebound_ratio >= self.recovery_ratio
                        ):
                            # Nocturnal bonus
                            drop_hour = t_drop_start.hour
                            is_nocturnal = drop_hour in self.nocturnal_hours

                            # Multi-factor confidence estimation
                            confidence = 0.50
                            if is_nocturnal:
                                confidence += 0.20
                            if abs(roc[i]) >= 3.0:
                                confidence += 0.15
                            if rebound_ratio >= 0.85:
                                confidence += 0.15
                            confidence = min(1.0, confidence)

                            # Safety check: does nadir touch severe hypoglycemia (< 54 mg/dL)?
                            is_critical_hypo = bool(val_nadir < 54.0)

                            record = ArtefactEvidenceRecord(
                                record_id=f"PISA-{patient_key}-{i:06d}",
                                patient_key=patient_key,
                                dataset_id=dataset_id,
                                track_id=track_id,
                                start_timestamp=t_drop_start.isoformat(),
                                end_timestamp=t_rebound_end.isoformat(),
                                artefact_category=ArtefactCategory.CATEGORY_D_PRESSURE_INDUCED_ATTENUATION,
                                detection_method="PISACandidateDetector",
                                confidence_score=round(confidence, 4),
                                severity_magnitude=round(drop_mag, 1),
                                unit="mg/dL",
                                validation_status=ValidationStatus.SUSPECTED_PISA,
                                flag_reason=(
                                    f"Suspected PISA: drop of {drop_mag:.1f} mg/dL at {roc[i]:.2f} mg/dL/min, "
                                    f"nadir {val_nadir:.1f} mg/dL, rebound recovery {rebound_ratio*100:.1f}% "
                                    f"across {total_event_duration_min:.1f} min"
                                    + (" (Nocturnal sleep hours)" if is_nocturnal else " (Daytime)")
                                ),
                                supporting_evidence={
                                    "baseline_glucose": float(val_baseline),
                                    "nadir_glucose": float(val_nadir),
                                    "rebound_glucose": float(val_rebound),
                                    "drop_magnitude_mg_dl": float(drop_mag),
                                    "drop_rate_mg_dl_per_min": float(roc[i]),
                                    "rebound_recovery_ratio": float(rebound_ratio),
                                    "duration_minutes": float(total_event_duration_min),
                                    "is_nocturnal": is_nocturnal,
                                    "touches_critical_hypoglycemia": is_critical_hypo,
                                    "safety_warning_suppression_prevented": True,
                                },
                                requires_clinical_review=True,
                                is_true_extreme_protected=True,
                            )
                            records.append(record)
                            i = rebound_end_idx
                            continue
            i += 1

        return records
