"""Objective 03 (Medication Response) service.

Purpose
-------
Compare a clinical metric before and after a *recorded* medication change, so a
clinician can see whether the trajectory moved, without the system implying that
the medication produced the movement.

Safety rules enforced here
--------------------------
1. Association only. The interpretation text is validated with the shared
   :func:`mind_dm.evaluation.explainability.assert_non_causal_language` gate.
2. Refuse to guess. If either window holds too few readings, the comparison is
   returned as not interpretable rather than as a point estimate.
3. Adherence and confounders are always surfaced as caveats, because medication
   response cannot be separated from intake and concurrent changes here.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import List, Optional, Sequence, Tuple

from mind_dm.evaluation.explainability import assert_non_causal_language
from mind_dm.objectives.objective_03_medication_response.schemas.response import (
    MedicationResponseComparison,
    ObservationWindow,
)

#: Readings required on each side before a comparison is reported.
MIN_OBSERVATIONS_PER_WINDOW: int = 5


class MedicationResponseService:
    """Builds observed before/after comparisons around a medication change."""

    @staticmethod
    def compare_windows(
        observations: Sequence[Tuple[datetime, float]],
        change_time: datetime,
        medication_name: str,
        patient_id: str = "unidentified",
        metric_name: str = "glucose",
        window_days: float = 30.0,
        min_observations_per_window: int = MIN_OBSERVATIONS_PER_WINDOW,
    ) -> MedicationResponseComparison:
        """Compare readings before and after ``change_time``.

        Args:
            observations: ``(timestamp, value)`` pairs for the metric of interest.
            change_time: Effective time of the recorded medication change.
            medication_name: Medication whose change is being examined.
            patient_id: Pseudonymous patient key used for reporting only.
            metric_name: Name of the compared metric, e.g. ``"glucose"``.
            window_days: Half-width of each window, in days.
            min_observations_per_window: Minimum readings on each side.

        Returns:
            A :class:`MedicationResponseComparison` describing the observed
            difference, or an explicitly non-interpretable result.

        Raises:
            ValueError: If ``window_days`` is not positive.
        """
        if window_days <= 0:
            raise ValueError("window_days must be positive to define comparison windows.")

        delta = timedelta(days=window_days)
        before_start = change_time - delta
        after_end = change_time + delta

        before_values = [
            value
            for timestamp, value in observations
            if before_start <= timestamp < change_time
        ]
        after_values = [
            value
            for timestamp, value in observations
            if change_time < timestamp <= after_end
        ]

        before = ObservationWindow(
            label="before",
            start=before_start,
            end=change_time,
            n_observations=len(before_values),
            mean_value=MedicationResponseService._mean(before_values),
        )
        after = ObservationWindow(
            label="after",
            start=change_time,
            end=after_end,
            n_observations=len(after_values),
            mean_value=MedicationResponseService._mean(after_values),
        )

        absolute_change: Optional[float] = None
        relative_change_pct: Optional[float] = None
        if before.mean_value is not None and after.mean_value is not None:
            absolute_change = round(after.mean_value - before.mean_value, 4)
            if before.mean_value != 0:
                relative_change_pct = round(
                    (absolute_change / before.mean_value) * 100.0, 2
                )

        is_interpretable = (
            before.n_observations >= min_observations_per_window
            and after.n_observations >= min_observations_per_window
        )

        interpretation = MedicationResponseService._interpretation(
            medication_name=medication_name,
            metric_name=metric_name,
            window_days=window_days,
            before=before,
            after=after,
            absolute_change=absolute_change,
            relative_change_pct=relative_change_pct,
            is_interpretable=is_interpretable,
            min_observations_per_window=min_observations_per_window,
        )
        assert_non_causal_language(interpretation)

        return MedicationResponseComparison(
            patient_id=patient_id,
            medication_name=medication_name,
            metric_name=metric_name,
            change_time=change_time,
            window_days=window_days,
            before=before,
            after=after,
            absolute_change=absolute_change,
            relative_change_pct=relative_change_pct,
            is_interpretable=is_interpretable,
            interpretation=interpretation,
            caveats=MedicationResponseService._caveats(is_interpretable),
        )

    @staticmethod
    def _mean(values: Sequence[float]) -> Optional[float]:
        if not values:
            return None
        return round(sum(values) / len(values), 4)

    @staticmethod
    def _interpretation(
        medication_name: str,
        metric_name: str,
        window_days: float,
        before: ObservationWindow,
        after: ObservationWindow,
        absolute_change: Optional[float],
        relative_change_pct: Optional[float],
        is_interpretable: bool,
        min_observations_per_window: int,
    ) -> str:
        if not is_interpretable:
            return (
                f"Not interpretable: {before.n_observations} {metric_name} reading(s) in the "
                f"{window_days:.0f}-day window before the recorded {medication_name} change and "
                f"{after.n_observations} after it, against a minimum of "
                f"{min_observations_per_window} per window."
            )

        direction = "lower" if (absolute_change or 0.0) < 0 else "higher"
        change_phrase = f"{abs(absolute_change):.2f}" if absolute_change is not None else "n/a"
        pct_phrase = (
            f" ({abs(relative_change_pct):.2f}% of the pre-change mean)"
            if relative_change_pct is not None
            else ""
        )
        return (
            f"Observed mean {metric_name} was {before.mean_value:.2f} before and "
            f"{after.mean_value:.2f} after the recorded {medication_name} change, "
            f"{change_phrase}{pct_phrase} {direction} across the "
            f"{window_days:.0f}-day windows. This is an observed association in the record, "
            "not evidence that the medication change is responsible for the difference."
        )

    @staticmethod
    def _caveats(is_interpretable: bool) -> List[str]:
        caveats = [
            "Comparison is observational: adherence, dose timing, diet, activity and "
            "concurrent medication changes are not controlled for.",
            "Windows use the recorded effective time; late or back-dated entries shift the "
            "comparison boundaries.",
        ]
        if not is_interpretable:
            caveats.append(
                "A point estimate is withheld until both windows hold enough readings."
            )
        return caveats


#: Shared instance mirroring the module-level singleton convention in the backend.
medication_response_service = MedicationResponseService()


__all__ = [
    "MIN_OBSERVATIONS_PER_WINDOW",
    "MedicationResponseService",
    "medication_response_service",
]
