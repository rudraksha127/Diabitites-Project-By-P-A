"""MIND-DM: Signal Plateau & Stuck-Value Detector.

Identifies unphysiological flatlines, ADC freeze conditions, and sensor quantization
while distinguishing legitimate euglycemic nocturnal stability.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

from mind_dm.data_engineering.signal_quality.taxonomy import ArtefactCategory, ValidationStatus
from mind_dm.data_engineering.signal_quality.evidence_records import ArtefactEvidenceRecord


class PlateauDetector:
    """Detects repeated identical readings and unphysiological zero-variance spans."""

    def __init__(
        self,
        min_consecutive_identical: int = 5,
        min_duration_minutes: float = 60.0,
        variance_threshold: float = 0.05,
        allow_euglycemic_stability: bool = True,
        euglycemic_stable_range: Tuple[float, float] = (80.0, 120.0),
    ) -> None:
        self.min_consecutive = min_consecutive_identical
        self.min_duration_min = min_duration_minutes
        self.var_threshold = variance_threshold
        self.allow_euglycemic = allow_euglycemic_stability
        self.euglycemic_range = euglycemic_stable_range

    def screen_events(
        self,
        values: np.ndarray,
        timestamps: Union[List[pd.Timestamp], pd.Series, np.ndarray],
        patient_key: str = "PATIENT",
        dataset_id: str = "SHANGHAI_CGM",
        track_id: str = "track_a",
    ) -> List[ArtefactEvidenceRecord]:
        """Screen observations for stuck values or abnormal flat segments."""
        n = len(values)
        records: List[ArtefactEvidenceRecord] = []
        if n < self.min_consecutive:
            return records

        dt_series = pd.Series(pd.to_datetime(timestamps))

        i = 0
        while i < n:
            val_start = values[i]
            if np.isnan(val_start):
                i += 1
                continue

            # Check consecutive identical values
            j = i + 1
            while j < n and not np.isnan(values[j]) and abs(values[j] - val_start) < 1e-4:
                j += 1

            count = j - i
            t_start = dt_series.iloc[i]
            t_end = dt_series.iloc[j - 1]
            duration_min = (t_end - t_start).total_seconds() / 60.0

            if count >= self.min_consecutive and duration_min >= self.min_duration_min:
                is_in_euglycemia = (
                    self.euglycemic_range[0] <= val_start <= self.euglycemic_range[1]
                )

                if is_in_euglycemia and self.allow_euglycemic:
                    # In normal euglycemia: could be high-quality metabolic stability
                    # However, identical float readings down to precision indicate possible quantization
                    confidence = 0.45
                    reason = (
                        f"Repeated identical value {val_start:.1f} mg/dL across {count} observations "
                        f"({duration_min:.1f} min). Occurs within euglycemia; flagged for review."
                    )
                else:
                    # Extreme value stuck (e.g. ceiling/floor clipping or lockup)
                    confidence = 0.85
                    reason = (
                        f"Unphysiological stuck value {val_start:.1f} mg/dL outside euglycemia "
                        f"maintained across {count} observations ({duration_min:.1f} min)."
                    )

                record = ArtefactEvidenceRecord(
                    record_id=f"PLATEAU-{patient_key}-{i:06d}",
                    patient_key=patient_key,
                    dataset_id=dataset_id,
                    track_id=track_id,
                    start_timestamp=t_start.isoformat(),
                    end_timestamp=t_end.isoformat(),
                    artefact_category=ArtefactCategory.CATEGORY_E_PLATEAU_STUCK_SIGNAL,
                    detection_method="PlateauDetector",
                    confidence_score=round(confidence, 4),
                    severity_magnitude=round(duration_min, 1),
                    unit="minutes",
                    validation_status=ValidationStatus.UNVERIFIED_SUSPICION,
                    flag_reason=reason,
                    supporting_evidence={
                        "stuck_value": float(val_start),
                        "consecutive_count": int(count),
                        "duration_minutes": float(duration_min),
                        "is_within_euglycemia": is_in_euglycemia,
                    },
                    requires_clinical_review=True,
                    is_true_extreme_protected=True,
                )
                records.append(record)

            i = j

        return records
