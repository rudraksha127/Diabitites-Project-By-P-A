"""Ingestion subpackage for Objective 01 Medication Monitoring."""

from typing import Any, Dict, List
from mind_dm.medications.schemas import MedicationEventCreate


def parse_medication_events(events_raw: List[Dict[str, Any]]) -> List[MedicationEventCreate]:
    """Parse raw external medication records into structured MedicationEventCreate schemas."""
    return [MedicationEventCreate.model_validate(e) for e in events_raw]
