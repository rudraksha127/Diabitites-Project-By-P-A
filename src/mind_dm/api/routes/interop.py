"""MIND-DM FHIR R4 & ABDM Interoperability REST API Routes (V2-P44).

Statutory Notice & Acceptance Gates:
1. Statutory Acceptance Gate (INV-ABDM-CERT):
   - Never claim official ABDM certification from mapping-only tests.
   - Declares MAPPING_AND_CONFORMANCE_READY standing.
2. NRCeS NDHM Implementation Guide Conformance:
   - Exports Patient, Observation, MedicationStatement, Provenance, and Document Bundle.
3. 5-Tier Medication Semantic Preservation:
   - Carries is_inferred_ingestion = False in custom FHIR extensions.
4. Non-Device CDS:
   - All responses maintain non-diagnostic watermarks and non-causal language.
"""

from __future__ import annotations

from typing import Dict, Any
from fastapi import APIRouter, Depends, Path, status

from mind_dm.interop.adapter import abdm_fhir_adapter_service
from mind_dm.interop.models import (
    AbdmStatusResponse,
    AbhaVerificationRequest,
    AbhaVerificationResponse,
    FhirBundle,
    FhirPatient,
    FhirValidationRequest,
    FhirValidationResponse,
    HipDiscoveryRequest,
    HipDiscoveryResponse,
)
from mind_dm.security.authorization import get_current_user
from mind_dm.security.models import UserSecurityContext

router = APIRouter(prefix="/api/v1/interop", tags=["FHIR R4 & ABDM Interoperability"])


@router.get(
    "/abdm/status",
    response_model=AbdmStatusResponse,
    summary="Get ABDM Milestone Status & Statutory Disclaimer",
    status_code=status.HTTP_200_OK,
)
def get_abdm_status(
    actor: UserSecurityContext = Depends(get_current_user),
) -> AbdmStatusResponse:
    """Retrieve ABDM milestone status (M1-M3) and explicit non-certification disclaimer."""
    return abdm_fhir_adapter_service.get_abdm_status()


@router.get(
    "/fhir/patient/{patient_id}",
    response_model=FhirPatient,
    summary="Export Patient as NRCeS FHIR R4 Patient Resource",
    status_code=status.HTTP_200_OK,
)
def export_fhir_patient(
    patient_id: str = Path(..., description="MIND-DM Patient identifier"),
    actor: UserSecurityContext = Depends(get_current_user),
) -> FhirPatient:
    """Export patient demographic record as an NRCeS-compliant FHIR R4 Patient resource."""
    return abdm_fhir_adapter_service.export_fhir_patient(
        tenant_id=actor.tenant_id,
        patient_id=patient_id,
        actor=actor,
    )


@router.get(
    "/fhir/patient/{patient_id}/bundle",
    response_model=FhirBundle,
    summary="Export Longitudinal History as NRCeS FHIR Document Bundle",
    status_code=status.HTTP_200_OK,
)
def export_patient_fhir_bundle(
    patient_id: str = Path(..., description="MIND-DM Patient identifier"),
    actor: UserSecurityContext = Depends(get_current_user),
) -> FhirBundle:
    """Export comprehensive outpatient history (observations, 5-tier medications, provenance) as an NRCeS FHIR R4 Document Bundle."""
    return abdm_fhir_adapter_service.export_patient_fhir_bundle(
        tenant_id=actor.tenant_id,
        patient_id=patient_id,
        actor=actor,
    )


@router.post(
    "/fhir/validate",
    response_model=FhirValidationResponse,
    summary="Validate Resource Against NRCeS FHIR R4 Profiles",
    status_code=status.HTTP_200_OK,
)
def validate_fhir_resource(
    req: FhirValidationRequest,
    actor: UserSecurityContext = Depends(get_current_user),
) -> FhirValidationResponse:
    """Validate any FHIR resource against NRCeS NDHM profile requirements and MIND-DM extensions."""
    return abdm_fhir_adapter_service.validate_fhir_resource(req)


@router.post(
    "/abdm/m1/verify-abha",
    response_model=AbhaVerificationResponse,
    summary="Verify ABHA ID / Address (ABDM Milestone 1)",
    status_code=status.HTTP_200_OK,
)
def verify_abha(
    req: AbhaVerificationRequest,
    actor: UserSecurityContext = Depends(get_current_user),
) -> AbhaVerificationResponse:
    """Simulate ABDM M1 verification for 14-digit ABHA ID or username@abdm."""
    return abdm_fhir_adapter_service.verify_abha(req)


@router.post(
    "/abdm/m2/hip/discover",
    response_model=HipDiscoveryResponse,
    summary="Discover Patient in Health Information Provider (ABDM Milestone 2)",
    status_code=status.HTTP_200_OK,
)
def discover_hip_patient(
    req: HipDiscoveryRequest,
    actor: UserSecurityContext = Depends(get_current_user),
) -> HipDiscoveryResponse:
    """Simulate ABDM M2 HIP patient discovery and care context resolution."""
    return abdm_fhir_adapter_service.discover_hip_patient(
        tenant_id=actor.tenant_id,
        req=req,
        actor=actor,
    )
