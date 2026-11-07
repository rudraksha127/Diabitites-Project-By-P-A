"""MIND-DM Cryptographic Token, Session & Password Service.

Implements PBKDF2-HMAC-SHA256 password hashing, signed JWT token issuance,
expiration enforcement, and token revocation list (JTI registry).
"""

from __future__ import annotations

import hashlib
import os
import threading
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional, Set
import jwt

from mind_dm.core.config import settings
from mind_dm.security.models import (
    Permission,
    ROLE_PERMISSIONS_MAP,
    TokenPayload,
    UserRole,
    UserSecurityContext,
)


class PasswordService:
    """PBKDF2-HMAC-SHA256 password hashing with random salt generation."""

    @staticmethod
    def hash_password(password: str, salt: Optional[str] = None) -> tuple[str, str]:
        """Generate hash and salt for given plaintext password."""
        if not salt:
            salt = os.urandom(16).hex()
        key = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            100000,
            dklen=32,
        )
        return key.hex(), salt

    @classmethod
    def verify_password(cls, password: str, password_hash: str, salt: str) -> bool:
        """Verify candidate plaintext against stored hash and salt."""
        candidate_hash, _ = cls.hash_password(password, salt=salt)
        return hashlib.sha256(candidate_hash.encode()).hexdigest() == hashlib.sha256(password_hash.encode()).hexdigest()


class TokenRevocationRegistry:
    """Thread-safe in-memory JTI revocation registry."""

    def __init__(self) -> None:
        self._revoked_jtis: Dict[str, int] = {}
        self._lock = threading.Lock()

    def revoke(self, jti: str, exp: int) -> None:
        """Add JTI to revocation blacklist until expiration."""
        with self._lock:
            self._revoked_jtis[jti] = exp

    def is_revoked(self, jti: str) -> bool:
        """Check whether JTI has been revoked."""
        with self._lock:
            exp = self._revoked_jtis.get(jti)
            if exp is None:
                return False
            # Clean up if expired
            if time.time() > exp:
                del self._revoked_jtis[jti]
                return False
            return True

    def clear(self) -> None:
        """Clear revocation store (useful in test suites)."""
        with self._lock:
            self._revoked_jtis.clear()


# Global singleton revocation registry
revocation_registry = TokenRevocationRegistry()


class TokenService:
    """JWT Token management service."""

    @staticmethod
    def resolve_permissions(roles: list[UserRole]) -> Set[Permission]:
        """Aggregate atomic permissions across all assigned roles."""
        perms: Set[Permission] = set()
        for r in roles:
            perms.update(ROLE_PERMISSIONS_MAP.get(r, set()))
        return perms

    @classmethod
    def create_access_token(
        cls,
        user_id: str,
        email: str,
        tenant_id: str,
        roles: list[UserRole],
        mfa_verified: bool = False,
        expires_minutes: int = 60,
        is_break_glass: bool = False,
        break_glass_ticket: Optional[str] = None,
    ) -> str:
        """Mint signed JWT access token with resolved permissions and tenant context."""
        now = int(time.time())
        exp = now + (expires_minutes * 60)
        jti = f"jwt-{uuid.uuid4().hex}"
        permissions = cls.resolve_permissions(roles)

        payload: Dict[str, Any] = {
            "sub": user_id,
            "email": email,
            "tenant_id": tenant_id,
            "roles": [r.value for r in roles],
            "permissions": [p.value for p in permissions],
            "mfa_verified": mfa_verified,
            "jti": jti,
            "iat": now,
            "exp": exp,
            "iss": "https://auth.minddm.internal",
            "aud": "https://api.minddm.internal",
            "is_break_glass": is_break_glass,
        }
        if break_glass_ticket:
            payload["break_glass_ticket"] = break_glass_ticket

        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

    @staticmethod
    def decode_and_verify_token(token: str) -> TokenPayload:
        """Decode and cryptographically verify JWT token signature, expiration, and revocation."""
        try:
            raw_payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM],
                audience="https://api.minddm.internal",
                issuer="https://auth.minddm.internal",
            )
        except jwt.ExpiredSignatureError:
            raise ValueError("Token signature has expired")
        except jwt.InvalidTokenError as exc:
            raise ValueError(f"Invalid token: {exc}")

        payload = TokenPayload(**raw_payload)

        # Check revocation registry
        if revocation_registry.is_revoked(payload.jti):
            raise ValueError("Token has been explicitly revoked via logout or administrative termination")

        return payload
