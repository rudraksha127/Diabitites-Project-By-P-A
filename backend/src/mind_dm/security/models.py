"""MIND-DM Security & Identity Data Models.

Conforms to V2-P05 (Roles, Permissions & Organization Model) and V2-P12
(Security & Threat Model). Defines discrete clinical roles, permissions,
token schemas, and security contexts.
"""

from __future__ import annotations

import enum
from typing import Dict, List, Optional, Set
from pydantic import BaseModel, Field


class UserRole(str, enum.Enum):
    """Authoritative mutually exclusive roles defined in V2-P05."""
    ROLE_CLINICIAN_RMP = "ROLE_CLINICIAN_RMP"
    ROLE_CARE_COORDINATOR = "ROLE_CARE_COORDINATOR"
    ROLE_CLINIC_ADMIN = "ROLE_CLINIC_ADMIN"
    ROLE_PATIENT_VIEWER = "ROLE_PATIENT_VIEWER"
    ROLE_RESEARCH_STEWARD = "ROLE_RESEARCH_STEWARD"
    ROLE_PLATFORM_OPERATOR = "ROLE_PLATFORM_OPERATOR"


class Permission(str, enum.Enum):
    """Fine-grained atomic permissions for RBAC/ABAC enforcement."""
    PATIENT_READ = "patient:read"
    PATIENT_CREATE = "patient:create"
    PATIENT_UPDATE = "patient:update"
    OBSERVATION_READ = "observation:read"
    OBSERVATION_WRITE = "observation:write"
    MEDICATION_READ = "medication:read"
    MEDICATION_WRITE = "medication:write"
    ENCOUNTER_READ = "encounter:read"
    ENCOUNTER_CREATE = "encounter:create"
    ENCOUNTER_SIGN = "encounter:sign"  # Invariant: Licensed RMP only
    CDS_EVALUATE = "cds:evaluate"
    ADMIN_USERS = "admin:users"
    ADMIN_AUDIT = "admin:audit"
    PRIVACY_MANAGE = "privacy:manage"
    INGESTION_MANAGE = "ingestion:manage"
    BREAK_GLASS = "break_glass:invoke"


# Role-to-Permissions Mapping (Authoritative RBAC Table)
ROLE_PERMISSIONS_MAP: Dict[UserRole, Set[Permission]] = {
    UserRole.ROLE_CLINICIAN_RMP: {
        Permission.PATIENT_READ,
        Permission.PATIENT_CREATE,
        Permission.PATIENT_UPDATE,
        Permission.OBSERVATION_READ,
        Permission.OBSERVATION_WRITE,
        Permission.MEDICATION_READ,
        Permission.MEDICATION_WRITE,
        Permission.ENCOUNTER_READ,
        Permission.ENCOUNTER_CREATE,
        Permission.ENCOUNTER_SIGN,
        Permission.CDS_EVALUATE,
    },
    UserRole.ROLE_CARE_COORDINATOR: {
        Permission.PATIENT_READ,
        Permission.PATIENT_CREATE,
        Permission.PATIENT_UPDATE,
        Permission.OBSERVATION_READ,
        Permission.OBSERVATION_WRITE,
        Permission.MEDICATION_READ,
        Permission.ENCOUNTER_READ,
        Permission.INGESTION_MANAGE,
    },
    UserRole.ROLE_CLINIC_ADMIN: {
        Permission.ADMIN_USERS,
        Permission.ADMIN_AUDIT,
        Permission.PRIVACY_MANAGE,
        Permission.INGESTION_MANAGE,
    },
    UserRole.ROLE_PATIENT_VIEWER: {
        Permission.PATIENT_READ,        # ABAC constrained to own patient ID
        Permission.OBSERVATION_READ,    # View own timeline and lab history
        Permission.OBSERVATION_WRITE,   # Submit self-reported vitals and SMBG readings
        Permission.MEDICATION_READ,     # View own active prescribed regimens
        Permission.MEDICATION_WRITE,    # Submit Tier 4 self-reported adherence logs
        Permission.PRIVACY_MANAGE,      # Manage own DPDP consent preferences
    },
    UserRole.ROLE_RESEARCH_STEWARD: {
        Permission.OBSERVATION_READ,  # De-identified cohorts only
        Permission.MEDICATION_READ,
    },
    UserRole.ROLE_PLATFORM_OPERATOR: {
        # Regular operations: zero access to PHI. Break-glass grants temporary scoped access.
        Permission.BREAK_GLASS,
    },
}


class UserSecurityContext(BaseModel):
    """Server-derived immutable security context for the active request."""
    user_id: str
    email: str
    tenant_id: str
    roles: List[UserRole]
    permissions: Set[Permission]
    mfa_verified: bool = False
    is_break_glass: bool = False
    break_glass_ticket: Optional[str] = None

    def has_role(self, role: UserRole) -> bool:
        return role in self.roles

    def has_permission(self, permission: Permission) -> bool:
        return permission in self.permissions


class TokenPayload(BaseModel):
    """Decoded JWT claims envelope."""
    sub: str = Field(..., description="User unique subject ID")
    email: str = Field(..., description="User email address")
    tenant_id: str = Field(..., description="Organization tenant boundary UUID")
    roles: List[str] = Field(..., description="Assigned roles")
    permissions: List[str] = Field(..., description="Resolved permissions")
    mfa_verified: bool = Field(False, description="MFA second factor completed")
    jti: str = Field(..., description="Unique JWT token ID for revocation tracking")
    exp: int = Field(..., description="Expiration epoch timestamp")
    iat: int = Field(..., description="Issued at epoch timestamp")
    is_break_glass: bool = Field(False, description="Whether token is an ephemeral break-glass credential")
    break_glass_ticket: Optional[str] = Field(None, description="Linked incident ticket ID")


class Tenant(BaseModel):
    """Organization tenant model."""
    id: str
    slug: str
    name: str
    is_active: bool = True
    city: str = "Mumbai"
    country: str = "IN"


class UserAccount(BaseModel):
    """User account entity."""
    id: str
    email: str
    name: str
    password_hash: str
    salt: str
    tenant_id: str
    roles: List[UserRole]
    is_active: bool = True
    mfa_secret: Optional[str] = None
    mfa_enabled: bool = True
