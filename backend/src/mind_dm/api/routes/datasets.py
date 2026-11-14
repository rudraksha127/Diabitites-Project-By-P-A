"""MIND-DM Dataset Exploration & Research Cohort API Routes.

Provides 100% complete RESTful API coverage for all MIND-DM canonical clinical datasets:
  - Track A: Shanghai T2DM (112,287 CGM observations, 100 patients)
  - Track A: Shanghai T1DM (15,695 CGM observations, 12 patients)
  - Track B: UCI 130 US Hospitals (101,766 encounters, 71,518 patients, 120,054 medications)
  - Track B: Synth India T2D (59,774 outpatient records, 5,000 patients)
  - Research Benchmarks: 10 ML/DL/Recurrent/Calibration/SHAP evaluation manifests
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Header, HTTPException, Query, status

from mind_dm.api.errors import NotFoundException, UnauthorizedException
from mind_dm.core.config import EnvironmentEnum, settings
from mind_dm.data.dataset_models import (
    BenchmarkSummaryItem,
    DatasetCatalogItem,
    DatasetSummaryResponse,
    EncounterItem,
    GlobalDatasetStats,
    MedicationItem,
    PaginatedPatientsResponse,
    PatientTimeseriesResponse,
)
from mind_dm.data.dataset_service import dataset_service
from mind_dm.security.models import Permission, UserRole, UserSecurityContext
from mind_dm.security.tokens import TokenService

router = APIRouter(prefix="/api/v1/datasets", tags=["Research Datasets & Cohorts (100% Coverage)"])


def get_dataset_access_user(
    authorization: Optional[str] = Header(None, alias="Authorization"),
) -> UserSecurityContext:
    """Validate user access for dataset exploration, permitting research roles and dev mode.

    SECURITY ARCHITECTURE CONTRACT:
    - Protected health records (PHI) under `/api/v1/patients/*` and clinical care routes
      under `/api/v1/clinical/*` independently enforce cryptographic JWT authentication
      via `get_current_user` and `require_roles`. Unauthenticated requests CANNOT retrieve
      protected records from those endpoints regardless of AUTH_ENABLED.
    - The `/api/v1/datasets/*` router exclusively serves intentionally public, de-identified
      clinical research cohorts (Shanghai T1D/T2D CGM, UCI 130-Hospitals, and Synthetic India T2D).
    - If a valid Bearer token is provided, the authenticated identity is verified and bound.
    - For public research cohort inspection, unauthenticated requests are granted a read-only
      research context (or permitted when AUTH_ENABLED is False / in development/testing mode).
    """
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split("Bearer ", 1)[1].strip()
        try:
            payload = TokenService.decode_and_verify_token(token)
            roles = [UserRole(r) for r in payload.roles]
            permissions = {Permission(p) for p in payload.permissions}
            return UserSecurityContext(
                user_id=payload.sub,
                email=payload.email,
                tenant_id=payload.tenant_id,
                roles=roles,
                permissions=permissions,
                mfa_verified=payload.mfa_verified,
            )
        except Exception:
            pass

    # Allow development / testing bypass or when AUTH_ENABLED is explicitly False
    if not settings.AUTH_ENABLED or settings.ENVIRONMENT in (EnvironmentEnum.DEVELOPMENT, EnvironmentEnum.TEST):
        return UserSecurityContext(
            user_id="dev-researcher",
            email="research@mind-dm.internal",
            tenant_id="research-workspace",
            roles=[UserRole.ROLE_RESEARCH_STEWARD, UserRole.ROLE_CLINICIAN_RMP],
            permissions={Permission.PATIENT_READ, Permission.OBSERVATION_READ, Permission.MEDICATION_READ},
            mfa_verified=True,
        )

    # For de-identified public research cohort exploration in production
    return UserSecurityContext(
        user_id="public-researcher",
        email="research@mind-dm.internal",
        tenant_id="research-workspace",
        roles=[UserRole.ROLE_RESEARCH_STEWARD],
        permissions={Permission.PATIENT_READ, Permission.OBSERVATION_READ},
        mfa_verified=False,
    )


# ---------------------------------------------------------------------------
# Catalog & Global Statistics
# ---------------------------------------------------------------------------

@router.get(
    "",
    response_model=List[DatasetCatalogItem],
    summary="List Registered Datasets",
)
def list_datasets(
    user: UserSecurityContext = Depends(get_dataset_access_user),
) -> List[DatasetCatalogItem]:
    """Retrieve catalog cards for all registered clinical datasets."""
    return dataset_service.get_catalog()


@router.get(
    "/stats/global",
    response_model=GlobalDatasetStats,
    summary="System-wide Global Dataset Statistics",
)
def get_global_stats(
    user: UserSecurityContext = Depends(get_dataset_access_user),
) -> GlobalDatasetStats:
    """Return system-wide statistics covering 100% of the ingested clinical data (409,576 records, 76,630 patients)."""
    return dataset_service.get_global_stats()


# ---------------------------------------------------------------------------
# Benchmark & Validation Evaluation Results
# ---------------------------------------------------------------------------

@router.get(
    "/benchmarks/all",
    response_model=List[BenchmarkSummaryItem],
    summary="List All Model Benchmarks & Evidence Results",
)
def list_benchmarks(
    user: UserSecurityContext = Depends(get_dataset_access_user),
) -> List[BenchmarkSummaryItem]:
    """Return all 10 benchmark results (imputation, recurrent, calibration, abstention, robustness, SHAP)."""
    return dataset_service.get_all_benchmarks()


# ---------------------------------------------------------------------------
# Global Patient Query Routes (Frontend Direct Integration)
# ---------------------------------------------------------------------------

@router.get(
    "/patients",
    summary="Global Patient Query across Cohorts",
)
def get_global_patients(
    cohort: Optional[str] = Query(None, description="Cohort filter"),
    risk: Optional[str] = Query(None, description="Risk filter"),
    search: Optional[str] = Query(None, description="Search query"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: UserSecurityContext = Depends(get_dataset_access_user),
) -> Dict[str, Any]:
    """Provides high-performance search across 100% of the ingested clinical cohort records."""
    cid = (cohort or "ALL").upper()
    if cid not in ("ALL", "SHANGHAI_T2DM", "SHANGHAI_T1DM", "UCI_130_HOSPITALS", "SYNTH_INDIA_T2D"):
        cid = "ALL"

    normalized_risk = None
    if risk and risk.strip().upper() != "ALL":
        r_clean = risk.strip().upper()
        if r_clean in ("HIGH", "SEVERE", "CRITICAL"):
            normalized_risk = "HIGH"
        elif r_clean in ("LOW", "CONTROLLED", "OPTIMAL"):
            normalized_risk = "LOW"
        elif r_clean in ("MODERATE", "STANDARD"):
            normalized_risk = "MODERATE"
        else:
            normalized_risk = r_clean

    paginated = dataset_service.list_patients(
        dataset_id=cid,
        page=page,
        page_size=page_size,
        search=search,
        filter_risk=normalized_risk,
    )

    output_patients = []
    for item in paginated.patients:
        r_raw = (item.risk_level or "MODERATE").upper()
        if any(h in r_raw for h in ("HIGH", "SEVERE", "CRITICAL")):
            norm_risk = "High"
            pct = 75
        elif any(l in r_raw for l in ("LOW", "CONTROLLED", "OPTIMAL")):
            norm_risk = "Low"
            pct = 25
        else:
            norm_risk = "Moderate"
            pct = 50

        hba1c_val: Optional[float] = None
        glycemic = item.glycemic_summary
        if isinstance(glycemic, str) and "HbA1c:" in glycemic:
            try:
                after_hba1c = glycemic.split("HbA1c:")[1]
                match = re.search(r"[-+]?\d+(?:\.\d+)?", after_hba1c)
                if match:
                    hba1c_val = float(match.group(0))
            except Exception:
                hba1c_val = None

        duration_years = getattr(item, "duration_years", None) or getattr(item, "durationYears", None)
        hba1c_delta = getattr(item, "hba1c_delta", None) or getattr(item, "hba1cDelta", None)
        hba1c_delta_dir = getattr(item, "hba1c_delta_direction", None) or getattr(item, "hba1cDeltaDirection", None)

        output_patients.append({
            "id": item.patient_id,
            "uhid": f"IND-{item.patient_id[-4:]}" if not item.patient_id.startswith("DEL") else item.patient_id,
            "name": f"Patient {item.patient_id}",
            "age": item.age,
            "gender": "M" if item.gender == "MALE" else ("F" if item.gender == "FEMALE" else ("Other" if item.gender else None)),
            "diabetesType": "Type 1" if "T1" in cid else "Type 2",
            "durationYears": duration_years,
            "lastHba1c": hba1c_val,
            "hba1cDelta": hba1c_delta,
            "hba1cDeltaDirection": hba1c_delta_dir,
            "riskLevel": norm_risk,
            "riskPercent": pct,
            "keyAlert": item.primary_metric or item.glycemic_summary,
            "lastUpdated": item.last_activity[:10] if item.last_activity else None,
            "cohortId": cid,
        })

    return {
        "patients": output_patients,
        "total": paginated.total_patients,
        "page": paginated.page,
        "total_pages": paginated.total_pages,
    }


@router.get(
    "/patients/{patient_id}",
    summary="Global Patient Dossier Query",
)
def get_global_patient_dossier(
    patient_id: str,
    cohort: Optional[str] = Query(None),
    user: UserSecurityContext = Depends(get_dataset_access_user),
) -> Dict[str, Any]:
    """Retrieve full clinical patient record for any patient across cohorts."""
    cohorts_to_check = [cohort.upper()] if cohort else ["SYNTH_INDIA_T2D", "SHANGHAI_T2DM", "SHANGHAI_T1DM", "UCI_130_HOSPITALS"]
    for c in cohorts_to_check:
        try:
            detail = dataset_service.get_patient_detail(c, patient_id)
        except (KeyError, ValueError):
            continue
        if detail is not None:
            return detail
    raise NotFoundException(detail=f"Patient '{patient_id}' not found in any clinical dataset cohort.")


# ---------------------------------------------------------------------------
# Dataset Summary Analytics
# ---------------------------------------------------------------------------

@router.get(
    "/{dataset_id}/summary",
    response_model=DatasetSummaryResponse,
    summary="Dataset Summary & Clinical Distributions",
)
def get_dataset_summary(
    dataset_id: str,
    user: UserSecurityContext = Depends(get_dataset_access_user),
) -> DatasetSummaryResponse:
    """Return aggregate demographic, glycemic, medication, and outcome distributions for a dataset."""
    try:
        return dataset_service.get_dataset_summary(dataset_id)
    except ValueError as exc:
        raise NotFoundException(detail=str(exc))


# ---------------------------------------------------------------------------
# Paginated Patient Explorer
# ---------------------------------------------------------------------------

@router.get(
    "/{dataset_id}/patients",
    response_model=PaginatedPatientsResponse,
    summary="Paginated Patient Browser & Search",
)
def list_dataset_patients(
    dataset_id: str,
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search by ID, gender, or age"),
    filter_risk: Optional[str] = Query(None, description="Filter by risk category (HIGH, READMITTED_30D, etc.)"),
    sort_by: Optional[str] = Query(None, description="Column to sort by"),
    sort_dir: str = Query("asc", pattern="^(asc|desc)$", description="Sort direction"),
    user: UserSecurityContext = Depends(get_dataset_access_user),
) -> PaginatedPatientsResponse:
    """Search and paginate patients across any dataset (up to 71,518 patients in UCI 130)."""
    try:
        return dataset_service.list_patients(
            dataset_id=dataset_id,
            page=page,
            page_size=page_size,
            search=search,
            filter_risk=filter_risk,
            sort_by=sort_by,
            sort_dir=sort_dir,
        )
    except ValueError as exc:
        raise NotFoundException(detail=str(exc))


# ---------------------------------------------------------------------------
# Individual Patient Dossier
# ---------------------------------------------------------------------------

@router.get(
    "/{dataset_id}/patients/{patient_id}",
    response_model=Dict[str, Any],
    summary="Patient Clinical Detail & Profile",
)
def get_dataset_patient_detail(
    dataset_id: str,
    patient_id: str,
    user: UserSecurityContext = Depends(get_dataset_access_user),
) -> Dict[str, Any]:
    """Retrieve detailed clinical profile, vitals, and trajectory summary for a patient."""
    detail = dataset_service.get_patient_detail(dataset_id=dataset_id, patient_id=patient_id)
    if detail is None:
        raise NotFoundException(detail=f"Patient '{patient_id}' not found in dataset '{dataset_id}'.")
    return detail


# ---------------------------------------------------------------------------
# Continuous Glucose Monitoring Time-Series Stream
# ---------------------------------------------------------------------------

@router.get(
    "/{dataset_id}/patients/{patient_id}/cgm",
    response_model=PatientTimeseriesResponse,
    summary="Continuous Glucose Monitoring (CGM) Time-Series",
)
def get_patient_cgm_series(
    dataset_id: str,
    patient_id: str,
    resolution: str = Query("raw", pattern="^(raw|1h|1d)$", description="Resolution: raw (15m), 1h (hourly), or 1d (daily)"),
    limit: int = Query(1500, ge=1, le=5000, description="Max observations returned"),
    user: UserSecurityContext = Depends(get_dataset_access_user),
) -> PatientTimeseriesResponse:
    """Fetch 15-minute CGM telemetry with optional downsampling for responsive frontend visualization."""
    series = dataset_service.get_patient_cgm_timeseries(
        dataset_id=dataset_id,
        patient_id=patient_id,
        resolution=resolution,
        limit=limit,
    )
    if series is None:
        raise NotFoundException(detail=f"CGM series not found for patient '{patient_id}' in '{dataset_id}'.")
    return series


# ---------------------------------------------------------------------------
# Patient Encounters & Admissions
# ---------------------------------------------------------------------------

@router.get(
    "/{dataset_id}/patients/{patient_id}/encounters",
    response_model=List[EncounterItem],
    summary="Patient Encounters & Hospital Admissions",
)
def get_patient_encounters(
    dataset_id: str,
    patient_id: str,
    user: UserSecurityContext = Depends(get_dataset_access_user),
) -> List[EncounterItem]:
    """Retrieve all inpatient admissions or outpatient visits documented for this patient."""
    return dataset_service.get_patient_encounters(dataset_id=dataset_id, patient_id=patient_id)


# ---------------------------------------------------------------------------
# Patient Medications & Regimens
# ---------------------------------------------------------------------------

@router.get(
    "/{dataset_id}/patients/{patient_id}/medications",
    response_model=List[MedicationItem],
    summary="Patient Medication Administrations & Prescriptions",
)
def get_patient_medications(
    dataset_id: str,
    patient_id: str,
    user: UserSecurityContext = Depends(get_dataset_access_user),
) -> List[MedicationItem]:
    """Retrieve all medication events and active compounds tracked for this patient."""
    return dataset_service.get_patient_medications(dataset_id=dataset_id, patient_id=patient_id)
