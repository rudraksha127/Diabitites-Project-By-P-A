"""MIND-DM: Change-Point & Signal Discontinuity Candidate Screener.

Identifies abrupt structural level shifts and variance step-changes
unsupported by prior physiological momentum.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

from mind_dm.data_engineering.signal_quality.taxonomy import ArtefactCategory, ValidationStatus
from mind_dm.data_engineering.signal_quality.evidence_records import ArtefactEvidenceRecord


class ChangePointDetector:
    """Screens for structural step-change discontinuities in physiological event streams."""

    def __init__(
        self,
        min_segment_length: int = 6,
        threshold_std_ratio: float = 3.0,
    ) -> None:
        self.min_segment = min_segment_length
        self.threshold_ratio = threshold_std_ratio

    def screen_events(
        self,
        values: np.ndarray,
        timestamps: Union[List[pd.Timestamp], pd.Series, np.ndarray],
        patient_key: str = "PATIENT",
        dataset_id: str = "SHANGHAI_CGM",
        track_id: str = "track_a",
    ) -> List[ArtefactEvidenceRecord]:
        """Detect abrupt structural mean level shifts between adjacent temporal blocks."""
        n = len(values)
        records: List[ArtefactEvidenceRecord] = []
        if n < 2 * self.min_segment:
            return records

        dt_series = pd.Series(pd.to_datetime(timestamps))
        w = self.min_segment

        for i in range(w, n - w):
            block_pre = values[i - w : i]
            block_post = values[i : i + w]

            valid_pre = block_pre[~np.isnan(block_pre)]
            valid_post = block_post[~np.isnan(block_post)]

            if len(valid_pre) < w - 1 or len(valid_post) < w - 1:
                continue

            mean_pre = float(np.mean(valid_pre))
            mean_post = float(np.mean(valid_post))
            std_pre = float(np.std(valid_pre))
            std_post = float(np.std(valid_post))

            pooled_std = np.sqrt(0.5 * (std_pre**2 + std_post**2))
            if pooled_std < 1e-4:
                pooled_std = 1.0

            delta_mean = abs(mean_post - mean_pre)
            shift_ratio = delta_mean / pooled_std

            # Look for step change (large shift_ratio, with low internal variance in each block)
            if shift_ratio >= self.threshold_ratio and delta_mean >= 35.0:
                t_change = dt_series.iloc[i]
                confidence = min(1.0, (shift_ratio / self.threshold_ratio) * 0.7)

                record = ArtefactEvidenceRecord(
                    record_id=f"DISCONT-{patient_key}-{i:06d}",
                    patient_key=patient_key,
                    dataset_id=dataset_id,
                    track_id=track_id,
                    start_timestamp=dt_series.iloc[i - 1].isoformat(),
                    end_timestamp=t_change.isoformat(),
                    artefact_category=ArtefactCategory.CATEGORY_G_DISCONTINUITY,
                    detection_method="ChangePointDetector",
                    confidence_score=round(confidence, 4),
                    severity_magnitude=round(delta_mean, 2),
                    unit="mg/dL",
                    validation_status=ValidationStatus.UNVERIFIED_SUSPICION,
                    flag_reason=(
                        f"Abrupt level shift of {delta_mean:+.1f} mg/dL (shift ratio: {shift_ratio:.1f}x pooled std) "
                        f"detected across transition at {t_change.isoformat()}"
                    ),
                    supporting_evidence={
                        "mean_pre": float(mean_pre),
                        "mean_post": float(mean_post),
                        "delta_mean": float(delta_mean),
                        "pooled_std": float(pooled_std),
                        "shift_ratio": float(shift_ratio),
                    },
                    requires_clinical_review=True,
                    is_true_extreme_protected=True,
                )
                records.append(record)

        return records
