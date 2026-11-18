"""Longitudinal tracking subpackage for Objective 01."""

from datetime import datetime
from typing import Dict, List, Tuple

from mind_dm.medications.schemas import MedicationEventRead


def detect_regimen_transitions(events: list[MedicationEventRead]) -> list[dict[str, str]]:
    """Detect changes in medication regimen over time."""
    sorted_events = sorted([e for e in events if e.effective_time], key=lambda x: x.effective_time)
    transitions: list[dict[str, str]] = []
    seen_drugs = set()
    for e in sorted_events:
        if e.canonical_drug_name not in seen_drugs:
            seen_drugs.add(e.canonical_drug_name)
            transitions.append({
                "drug": e.canonical_drug_name,
                "first_seen": e.effective_time.isoformat(),
                "event_type": "INITIATION"
            })
    return transitions
