"""MIND-DM Medication Event Ledger and Imports API Routes.

Exposes endpoints for viewing patient medication ledgers, recording individual
events adhering to the 8-class evidence taxonomy and 5-tier semantic hierarchy,
controlled batch CSV import preview, idempotent execution, template download,
and quarantine record reconciliation.

Statutory Notice:
Non-Device Clinical Decision Support certified under US FDA 520(o) and CDSCO MDR 2017.
Endpoints enforce is_diagnostic: false and server-side RBAC/tenant isolation.
"""

from __future__ import annotations

import base64
from typing import List, Optional
from fastapi import APIRouter, Depends, Header, Query, Response, status
from fastapi.responses import PlainTextResponse

from mind_dm.api.errors import ForbiddenException, NotFoundException, ValidationException
from mind_dm.core.logging import logger, request_id_ctx
from mind_dm.medications.models import (
    FieldMappingConfig,
    ImportExecuteRequest,
    ImportJobResponse,
    ImportPreviewResponse,
    MedicationEventCreate,
    MedicationEventResponse,
    PatientMedicationLedgerResponse,
    QuarantinedRecordResponse,
    ReconcileQuarantineRequest,
)
from mind_dm.medications.service import medication_ledger_service
from mind_dm.security.authorization import (
    assert_tenant_isolation,
    get_current_user,
    require_roles,
)
from mind_dm.security.models import UserRole, UserSecurityContext

router = APIRouter(prefix="/api/v1", tags=["Medications & Import Ledger"])


@router.get(
    "/patients/{patient_id}/medications",
    response_model=PatientMedicationLedgerResponse,
    summary="Get Patient Longitudinal Medication Ledger",
)
def get_patient_medication_ledger(
    patient_id: str,
    active_only: bool = Query(False, description="Filter only currently active medication regimens"),
    current_user: UserSecurityContext = Depends(get_current_user),
) -> PatientMedicationLedgerResponse:
    """Retrieve full chronological medication history for a patient."""
    return medication_ledger_service.get_patient_medications(
        tenant_id=current_user.tenant_id,
        patient_id=patient_id,
        active_only=active_only,
    )


@router.post(
    "/patients/{patient_id}/medications",
    response_model=MedicationEventResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Record Medication Event",
)
def record_medication_event(
    patient_id: str,
    event_payload: MedicationEventCreate,
    current_user: UserSecurityContext = Depends(
        require_roles(
            UserRole.ROLE_CLINICIAN_RMP,
            UserRole.ROLE_CLINIC_ADMIN,
            UserRole.ROLE_CARE_COORDINATOR,
        )
    ),
) -> MedicationEventResponse:
    """Record an individual clinical medication event into patient ledger."""
    if event_payload.patient_id != patient_id:
        raise ValidationException(
            detail=f"Route patient_id '{patient_id}' does not match body patient_id '{event_payload.patient_id}'"
        )

    req_id = request_id_ctx.get()
    return medication_ledger_service.record_medication_event(
        tenant_id=current_user.tenant_id,
        event_data=event_payload,
        operator_user_id=current_user.user_id,
        correlation_id=req_id,
    )


class PreviewRequest(MedicationEventCreate.__base__):  # BaseModel
    pass


class CsvPreviewPayload(MedicationEventCreate.__base__):
    csv_text: Optional[str] = None
    file_content_base64: Optional[str] = None
    filename: str = "medication_import.csv"
    field_mapping: Optional[FieldMappingConfig] = None


@router.post(
    "/medications/import/preview",
    response_model=ImportPreviewResponse,
    summary="Preview Batch Medication CSV Import",
)
def preview_medication_import(
    payload: CsvPreviewPayload,
    current_user: UserSecurityContext = Depends(
        require_roles(
            UserRole.ROLE_CLINICIAN_RMP,
            UserRole.ROLE_CLINIC_ADMIN,
            UserRole.ROLE_CARE_COORDINATOR,
        )
    ),
) -> ImportPreviewResponse:
    """Analyze CSV file headers and rows to provide validation counts, proposed mapping, and quarantine preview."""
    csv_content = payload.csv_text
    if not csv_content and payload.file_content_base64:
        try:
            csv_content = base64.b64decode(payload.file_content_base64).decode("utf-8")
        except Exception as exc:
            raise ValidationException(detail=f"Invalid base64 payload: {str(exc)}")

    if not csv_content:
        raise ValidationException(detail="Either 'csv_text' or 'file_content_base64' must be provided")

    return medication_ledger_service.preview_import_csv(
        tenant_id=current_user.tenant_id,
        csv_content=csv_content,
        filename=payload.filename,
        custom_mapping=payload.field_mapping,
    )


@router.post(
    "/medications/import/execute",
    response_model=ImportJobResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Execute Batch Medication CSV Import",
)
def execute_medication_import(
    payload: ImportExecuteRequest,
    current_user: UserSecurityContext = Depends(
        require_roles(
            UserRole.ROLE_CLINICIAN_RMP,
            UserRole.ROLE_CLINIC_ADMIN,
            UserRole.ROLE_CARE_COORDINATOR,
        )
    ),
) -> ImportJobResponse:
    """Execute batch import with idempotent deduplication and zero-silent-drop quarantine."""
    csv_content = payload.csv_text
    if not csv_content and payload.file_content_base64:
        try:
            csv_content = base64.b64decode(payload.file_content_base64).decode("utf-8")
        except Exception as exc:
            raise ValidationException(detail=f"Invalid base64 payload: {str(exc)}")

    if not csv_content:
        raise ValidationException(detail="Either 'csv_text' or 'file_content_base64' must be provided")

    req_id = request_id_ctx.get()
    return medication_ledger_service.execute_import_csv(
        tenant_id=current_user.tenant_id,
        csv_content=csv_content,
        filename=payload.filename,
        operator_user_id=current_user.user_id,
        idempotency_key=payload.idempotency_key,
        field_mapping=payload.field_mapping,
        correlation_id=req_id,
    )


@router.get(
    "/medications/import/jobs",
    response_model=List[ImportJobResponse],
    summary="List Batch Import Jobs",
)
def list_import_jobs(
    current_user: UserSecurityContext = Depends(get_current_user),
) -> List[ImportJobResponse]:
    """List all medication import batches executed for tenant."""
    return medication_ledger_service.list_import_jobs(tenant_id=current_user.tenant_id)


@router.get(
    "/medications/import/jobs/{job_id}",
    response_model=ImportJobResponse,
    summary="Get Batch Import Job Details",
)
def get_import_job_details(
    job_id: str,
    current_user: UserSecurityContext = Depends(get_current_user),
) -> ImportJobResponse:
    """Retrieve full batch import metrics including quarantined error rows."""
    job = medication_ledger_service.get_import_job(tenant_id=current_user.tenant_id, job_id=job_id)
    if not job:
        raise NotFoundException(detail=f"Import job '{job_id}' not found")
    return job


@router.get(
    "/medications/template",
    response_class=PlainTextResponse,
    summary="Download Standard Medication Import CSV Template",
)
def download_medication_template() -> PlainTextResponse:
    """Return standard CSV schema template with column instructions and sample rows."""
    content = (
        "patient_id,medication_name,brand_name,event_type,effective_date,dose,dose_unit,frequency,route,source_system\n"
        "PAT-001,Metformin,Glycomet,PRESCRIPTION_ORDER,2026-01-15T09:30:00Z,500,mg,BID,ORAL,OUTPATIENT_EHR\n"
        "PAT-001,Glimepiride,Amaryl,REGIMEN_START,2026-01-15T09:30:00Z,1,mg,QD,ORAL,OUTPATIENT_EHR\n"
        "PAT-001,Metformin,Glycomet,DISPENSING,2026-01-15T11:00:00Z,500,mg,BID,ORAL,COMMUNITY_PHARMACY\n"
        "PAT-001,Metformin,Glycomet,SELF_REPORT,2026-02-01T20:00:00Z,500,mg,BID,ORAL,PATIENT_PORTAL\n"
    )
    return PlainTextResponse(
        content=content,
        headers={
            "Content-Disposition": 'attachment; filename="mind_dm_medication_import_template.csv"',
            "Content-Type": "text/csv; charset=utf-8",
        },
    )


@router.post(
    "/medications/quarantine/{quarantine_id}/reconcile",
    response_model=QuarantinedRecordResponse,
    summary="Reconcile or Dismiss Quarantined Medication Record",
)
def reconcile_quarantined_record(
    quarantine_id: str,
    payload: ReconcileQuarantineRequest,
    current_user: UserSecurityContext = Depends(
        require_roles(UserRole.ROLE_CLINICIAN_RMP, UserRole.ROLE_CLINIC_ADMIN)
    ),
) -> QuarantinedRecordResponse:
    """Reconcile a quarantined import row by correcting invalid fields or dismissing."""
    req_id = request_id_ctx.get()
    try:
        return medication_ledger_service.reconcile_quarantine_record(
            tenant_id=current_user.tenant_id,
            quarantine_id=quarantine_id,
            action=payload.action,
            operator_user_id=current_user.user_id,
            resolution_note=payload.resolution_note,
            corrected_event=payload.corrected_data,
            correlation_id=req_id,
        )
    except ValueError as exc:
        raise ValidationException(detail=str(exc))
