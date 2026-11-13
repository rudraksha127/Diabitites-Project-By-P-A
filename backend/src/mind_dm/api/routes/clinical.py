"""MIND-DM Clinician Dashboard, Outpatient Review Queue & Non-Device CDS Routes.

Statutory Invariants & Acceptance Gates:
1. Non-Device CDS (US FDA 520(o) | CDSCO Medical Device Rules 2017):
   Permanent non-diagnostic disclaimers and assertions on all payloads.
   Treating Registered Medical Practitioners (RMPs) retain total clinical authority.
2. Approved Non-Diagnostic Language:
   Rejects causal terms ('caused', 'due to', 'leads to') in favor of correlational phrasing.
3. Role Access Enforcement:
   - Queue viewing & 30s Pre-Visit Summary: RMP, Care Coordinator, Clinic Admin.
   - CDS Evaluation & Warning Acknowledgment: ROLE_CLINICIAN_RMP ONLY (403 for other roles).
"""

from __future__ import annotations

from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field

from mind_dm.clinical.models import (
    CdsAcknowledgeRequest,
    CdsAcknowledgeResponse,
    CdsEvaluateRequest,
    CdsEvaluateResponse,
    ClinicalReviewExportReport,
    ClinicalReviewRecord,
    ClinicalReviewResponse,
    PreVisitSummary,
    QueueItem,
    QueueItemStatus,
    RecordReviewDispositionRequest,
    ReviewQueueResponse,
)
from mind_dm.clinical.service import clinician_dashboard_service
from mind_dm.core.logging import request_id_ctx
from mind_dm.security.authorization import (
    get_current_user,
    require_roles,
)
from mind_dm.security.models import UserRole, UserSecurityContext

router = APIRouter(prefix="/api/v1", tags=["Clinician Dashboard & Review Queue"])


@router.get("/dashboard/queue", response_model=ReviewQueueResponse, summary="Get Outpatient Review Queue")
def get_dashboard_review_queue(
    priority: Optional[str] = Query(None, description="Filter by priority (HIGH_PRIORITY_REVIEW, etc.)"),
    freshness: Optional[str] = Query(None, description="Filter by freshness category"),
    status: Optional[str] = Query(None, description="Filter by queue item status"),
    search: Optional[str] = Query(None, description="Filter by patient name, UHID, or phone"),
    user: UserSecurityContext = Depends(
        require_roles(
            UserRole.ROLE_CLINICIAN_RMP,
            UserRole.ROLE_CARE_COORDINATOR,
            UserRole.ROLE_CLINIC_ADMIN,
        )
    ),
) -> ReviewQueueResponse:
    """Retrieve today's outpatient review queue prioritized by non-device CDS triage."""
    return clinician_dashboard_service.get_review_queue(
        tenant_id=user.tenant_id,
        priority_filter=priority,
        freshness_filter=freshness,
        status_filter=status,
        search_query=search,
    )


@router.get("/patients/{patient_id}/pre-visit-summary", response_model=PreVisitSummary, summary="30-Second Pre-Consultation Summary")
def get_pre_visit_summary(
    patient_id: str,
    user: UserSecurityContext = Depends(
        require_roles(
            UserRole.ROLE_CLINICIAN_RMP,
            UserRole.ROLE_CARE_COORDINATOR,
            UserRole.ROLE_CLINIC_ADMIN,
        )
    ),
) -> PreVisitSummary:
    """Assemble 30-second glanceable pre-consultation summary with trajectory, CDS disposition, and 5-tier medications."""
    req_id = request_id_ctx.get()
    return clinician_dashboard_service.get_pre_visit_summary(
        tenant_id=user.tenant_id,
        patient_id=patient_id,
        actor=user,
        correlation_id=req_id,
    )


@router.post("/cds/evaluate", response_model=CdsEvaluateResponse, summary="Evaluate Non-Device CDS Trajectory (POL-CDS-01)")
def evaluate_cds(
    payload: CdsEvaluateRequest,
    user: UserSecurityContext = Depends(require_roles(UserRole.ROLE_CLINICIAN_RMP)),
) -> CdsEvaluateResponse:
    """Execute formal non-device CDS risk and sufficiency evaluation.
    
    INVIOLABLE ACCEPTANCE GATE:
    ROLE_CLINICIAN_RMP ONLY. Only licensed medical practitioners can trigger algorithmic decision support.
    """
    req_id = request_id_ctx.get()
    return clinician_dashboard_service.evaluate_cds(
        tenant_id=user.tenant_id,
        patient_id=payload.patient_id,
        actor=user,
        correlation_id=req_id,
    )


@router.post("/cds/warnings/{warning_id}/ack", response_model=CdsAcknowledgeResponse, summary="Acknowledge CDS Warning (POL-CDS-02)")
def acknowledge_cds_warning(
    warning_id: str,
    payload: CdsAcknowledgeRequest,
    user: UserSecurityContext = Depends(require_roles(UserRole.ROLE_CLINICIAN_RMP)),
) -> CdsAcknowledgeResponse:
    """Acknowledge or Override a Non-Device CDS Warning Card.
    
    INVIOLABLE ACCEPTANCE GATE:
    ROLE_CLINICIAN_RMP ONLY. Overriding requires explicit clinical rationale.
    """
    req_id = request_id_ctx.get()
    return clinician_dashboard_service.acknowledge_warning(
        tenant_id=user.tenant_id,
        warning_id=warning_id,
        req=payload,
        actor=user,
        correlation_id=req_id,
    )


class QueueStatusUpdateRequest(BaseModel):
    queue_status: QueueItemStatus


@router.post("/dashboard/queue/{queue_id}/status", response_model=QueueItem, summary="Update Queue Consultation Status")
def update_queue_status(
    queue_id: str,
    payload: QueueStatusUpdateRequest,
    user: UserSecurityContext = Depends(
        require_roles(UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_CARE_COORDINATOR)
    ),
) -> QueueItem:
    """Update patient workflow status in today's clinic queue."""
    return clinician_dashboard_service.update_queue_status(
        tenant_id=user.tenant_id,
        queue_id=queue_id,
        new_status=payload.queue_status,
        actor=user,
    )


# ---------------------------------------------------------------------------
# Clinical Review, Followup & Audit Routes (V2-P41)
# ---------------------------------------------------------------------------

@router.post(
    "/clinical/reviews/disposition",
    response_model=ClinicalReviewResponse,
    summary="Record Clinical Review Disposition (V2-P41)",
)
def record_clinical_review_disposition(
    payload: RecordReviewDispositionRequest,
    user: UserSecurityContext = Depends(require_roles(UserRole.ROLE_CLINICIAN_RMP)),
) -> ClinicalReviewResponse:
    """Record formal clinician review disposition, impression notes, and follow-up plan.
    
    INVIOLABLE ACCEPTANCE GATE:
    ROLE_CLINICIAN_RMP ONLY. Only licensed medical practitioners can perform clinical dispositions.
    No automated treatment action is ever taken.
    """
    req_id = request_id_ctx.get()
    record = clinician_dashboard_service.record_clinical_disposition(
        actor=user,
        req=payload,
        correlation_id=req_id,
    )
    return ClinicalReviewResponse(
        review=record,
        is_diagnostic=False,
    )


@router.get(
    "/clinical/reviews/{review_id}",
    response_model=ClinicalReviewResponse,
    summary="Get Clinical Review Record",
)
def get_clinical_review(
    review_id: str,
    user: UserSecurityContext = Depends(
        require_roles(
            UserRole.ROLE_CLINICIAN_RMP,
            UserRole.ROLE_CARE_COORDINATOR,
            UserRole.ROLE_CLINIC_ADMIN,
        )
    ),
) -> ClinicalReviewResponse:
    """Retrieve an audited clinical review record with model vs human separation."""
    record = clinician_dashboard_service.get_clinical_review(
        review_id=review_id,
        actor=user,
    )
    return ClinicalReviewResponse(
        review=record,
        is_diagnostic=False,
    )


@router.get(
    "/patients/{patient_id}/clinical-reviews",
    response_model=List[ClinicalReviewRecord],
    summary="List Patient Clinical Reviews",
)
def list_patient_clinical_reviews(
    patient_id: str,
    user: UserSecurityContext = Depends(
        require_roles(
            UserRole.ROLE_CLINICIAN_RMP,
            UserRole.ROLE_CARE_COORDINATOR,
            UserRole.ROLE_CLINIC_ADMIN,
        )
    ),
) -> List[ClinicalReviewRecord]:
    """List historical audited clinical review records for a patient in reverse chronological order."""
    return clinician_dashboard_service.list_patient_clinical_reviews(
        patient_id=patient_id,
        actor=user,
    )


@router.get(
    "/clinical/reviews/{review_id}/export",
    response_model=ClinicalReviewExportReport,
    summary="Export Clinical Review Consultation Report",
)
def export_clinical_review_report(
    review_id: str,
    user: UserSecurityContext = Depends(
        require_roles(
            UserRole.ROLE_CLINICIAN_RMP,
            UserRole.ROLE_CLINIC_ADMIN,
        )
    ),
) -> ClinicalReviewExportReport:
    """Export formatted clinical consultation report with RMP signoff certification."""
    return clinician_dashboard_service.export_clinical_review_report(
        review_id=review_id,
        actor=user,
    )

