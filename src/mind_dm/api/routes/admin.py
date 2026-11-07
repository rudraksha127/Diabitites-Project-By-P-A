"""MIND-DM Administration & Compliance Routes.

Implements audit ledger access and clinic user governance restricted to
ROLE_CLINIC_ADMIN with mandatory verified MFA.
"""

from __future__ import annotations

from typing import Any, Dict, List
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from mind_dm.security.audit import AuditEntry, audit_ledger
from mind_dm.security.authorization import require_mfa, require_roles
from mind_dm.security.models import UserRole, UserSecurityContext

router = APIRouter(prefix="/api/v1/admin", tags=["Clinic Administration"])


class AuditLogResponse(BaseModel):
    """Audit ledger response envelope."""
    tenant_id: str
    total_entries: int
    chain_integrity_valid: bool
    entries: List[AuditEntry]


@router.get(
    "/audit-log",
    response_model=AuditLogResponse,
    summary="Immutable Audit Ledger Explorer",
)
def get_audit_log(
    user: UserSecurityContext = Depends(require_roles(UserRole.ROLE_CLINIC_ADMIN)),
    _mfa: UserSecurityContext = Depends(require_mfa),
) -> AuditLogResponse:
    """Retrieve cryptographically chained audit trail for caller tenant (POL-AUD-01).

    Enforces mandatory MFA verification and tenant scoping.
    """
    entries = audit_ledger.get_entries(tenant_id=user.tenant_id, limit=50)
    integrity = audit_ledger.verify_integrity()

    return AuditLogResponse(
        tenant_id=user.tenant_id,
        total_entries=len(entries),
        chain_integrity_valid=integrity,
        entries=entries,
    )
