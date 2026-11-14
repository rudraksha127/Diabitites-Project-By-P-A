"""Medication ledger subpackage for Objective 01."""

from typing import Optional
from sqlalchemy.orm import Session
from mind_dm.medications.service import MedicationLedgerService
from mind_dm.medications.schemas import PatientMedicationLedgerResponse


def get_patient_medication_ledger(
    db: Session,
    patient_id: str,
    include_quarantined: bool = False,
) -> PatientMedicationLedgerResponse:
    """Retrieve canonical 5-tier medication ledger for a patient."""
    service = MedicationLedgerService(db)
    return service.get_patient_ledger(patient_id, include_quarantined=include_quarantined)
