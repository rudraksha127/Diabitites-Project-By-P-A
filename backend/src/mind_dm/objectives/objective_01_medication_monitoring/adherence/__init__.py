"""Adherence tracking subpackage for Objective 01."""

from typing import List

from mind_dm.medications.schemas import MedicationEventRead


def calculate_adherence_proxy(events: list[MedicationEventRead], window_days: int = 90) -> float:
    """Calculate proxy medication adherence proportion (Proportion of Days Covered)."""
    if not events or window_days <= 0:
        return 0.0
    active_days = len({e.effective_time.date() for e in events if e.effective_time})
    return min(1.0, active_days / float(window_days))
