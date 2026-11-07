"""MIND-DM Patient Workspace & Clinical Routes.

Implements patient retrieval and encounter signing with server-side authorization,
tenant isolation assertions (anti-IDOR), and audit logging.
"""

from __future__ import annotations

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field

from mind_dm.api.errors import AppException, NotFoundException
from mind_dm.core.logging import request_id_ctx
from mind_dm.security.audit import audit_ledger
from mind_dm.security.authorization import (
    assert_tenant_isolation,
    get_current_user,
    require_roles,
)
from mind_dm.security.models import UserRole, UserSecurityContext

router = APIRouter(prefix="/api/v1", tags=["Patients & Encounters"])


# Mock Patient and Encounter Storage
DEMO_PATIENTS: Dict[str, Dict[str, Any]] = {
    "pat-mum-001": {
        "id": "pat-mum-001",
        "uhid": "MUM-2024-8921",
        "name": "Ramesh V. Patel",
        "age": 58,
        "gender": "M",
        "tenant_id": "tenant-apollo-mumbai",
        "primary_diabetologist": "Dr. Rajesh Sharma, MD",
    },
    "pat-blr-001": {
        "id": "pat-blr-001",
        "uhid": "BLR-2024-4102",
        "name": "Kavita R. Rao",
        "age": 52,
        "gender": "F",
        "tenant_id": "tenant-manipal-bengaluru",
        "primary_diabetologist": "Dr. Sunita Rao, DNB",
    },
}

DEMO_ENCOUNTERS: Dict[str, Dict[str, Any]] = {
    "enc-mum-001": {
        "id": "enc-mum-001",
        "patient_id": "pat-mum-001",
        "tenant_id": "tenant-apollo-mumbai",
        "encounter_date": "2024-10-14",
        "is_signed": False,
        "impression": "Type 2 Diabetes, uncontrolled (HbA1c 8.4%). Adherence to Metformin verified.",
    },
    "enc-mum-signed": {
        "id": "enc-mum-signed",
        "patient_id": "pat-mum-001",
        "tenant_id": "tenant-apollo-mumbai",
        "encounter_date": "2024-06-10",
        "is_signed": True,
        "signed_by": "usr-rmp-001",
        "impression": "Stable outpatient follow-up. Add SGLT2i inhibitor.",
    },
}


class PatientDto(BaseModel):
    """Patient summary DTO."""
    id: str
    uhid: str
    name: str
    age: int
    gender: str
    tenant_id: str
    primary_diabetologist: str


class SignEncounterResponse(BaseModel):
    """Encounter signing confirmation."""
    encounter_id: str
    status: str = "SIGNED"
    signed_by: str
    timestamp: str
    audit_id: str


@router.get("/patients/{patient_id}", response_model=PatientDto, summary="Get Patient Profile")
def get_patient(
    patient_id: str,
    user: UserSecurityContext = Depends(
        require_roles(UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_CARE_COORDINATOR)
    ),
) -> PatientDto:
    """Retrieve patient record ensuring tenant isolation (POL-PAT-02)."""
    req_id = request_id_ctx.get()
    patient = DEMO_PATIENTS.get(patient_id)
    if not patient:
        raise NotFoundException(detail=f"Patient with ID {patient_id} not found.")

    # Invariant: Strict server-side cross-tenant perimeter check (DENY-03 / Anti-IDOR)
    assert_tenant_isolation(patient["tenant_id"], user)

    audit_ledger.record_event(
        tenant_id=user.tenant_id,
        user_id=user.user_id,
        action="PATIENT_ACCESSED",
        resource_type="Patient",
        resource_id=patient_id,
        details={"uhid": patient["uhid"]},
        correlation_id=req_id,
    )

    return PatientDto(**patient)


@router.post("/encounters/{encounter_id}/sign", response_model=SignEncounterResponse, summary="Sign Encounter Note")
def sign_encounter(
    encounter_id: str,
    user: UserSecurityContext = Depends(require_roles(UserRole.ROLE_CLINICIAN_RMP)),
) -> SignEncounterResponse:
    """Sign and finalize consultation encounter note (POL-CLN-01 / Invariant: RMP Only)."""
    req_id = request_id_ctx.get()
    encounter = DEMO_ENCOUNTERS.get(encounter_id)
    if not encounter:
        raise NotFoundException(detail=f"Encounter with ID {encounter_id} not found.")

    # Cross-tenant IDOR guard
    assert_tenant_isolation(encounter["tenant_id"], user)

    # Invariant: Immutable signed encounter notes (POL-07 / DENY-02)
    if encounter["is_signed"]:
        raise AppException(
            status_code=status.HTTP_409_CONFLICT,
            error_code="ERR-CLN-SIGNED-IMMUTABLE",
            title="Encounter Already Finalized",
            detail="Signed clinical encounters are immutable under NMC 2023 regulations (DENY-02).",
        )

    encounter["is_signed"] = True
    encounter["signed_by"] = user.user_id

    audit_entry = audit_ledger.record_event(
        tenant_id=user.tenant_id,
        user_id=user.user_id,
        action="ENCOUNTER_SIGNED",
        resource_type="Encounter",
        resource_id=encounter_id,
        details={"patient_id": encounter["patient_id"], "signer": user.user_id},
        correlation_id=req_id,
    )

    return SignEncounterResponse(
        encounter_id=encounter_id,
        signed_by=user.user_id,
        timestamp=audit_entry.timestamp,
        audit_id=audit_entry.entry_id,
    )
