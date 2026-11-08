"""MIND-DM Security Operations, Retention & Disaster Recovery REST API (V2-P45).

Endpoints for:
1. DPDP Act 2023 Two-Phase Cryptographic Dissociation.
2. Sovereign Cloud Disaster Recovery & Automated Restore Testing.
3. Access Reviews & Privileged Role Audits.
4. Anti-Abuse Rate Limit Administration.
"""

from __future__ import annotations

from typing import Any, Dict, List
from fastapi import APIRouter, Depends, Path, status

from mind_dm.security.access_review import AccessReviewReport, access_review_service
from mind_dm.security.authorization import get_current_user, require_mfa, require_roles
from mind_dm.security.disaster_recovery import (
    BackupManifest,
    DisasterRecoveryService,
    DrRestoreDrillReport,
    disaster_recovery_service,
)
from mind_dm.security.models import UserRole, UserSecurityContext
from mind_dm.security.rate_limiter import rate_limiter
from mind_dm.security.retention import (
    DissociationReceipt,
    DissociationRequest,
    RetentionPolicyStatus,
    retention_service,
)

router = APIRouter(prefix="/api/v1/security", tags=["Security Operations & Hardening"])


@router.post(
    "/retention/dissociate",
    response_model=DissociationReceipt,
    summary="Execute DPDP Section 12 Two-Phase Cryptographic Dissociation",
    status_code=status.HTTP_200_OK,
)
def execute_cryptographic_dissociation(
    req: DissociationRequest,
    actor: UserSecurityContext = Depends(require_roles(UserRole.ROLE_CLINIC_ADMIN, UserRole.ROLE_PLATFORM_OPERATOR)),
    _mfa: UserSecurityContext = Depends(require_mfa),
) -> DissociationReceipt:
    """Execute Phase 1 Cryptographic Dissociation shredding patient personal keys while preserving NMC 3-year audit trail."""
    return retention_service.execute_cryptographic_dissociation(
        tenant_id=actor.tenant_id,
        req=req,
        actor=actor,
    )


@router.get(
    "/retention/{patient_id}",
    response_model=RetentionPolicyStatus,
    summary="Get Patient Retention & Dissociation Standing",
    status_code=status.HTTP_200_OK,
)
def get_patient_retention_status(
    patient_id: str = Path(..., description="Target patient identifier"),
    actor: UserSecurityContext = Depends(get_current_user),
) -> RetentionPolicyStatus:
    """Inspect whether patient is active or in dissociated clinical archive status."""
    return retention_service.get_retention_status(
        tenant_id=actor.tenant_id,
        patient_id=patient_id,
    )


@router.post(
    "/dr/backup",
    response_model=BackupManifest,
    summary="Trigger Encrypted Sovereign Cloud Backup Snapshot",
    status_code=status.HTTP_201_CREATED,
)
def create_sovereign_backup(
    actor: UserSecurityContext = Depends(require_roles(UserRole.ROLE_CLINIC_ADMIN, UserRole.ROLE_PLATFORM_OPERATOR)),
    _mfa: UserSecurityContext = Depends(require_mfa),
) -> BackupManifest:
    """Generate AES-256-GCM envelope-encrypted backup snapshot in Zoho Sovereign Indian Storage."""
    return disaster_recovery_service.create_sovereign_backup(
        tenant_id=actor.tenant_id,
        actor=actor,
    )


@router.post(
    "/dr/restore-drill/{backup_id}",
    response_model=DrRestoreDrillReport,
    summary="Execute Automated Disaster Recovery Restore Verification Drill",
    status_code=status.HTTP_200_OK,
)
def execute_restore_drill(
    backup_id: str = Path(..., description="Target backup identifier"),
    actor: UserSecurityContext = Depends(require_roles(UserRole.ROLE_CLINIC_ADMIN, UserRole.ROLE_PLATFORM_OPERATOR)),
    _mfa: UserSecurityContext = Depends(require_mfa),
) -> DrRestoreDrillReport:
    """Test automated restore verification drill asserting checksum match, RTO < 15m, and RPO < 5m."""
    return disaster_recovery_service.execute_restore_drill(
        backup_id=backup_id,
        actor=actor,
    )


@router.get(
    "/dr/backups",
    response_model=List[BackupManifest],
    summary="List Sovereign Backups for Tenant",
    status_code=status.HTTP_200_OK,
)
def list_backups(
    actor: UserSecurityContext = Depends(require_roles(UserRole.ROLE_CLINIC_ADMIN)),
) -> List[BackupManifest]:
    """List encrypted sovereign backups for the caller tenant."""
    return disaster_recovery_service.list_backups(tenant_id=actor.tenant_id)


@router.get(
    "/access-review",
    response_model=AccessReviewReport,
    summary="Generate Least-Privilege Access Review Audit Report",
    status_code=status.HTTP_200_OK,
)
def get_access_review(
    actor: UserSecurityContext = Depends(require_roles(UserRole.ROLE_CLINIC_ADMIN, UserRole.ROLE_PLATFORM_OPERATOR)),
    _mfa: UserSecurityContext = Depends(require_mfa),
) -> AccessReviewReport:
    """Generate formal least-privilege review across 6 RBAC roles and privileged credentials."""
    return access_review_service.generate_access_review(
        tenant_id=actor.tenant_id,
        actor=actor,
    )


@router.post(
    "/rate-limit/reset",
    summary="Operational Reset of Rate Limiters",
    status_code=status.HTTP_200_OK,
)
def reset_rate_limit(
    actor: UserSecurityContext = Depends(require_roles(UserRole.ROLE_CLINIC_ADMIN)),
) -> Dict[str, str]:
    """Operational / test helper to reset rate limiter states."""
    rate_limiter.reset()
    return {"status": "RATE_LIMITERS_RESET", "tenant_id": actor.tenant_id}
