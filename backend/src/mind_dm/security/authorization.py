"""MIND-DM Server-Side Authorization Engine.

Enforces Default Deny (Zero Trust), cryptographically verified tenant context
binding, strict role-based and attribute-based access control (RBAC/ABAC),
and anti-IDOR/BOLA cross-tenant perimeter protection.
"""

from __future__ import annotations

import contextvars
from typing import Callable, List, Optional, Set
from fastapi import Depends, Header

from mind_dm.api.errors import ForbiddenException, UnauthorizedException
from mind_dm.core.logging import logger, request_id_ctx
from mind_dm.security.audit import audit_ledger
from mind_dm.security.models import (
    Permission,
    UserRole,
    UserSecurityContext,
)
from mind_dm.security.tokens import TokenService

# Context variables for server-side tenant and user binding
tenant_context_ctx: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "tenant_context", default=None
)
user_context_ctx: contextvars.ContextVar[Optional[UserSecurityContext]] = contextvars.ContextVar(
    "user_context", default=None
)


def get_current_user(
    authorization: Optional[str] = Header(None, alias="Authorization"),
) -> UserSecurityContext:
    """Extract and cryptographically verify user identity from Bearer JWT.

    ACCEPTANCE INVARIANT: Never reads roles or tenant from client-sent headers
    like X-User-Role or query parameters. Identity is strictly derived from the
    cryptographically verified JWT signature.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise UnauthorizedException(
            detail="Missing or malformed Authorization header. Bearer token required.",
        )

    token = authorization.split("Bearer ", 1)[1].strip()
    try:
        payload = TokenService.decode_and_verify_token(token)
    except ValueError as exc:
        logger.warning(f"Authentication failure: {exc}")
        raise UnauthorizedException(detail=str(exc))

    roles = [UserRole(r) for r in payload.roles]
    permissions = {Permission(p) for p in payload.permissions}

    ctx = UserSecurityContext(
        user_id=payload.sub,
        email=payload.email,
        tenant_id=payload.tenant_id,
        roles=roles,
        permissions=permissions,
        mfa_verified=payload.mfa_verified,
        is_break_glass=payload.is_break_glass,
        break_glass_ticket=payload.break_glass_ticket,
    )

    # Bind verified context to request execution lifecycle
    tenant_context_ctx.set(ctx.tenant_id)
    user_context_ctx.set(ctx)

    return ctx


def require_roles(*allowed_roles: UserRole) -> Callable[[UserSecurityContext], UserSecurityContext]:
    """Dependency factory enforcing strict role-based access control (RBAC)."""

    def role_dependency(
        user: UserSecurityContext = Depends(get_current_user),
    ) -> UserSecurityContext:
        # Check for role intersection
        if not any(role in user.roles for role in allowed_roles):
            logger.warning(
                f"RBAC Deny: User {user.user_id} with roles {[r.value for r in user.roles]} "
                f"attempted action requiring {[r.value for r in allowed_roles]}"
            )
            raise ForbiddenException(
                detail=f"Access denied. Requires one of roles: {[r.value for r in allowed_roles]}",
            )
        return user

    return role_dependency


def require_permissions(*required_permissions: Permission) -> Callable[[UserSecurityContext], UserSecurityContext]:
    """Dependency factory enforcing fine-grained attribute-based permissions."""

    def permission_dependency(
        user: UserSecurityContext = Depends(get_current_user),
    ) -> UserSecurityContext:
        missing = [p.value for p in required_permissions if p not in user.permissions]
        if missing:
            logger.warning(
                f"Permission Deny: User {user.user_id} lacks required permissions: {missing}"
            )
            raise ForbiddenException(
                detail=f"Access denied. Missing required permission(s): {missing}",
            )
        return user

    return permission_dependency


def require_mfa(
    user: UserSecurityContext = Depends(get_current_user),
) -> UserSecurityContext:
    """Enforce verified MFA session for high-risk clinical or administrative operations."""
    if not user.mfa_verified:
        logger.warning(f"MFA Challenge Required for user {user.user_id}")
        raise ForbiddenException(
            detail="Step-up authentication required: Operation demands verified multi-factor challenge (POL-AUT-01).",
        )
    return user


def assert_tenant_isolation(
    resource_tenant_id: str,
    user: UserSecurityContext,
) -> None:
    """Anti-IDOR / Anti-BOLA guard enforcing cross-tenant boundary isolation (DENY-03)."""
    # Break-glass operators have temporary cross-tenant authorization under dual custody
    if user.is_break_glass:
        logger.warning(
            f"BREAK-GLASS OVERRIDE: User {user.user_id} accessed tenant {resource_tenant_id} "
            f"under emergency incident {user.break_glass_ticket}"
        )
        return

    if resource_tenant_id != user.tenant_id:
        req_id = request_id_ctx.get()
        logger.error(
            f"CRITICAL SECURITY ALERT [IDOR/BOLA]: User {user.user_id} (Tenant: {user.tenant_id}) "
            f"attempted unauthorized access to resource in Tenant: {resource_tenant_id}"
        )
        # Log to tamper-evident audit ledger
        audit_ledger.record_event(
            tenant_id=user.tenant_id,
            user_id=user.user_id,
            action="CROSS_TENANT_ACCESS_DENIED",
            resource_type="TenantBoundary",
            resource_id=resource_tenant_id,
            details={"attempted_tenant": resource_tenant_id, "user_tenant": user.tenant_id},
            correlation_id=req_id,
        )
        raise ForbiddenException(
            detail="Access to requested resource is denied by organization tenant boundary isolation policy (DENY-03).",
        )
