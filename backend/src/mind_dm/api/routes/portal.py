"""MIND-DM Patient Contribution PWA & Data Governance REST Routes.

Statutory Notice & Acceptance Gates:
1. Patient Self-Reporting & Permitted Viewing:
   Enables manual vitals/SMBG logging, Tier 4 adherence capture, secure report upload,
   and DPDP Act 2023 consent preference management.
2. Approved Non-Diagnostic Language & Zero Autonomous Advice:
   Rejects causal terminology; displays no unreviewed diagnostic or treatment advice.
3. Strict ABAC & Multi-Tenant Boundary:
   ROLE_PATIENT_VIEWER is strictly restricted to their own patient profile.
"""

from __future__ import annotations

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status

from mind_dm.api.errors import ForbiddenException
from mind_dm.patient_portal.models import (
    DpdpConsentPreferences,
    PatientAdherenceLogCreate,
    PatientAdherenceLogResponse,
    PatientDocumentResponse,
    PatientDocumentUploadCreate,
    PatientPortalOverviewResponse,
    PatientVitalsReadingCreate,
    PatientVitalsReadingResponse,
    UpdateConsentRequest,
)
from mind_dm.patient_portal.service import patient_portal_service
from mind_dm.security.authorization import get_current_user
from mind_dm.security.models import UserRole, UserSecurityContext


router = APIRouter(prefix="/api/v1/portal", tags=["Patient Contribution PWA"])


def _resolve_target_patient_id(actor: UserSecurityContext, query_patient_id: Optional[str] = None) -> str:
    """Resolves target patient ID based on role and query parameters."""
    if actor.has_role(UserRole.ROLE_PATIENT_VIEWER):
        # Patient viewer is strictly pinned to own user/patient ID
        return actor.user_id
    if query_patient_id:
        return query_patient_id
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Missing patient_id parameter for staff portal request",
    )


@router.get("/overview", response_model=PatientPortalOverviewResponse, summary="Get Patient Portal Overview")
def get_portal_overview(
    patient_id: Optional[str] = Query(None, description="Patient UUID for staff view; omitted for patient viewers"),
    actor: UserSecurityContext = Depends(get_current_user),
) -> PatientPortalOverviewResponse:
    """Returns sub-second personal health overview for the responsive PWA."""
    target_id = _resolve_target_patient_id(actor, patient_id)
    try:
        return patient_portal_service.get_portal_overview(
            tenant_id=actor.tenant_id,
            patient_id=target_id,
            actor=actor,
        )
    except PermissionError as exc:
        raise ForbiddenException(detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.post("/vitals", response_model=PatientVitalsReadingResponse, summary="Record Self-Reported Vitals / SMBG")
def record_vitals_reading(
    req: PatientVitalsReadingCreate,
    actor: UserSecurityContext = Depends(get_current_user),
) -> PatientVitalsReadingResponse:
    """Submits a patient-reported vital sign or capillary blood glucose reading."""
    # Ensure patient viewer can only post to own record
    if actor.has_role(UserRole.ROLE_PATIENT_VIEWER) and req.patient_id != actor.user_id:
        raise ForbiddenException(detail="Patients may only contribute measurements to their own profile")

    try:
        return patient_portal_service.record_vitals_reading(req=req, actor=actor)
    except PermissionError as exc:
        raise ForbiddenException(detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.get("/vitals", response_model=List[PatientVitalsReadingResponse], summary="List Self-Reported Vitals")
def list_vitals_readings(
    patient_id: Optional[str] = Query(None, description="Target patient UUID"),
    limit: int = Query(50, ge=1, le=100),
    actor: UserSecurityContext = Depends(get_current_user),
) -> List[PatientVitalsReadingResponse]:
    """Lists recent self-reported vitals and SMBG entries."""
    target_id = _resolve_target_patient_id(actor, patient_id)
    try:
        return patient_portal_service.list_vitals_readings(
            tenant_id=actor.tenant_id,
            patient_id=target_id,
            actor=actor,
            limit=limit,
        )
    except PermissionError as exc:
        raise ForbiddenException(detail=str(exc))


@router.post("/medications/adherence", response_model=PatientAdherenceLogResponse, summary="Log Tier 4 Adherence")
def record_adherence_log(
    req: PatientAdherenceLogCreate,
    actor: UserSecurityContext = Depends(get_current_user),
) -> PatientAdherenceLogResponse:
    """Records a patient-reported medication intake event (Tier 4 evidence)."""
    if actor.has_role(UserRole.ROLE_PATIENT_VIEWER) and req.patient_id != actor.user_id:
        raise ForbiddenException(detail="Patients may only log medication adherence for their own profile")

    try:
        return patient_portal_service.record_adherence_log(req=req, actor=actor)
    except PermissionError as exc:
        raise ForbiddenException(detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.get("/medications/adherence", response_model=List[PatientAdherenceLogResponse], summary="List Adherence Logs")
def list_adherence_logs(
    patient_id: Optional[str] = Query(None, description="Target patient UUID"),
    limit: int = Query(50, ge=1, le=100),
    actor: UserSecurityContext = Depends(get_current_user),
) -> List[PatientAdherenceLogResponse]:
    """Lists historical self-reported adherence logs."""
    target_id = _resolve_target_patient_id(actor, patient_id)
    try:
        return patient_portal_service.list_adherence_logs(
            tenant_id=actor.tenant_id,
            patient_id=target_id,
            actor=actor,
            limit=limit,
        )
    except PermissionError as exc:
        raise ForbiddenException(detail=str(exc))


@router.post("/documents/upload", response_model=PatientDocumentResponse, summary="Upload Patient Diagnostic Document")
def upload_patient_document(
    req: PatientDocumentUploadCreate,
    actor: UserSecurityContext = Depends(get_current_user),
) -> PatientDocumentResponse:
    """Uploads a diagnostic lab report PDF or prescription image with SHA-256 verification."""
    if actor.has_role(UserRole.ROLE_PATIENT_VIEWER) and req.patient_id != actor.user_id:
        raise ForbiddenException(detail="Patients may only upload documents to their own profile")

    try:
        return patient_portal_service.upload_patient_document(req=req, actor=actor)
    except PermissionError as exc:
        raise ForbiddenException(detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.get("/documents", response_model=List[PatientDocumentResponse], summary="List Uploaded Documents")
def list_patient_documents(
    patient_id: Optional[str] = Query(None, description="Target patient UUID"),
    actor: UserSecurityContext = Depends(get_current_user),
) -> List[PatientDocumentResponse]:
    """Lists uploaded reports and current clinical review statuses."""
    target_id = _resolve_target_patient_id(actor, patient_id)
    try:
        return patient_portal_service.list_patient_documents(
            tenant_id=actor.tenant_id,
            patient_id=target_id,
            actor=actor,
        )
    except PermissionError as exc:
        raise ForbiddenException(detail=str(exc))


@router.get("/consent", response_model=DpdpConsentPreferences, summary="Get DPDP Consent Preferences")
def get_consent_preferences(
    patient_id: Optional[str] = Query(None, description="Target patient UUID"),
    actor: UserSecurityContext = Depends(get_current_user),
) -> DpdpConsentPreferences:
    """Retrieves patient DPDP Act 2023 granular consent preferences."""
    target_id = _resolve_target_patient_id(actor, patient_id)
    try:
        return patient_portal_service.get_consent_preferences(
            tenant_id=actor.tenant_id,
            patient_id=target_id,
            actor=actor,
        )
    except PermissionError as exc:
        raise ForbiddenException(detail=str(exc))


@router.post("/consent", response_model=DpdpConsentPreferences, summary="Update DPDP Consent Preferences")
def update_consent_preferences(
    req: UpdateConsentRequest,
    patient_id: Optional[str] = Query(None, description="Target patient UUID"),
    actor: UserSecurityContext = Depends(get_current_user),
) -> DpdpConsentPreferences:
    """Updates DPDP Act 2023 granular consent settings."""
    target_id = _resolve_target_patient_id(actor, patient_id)
    try:
        return patient_portal_service.update_consent_preferences(
            tenant_id=actor.tenant_id,
            patient_id=target_id,
            req=req,
            actor=actor,
        )
    except PermissionError as exc:
        raise ForbiddenException(detail=str(exc))
