"""MIND-DM Patient Workspace, Encounters & Longitudinal Record Routes.

Implements patient registration, demographic search, deterministic duplicate candidate gating,
human-confirmed merge, auditable wrong-patient correction/unmerge, consultation encounters,
and longitudinal event timelines with 4-tier decoupled timestamps and source provenance.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field

from mind_dm.api.errors import AppException, NotFoundException, ValidationException
from mind_dm.core.logging import request_id_ctx
from mind_dm.registry.models import (
    DuplicateCandidateResponse,
    DuplicateStatus,
    EncounterCreate,
    EncounterResponse,
    MergeRequest,
    MergeResponse,
    PatientCreate,
    PatientResponse,
    PatientStatus,
    PatientTimelineResponse,
    ReassignEncounterRequest,
    ReassignEncounterResponse,
    UnmergeRequest,
    UnmergeResponse,
)
from mind_dm.registry.service import patient_registry_service
from mind_dm.security.audit import audit_ledger
from mind_dm.security.authorization import (
    assert_tenant_isolation,
    get_current_user,
    require_roles,
)
from mind_dm.security.models import UserRole, UserSecurityContext

router = APIRouter(prefix="/api/v1", tags=["Patients, Encounters & Longitudinal Timeline"])


class PatientRegisterResponse(BaseModel):
    """Registration response with created patient and any detected duplicate candidates."""
    patient: PatientResponse
    duplicate_warning: bool
    duplicate_candidates: List[DuplicateCandidateResponse] = []


class SignEncounterResponse(BaseModel):
    """Encounter signing confirmation."""
    encounter_id: str
    status: str = "SIGNED"
    signed_by: str
    timestamp: str
    audit_id: str


# ---------------------------------------------------------------------------
# Patient Registry & Demographics Endpoints
# ---------------------------------------------------------------------------

@router.get("/patients", response_model=List[PatientResponse], summary="List & Search Patients")
def list_patients(
    q: Optional[str] = Query(None, description="Search term for name, UHID, ABHA, or phone"),
    status: Optional[PatientStatus] = Query(None, description="Filter by status (ACTIVE/MERGED)"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: UserSecurityContext = Depends(
        require_roles(UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_CARE_COORDINATOR, UserRole.ROLE_CLINIC_ADMIN)
    ),
) -> List[PatientResponse]:
    """Search and list patients within the clinician's authenticated tenant organization."""
    return patient_registry_service.list_patients(
        tenant_id=user.tenant_id,
        query=q,
        status=status,
        limit=limit,
        offset=offset,
    )


@router.post("/patients", response_model=PatientRegisterResponse, status_code=status.HTTP_201_CREATED, summary="Register New Patient")
def register_patient(
    payload: PatientCreate,
    user: UserSecurityContext = Depends(
        require_roles(UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_CARE_COORDINATOR, UserRole.ROLE_CLINIC_ADMIN)
    ),
) -> PatientRegisterResponse:
    """Register a new patient and evaluate duplicate candidate criteria (BR-REG-003 / BR-REG-004).
    
    INVIOLABLE ACCEPTANCE GATE:
    No silent patient merge. When duplicate candidates are identified, candidate review records
    are generated, but the record is registered distinctly pending explicit human review.
    """
    req_id = request_id_ctx.get()
    patient, dupes = patient_registry_service.register_patient(
        tenant_id=user.tenant_id,
        payload=payload,
        actor=user,
        correlation_id=req_id,
    )
    return PatientRegisterResponse(
        patient=patient,
        duplicate_warning=len(dupes) > 0,
        duplicate_candidates=dupes,
    )


@router.get("/patients/duplicates/pending", response_model=List[DuplicateCandidateResponse], summary="List Pending Duplicate Candidates")
def list_pending_duplicates(
    user: UserSecurityContext = Depends(
        require_roles(UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_CLINIC_ADMIN)
    ),
) -> List[DuplicateCandidateResponse]:
    """Retrieve queue of duplicate candidate pairs flagged for clinical/administrative resolution."""
    return patient_registry_service.list_duplicate_candidates(
        tenant_id=user.tenant_id,
        status=DuplicateStatus.PENDING_REVIEW,
    )


@router.post("/patients/merge", response_model=MergeResponse, summary="Human-Confirmed Patient Merge")
def merge_patients(
    payload: MergeRequest,
    user: UserSecurityContext = Depends(
        require_roles(UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_CLINIC_ADMIN)
    ),
) -> MergeResponse:
    """Execute an explicit, auditable patient merge (BR-REG-005).
    
    INVIOLABLE ACCEPTANCE GATE:
    No silent patient merge. Merges require explicit clinical/administrative confirmation
    with an auditable justification reason. All historical records are linked to the target.
    """
    req_id = request_id_ctx.get()
    return patient_registry_service.merge_patients(
        tenant_id=user.tenant_id,
        req=payload,
        actor=user,
        correlation_id=req_id,
    )


@router.post("/patients/unmerge", response_model=UnmergeResponse, summary="Auditable Patient Unmerge / Correction")
def unmerge_patient(
    payload: UnmergeRequest,
    user: UserSecurityContext = Depends(
        require_roles(UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_CLINIC_ADMIN)
    ),
) -> UnmergeResponse:
    """Safely restore a merged patient to ACTIVE status (Wrong-Patient Record Correction).
    
    INVIOLABLE ACCEPTANCE GATE:
    Wrong-patient correction is auditable. Restores previous patient state and documents
    full clinical rationale in the tamper-evident audit ledger.
    """
    req_id = request_id_ctx.get()
    return patient_registry_service.unmerge_patient(
        tenant_id=user.tenant_id,
        req=payload,
        actor=user,
        correlation_id=req_id,
    )


@router.get("/patients/{patient_id}", response_model=PatientResponse, summary="Get Patient Profile")
def get_patient(
    patient_id: str,
    user: UserSecurityContext = Depends(
        require_roles(UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_CARE_COORDINATOR, UserRole.ROLE_CLINIC_ADMIN)
    ),
) -> PatientResponse:
    """Retrieve patient record ensuring tenant boundary isolation (POL-PAT-02 / Anti-IDOR)."""
    # Check if patient exists in any tenant to enforce proper 403 vs 404
    patient = None
    target_tenant_id = None
    with patient_registry_service._lock:
        for t_id, pts in patient_registry_service._patients.items():
            if patient_id in pts:
                patient = pts[patient_id]
                target_tenant_id = t_id
                break

    if not patient or not target_tenant_id:
        raise NotFoundException(detail=f"Patient with ID {patient_id} not found.")

    # Invariant: Strict server-side cross-tenant perimeter check (DENY-03 / Anti-IDOR)
    assert_tenant_isolation(target_tenant_id, user)

    req_id = request_id_ctx.get()
    audit_ledger.record_event(
        tenant_id=user.tenant_id,
        user_id=user.user_id,
        action="PATIENT_ACCESSED",
        resource_type="Patient",
        resource_id=patient_id,
        details={"uhid": patient.get("uhid")},
        correlation_id=req_id,
    )

    return PatientResponse(**patient)


# ---------------------------------------------------------------------------
# Longitudinal Event Timeline Endpoints
# ---------------------------------------------------------------------------

@router.get("/patients/{patient_id}/timeline", response_model=PatientTimelineResponse, summary="Get Longitudinal Timeline")
def get_patient_timeline(
    patient_id: str,
    user: UserSecurityContext = Depends(
        require_roles(UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_CARE_COORDINATOR)
    ),
) -> PatientTimelineResponse:
    """Retrieve patient's longitudinal timeline with 4-tier timestamps and source provenance.
    
    INVIOLABLE ACCEPTANCE GATE:
    Every timeline row strictly shows certified source lab provenance, original raw vs canonical
    values, 4-tier decoupled timestamps, and freshness context.
    """
    # Verify tenant isolation first
    target_tenant = None
    with patient_registry_service._lock:
        for t_id, pts in patient_registry_service._patients.items():
            if patient_id in pts:
                target_tenant = t_id
                break

    if not target_tenant:
        raise NotFoundException(detail=f"Patient with ID {patient_id} not found.")

    assert_tenant_isolation(target_tenant, user)

    req_id = request_id_ctx.get()
    return patient_registry_service.get_patient_timeline(
        tenant_id=user.tenant_id,
        patient_id=patient_id,
        actor=user,
        correlation_id=req_id,
    )


# ---------------------------------------------------------------------------
# Consultation Encounters & Wrong-Patient Correction
# ---------------------------------------------------------------------------

@router.get("/patients/{patient_id}/encounters", response_model=List[EncounterResponse], summary="List Patient Encounters")
def list_encounters(
    patient_id: str,
    user: UserSecurityContext = Depends(
        require_roles(UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_CARE_COORDINATOR)
    ),
) -> List[EncounterResponse]:
    """List consultation encounters for a patient."""
    target_tenant = None
    with patient_registry_service._lock:
        for t_id, pts in patient_registry_service._patients.items():
            if patient_id in pts:
                target_tenant = t_id
                break

    if not target_tenant:
        raise NotFoundException(detail=f"Patient with ID {patient_id} not found.")

    assert_tenant_isolation(target_tenant, user)
    return patient_registry_service.list_encounters(tenant_id=user.tenant_id, patient_id=patient_id)


@router.post("/patients/{patient_id}/encounters", response_model=EncounterResponse, status_code=status.HTTP_201_CREATED, summary="Create Consultation Encounter")
def create_encounter(
    patient_id: str,
    payload: EncounterCreate,
    user: UserSecurityContext = Depends(
        require_roles(UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_CARE_COORDINATOR)
    ),
) -> EncounterResponse:
    """Document a consultation encounter for a patient."""
    target_tenant = None
    with patient_registry_service._lock:
        for t_id, pts in patient_registry_service._patients.items():
            if patient_id in pts:
                target_tenant = t_id
                break

    if not target_tenant:
        raise NotFoundException(detail=f"Patient with ID {patient_id} not found.")

    assert_tenant_isolation(target_tenant, user)
    req_id = request_id_ctx.get()
    return patient_registry_service.create_encounter(
        tenant_id=user.tenant_id,
        patient_id=patient_id,
        payload=payload,
        actor=user,
        correlation_id=req_id,
    )


@router.post("/encounters/{encounter_id}/reassign", response_model=ReassignEncounterResponse, summary="Reassign Encounter (Wrong-Patient Correction)")
def reassign_encounter(
    encounter_id: str,
    payload: ReassignEncounterRequest,
    user: UserSecurityContext = Depends(
        require_roles(UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_CLINIC_ADMIN)
    ),
) -> ReassignEncounterResponse:
    """Transfer an encounter mistakenly assigned to the wrong patient.
    
    INVIOLABLE ACCEPTANCE GATE:
    Wrong-patient correction is auditable. Records the transfer and justification in the audit ledger.
    """
    req_id = request_id_ctx.get()
    return patient_registry_service.reassign_encounter(
        tenant_id=user.tenant_id,
        encounter_id=encounter_id,
        req=payload,
        actor=user,
        correlation_id=req_id,
    )


@router.post("/encounters/{encounter_id}/sign", response_model=SignEncounterResponse, summary="Sign Encounter Note")
def sign_encounter(
    encounter_id: str,
    user: UserSecurityContext = Depends(require_roles(UserRole.ROLE_CLINICIAN_RMP)),
) -> SignEncounterResponse:
    """Sign and finalize consultation encounter note (POL-CLN-01 / Invariant: RMP Only).
    
    INVIOLABLE INVARIANT:
    Clinical encounter notes signed by an RMP are immutable under NMC 2023 regulations (DENY-02).
    """
    target_tenant = None
    encounter = None
    with patient_registry_service._lock:
        for t_id, encs in patient_registry_service._encounters.items():
            if encounter_id in encs:
                encounter = encs[encounter_id]
                target_tenant = t_id
                break

    if not encounter or not target_tenant:
        raise NotFoundException(detail=f"Encounter with ID {encounter_id} not found.")

    # Cross-tenant IDOR guard
    assert_tenant_isolation(target_tenant, user)

    # Invariant: Immutable signed encounter notes (POL-07 / DENY-02)
    if encounter.get("is_signed"):
        raise AppException(
            status_code=status.HTTP_409_CONFLICT,
            error_code="ERR-CLN-SIGNED-IMMUTABLE",
            title="Encounter Already Finalized",
            detail="Signed clinical encounters are immutable under NMC 2023 regulations (DENY-02).",
        )

    encounter["is_signed"] = True
    encounter["signed_by"] = user.user_id
    encounter["signed_at"] = encounter.get("signed_at") or "2026-11-07T12:00:00Z"

    req_id = request_id_ctx.get()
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
