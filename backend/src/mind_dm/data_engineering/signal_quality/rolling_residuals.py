"""MIND-DM: Rolling Local Residual Anomaly Detector.

Evaluates deviation of individual observations from robust local trend surfaces.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

from mind_dm.data_engineering.signal_quality.taxonomy import ArtefactCategory, ValidationStatus
from mind_dm.data_engineering.signal_quality.evidence_records import ArtefactEvidenceRecord


class RollingResidualDetector:
    """Computes local trend residuals and flags unmodelled local discrepancies."""

    def __init__(
        self,
        window_points: int = 9,
        max_residual_mg_dl: float = 40.0,
        relative_residual_ratio: float = 0.35,
    ) -> None:
        self.window_points = window_points
        self.max_residual = max_residual_mg_dl
        self.rel_ratio = relative_residual_ratio

    def screen_events(
        self,
        values: np.ndarray,
        timestamps: Union[List[pd.Timestamp], pd.Series, np.ndarray],
        patient_key: str = "PATIENT",
        dataset_id: str = "SHANGHAI_CGM",
        track_id: str = "track_a",
    ) -> Tuple[np.ndarray, List[ArtefactEvidenceRecord]]:
        """Screen observations using local neighborhood residuals.
        
        Returns:
            Tuple of:
                - residuals: Array of local residual magnitudes
                - evidence_records: Flagged candidates
        """
        n = len(values)
        residuals = np.full(n, np.nan, dtype=np.float64)
        records: List[ArtefactEvidenceRecord] = []

        if n < 5:
            return residuals, records

        dt_series = pd.Series(pd.to_datetime(timestamps))
        half_win = self.window_points // 2

        for i in range(n):
            start_idx = max(0, i - half_win)
            end_idx = min(n, i + half_win + 1)

            # Exclude current point i to assess out-of-sample local prediction
            neighbor_indices = [j for j in range(start_idx, end_idx) if j != i]
            if len(neighbor_indices) < 4:
                continue

            x_nbr = np.array([j - i for j in neighbor_indices], dtype=np.float64)
            y_nbr = values[neighbor_indices]

            # Fit robust degree-1 polynomial (Theil-Sen or linear fit)
            try:
                poly = np.polyfit(x_nbr, y_nbr, deg=1)
                expected_val = float(poly[1])  # Evaluated at offset 0 (point i)
            except Exception:
                expected_val = float(np.median(y_nbr))

            res = values[i] - expected_val
            residuals[i] = res

            abs_res = abs(res)
            denom = max(expected_val, 40.0)
            rel_res = abs_res / denom

            if abs_res >= self.max_residual and rel_res >= self.rel_ratio:
                t_curr = dt_series.iloc[i]
                confidence = min(1.0, (abs_res / self.max_residual) * 0.7)
                category = ArtefactCategory.CATEGORY_K_UNKNOWN_ANOMALY

                record = ArtefactEvidenceRecord(
                    record_id=f"RESIDUAL-{patient_key}-{i:06d}",
                    patient_key=patient_key,
                    dataset_id=dataset_id,
                    track_id=track_id,
                    start_timestamp=t_curr.isoformat(),
                    end_timestamp=t_curr.isoformat(),
                    artefact_category=category,
                    detection_method="RollingResidualDetector",
                    confidence_score=round(confidence, 4),
                    severity_magnitude=round(res, 2),
                    unit="mg/dL",
                    validation_status=ValidationStatus.UNVERIFIED_SUSPICION,
                    flag_reason=(
                        f"Local residual {res:+.1f} mg/dL exceeds threshold ({self.max_residual:.1f} mg/dL) "
                        f"relative to local neighborhood expected {expected_val:.1f} mg/dL"
                    ),
                    supporting_evidence={
                        "raw_value": float(values[i]),
                        "expected_local_value": float(expected_val),
                        "residual": float(res),
                        "relative_residual": float(rel_res),
                    },
                    requires_clinical_review=True,
                    is_true_extreme_protected=True,
                )
                records.append(record)

        return residuals, records
