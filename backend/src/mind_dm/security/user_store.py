"""MIND-DM Seeded User & Tenant Directory.

Provides mock identity and credential repository for development, testing,
and prototype demonstration across all 6 discrete clinical roles and multi-site clinics.
"""

from __future__ import annotations

from typing import Dict, Optional
from mind_dm.security.models import Tenant, UserAccount, UserRole
from mind_dm.security.tokens import PasswordService

# Pre-seeded organizations
DEMO_TENANTS: Dict[str, Tenant] = {
    "tenant-apollo-mumbai": Tenant(
        id="tenant-apollo-mumbai",
        slug="apollo-mumbai",
        name="Apollo Sugar Clinic (Mumbai Central)",
        city="Mumbai",
    ),
    "tenant-manipal-bengaluru": Tenant(
        id="tenant-manipal-bengaluru",
        slug="manipal-bengaluru",
        name="Manipal Diabetes Center (Bengaluru)",
        city="Bengaluru",
    ),
    "tenant-research-sandbox": Tenant(
        id="tenant-research-sandbox",
        slug="research-sandbox",
        name="ICMR Diabetes Epidemiology Research Sandbox",
        city="New Delhi",
    ),
    "tenant-platform-ops": Tenant(
        id="tenant-platform-ops",
        slug="platform-ops",
        name="MIND-DM Platform Infrastructure Operations",
        city="Mumbai",
    ),
}

# Pre-seeded user credentials (password: "ClinicalPass2026!")
_PWD_HASH, _SALT = PasswordService.hash_password("ClinicalPass2026!")

DEMO_USERS: Dict[str, UserAccount] = {
    "clinician@apollo.in": UserAccount(
        id="usr-rmp-001",
        email="clinician@apollo.in",
        name="Dr. Rajesh Sharma, MD",
        password_hash=_PWD_HASH,
        salt=_SALT,
        tenant_id="tenant-apollo-mumbai",
        roles=[UserRole.ROLE_CLINICIAN_RMP],
        mfa_enabled=True,
    ),
    "coordinator@apollo.in": UserAccount(
        id="usr-coord-001",
        email="coordinator@apollo.in",
        name="Priya Nair, B.Sc Nursing",
        password_hash=_PWD_HASH,
        salt=_SALT,
        tenant_id="tenant-apollo-mumbai",
        roles=[UserRole.ROLE_CARE_COORDINATOR],
        mfa_enabled=True,
    ),
    "admin@apollo.in": UserAccount(
        id="usr-admin-001",
        email="admin@apollo.in",
        name="Suresh Menon (Clinic Admin)",
        password_hash=_PWD_HASH,
        salt=_SALT,
        tenant_id="tenant-apollo-mumbai",
        roles=[UserRole.ROLE_CLINIC_ADMIN],
        mfa_enabled=True,
    ),
    "clinician@manipal.in": UserAccount(
        id="usr-rmp-002",
        email="clinician@manipal.in",
        name="Dr. Sunita Rao, DNB Endo",
        password_hash=_PWD_HASH,
        salt=_SALT,
        tenant_id="tenant-manipal-bengaluru",
        roles=[UserRole.ROLE_CLINICIAN_RMP],
        mfa_enabled=True,
    ),
    "researcher@icmr.org.in": UserAccount(
        id="usr-rsch-001",
        email="researcher@icmr.org.in",
        name="Dr. Ananya Roy (Research Fellow)",
        password_hash=_PWD_HASH,
        salt=_SALT,
        tenant_id="tenant-research-sandbox",
        roles=[UserRole.ROLE_RESEARCH_STEWARD],
        mfa_enabled=False,
    ),
    "sre@minddm.internal": UserAccount(
        id="usr-ops-001",
        email="sre@minddm.internal",
        name="Arun Kumar (Site Reliability Lead)",
        password_hash=_PWD_HASH,
        salt=_SALT,
        tenant_id="tenant-platform-ops",
        roles=[UserRole.ROLE_PLATFORM_OPERATOR],
        mfa_enabled=True,
    ),
}


def get_user_by_email(email: str) -> Optional[UserAccount]:
    """Look up user account by email address."""
    return DEMO_USERS.get(email.lower().strip())


def get_tenant_by_id(tenant_id: str) -> Optional[Tenant]:
    """Look up tenant by ID."""
    return DEMO_TENANTS.get(tenant_id)


def list_users(tenant_id: Optional[str] = None) -> List[UserAccount]:
    """List users for a tenant or across all tenants if tenant_id is None."""
    if tenant_id:
        return [u for u in DEMO_USERS.values() if u.tenant_id == tenant_id]
    return list(DEMO_USERS.values())


class UserStore:
    """Identity and tenant directory store."""

    get_by_email = staticmethod(get_user_by_email)
    get_tenant_by_id = staticmethod(get_tenant_by_id)
    list_users = staticmethod(list_users)


user_store = UserStore()

