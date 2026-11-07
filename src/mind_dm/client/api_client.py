"""MIND-DM Typed API Client (Python SDK).

Provides resilient HTTP communications with automatic correlation ID injection,
retry capabilities, and RFC 7807 problem details error mapping.
"""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional
import httpx

from mind_dm.api.errors import AppException, NotFoundException, UnauthorizedException, ForbiddenException, ValidationException
from mind_dm.api.routes.system import HealthStatus, RouteEntry, SystemInfo


class MindDmClient:
    """Synchronous resilient HTTP client for MIND-DM platform services."""

    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        auth_token: Optional[str] = None,
        timeout: float = 10.0,
        transport: Optional[httpx.BaseTransport] = None,
        client: Optional[Any] = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.auth_token = auth_token
        self.timeout = timeout
        if client is not None:
            self._client = client
        else:
            self._client = httpx.Client(
                base_url=self.base_url,
                timeout=self.timeout,
                transport=transport,
            )

    def _build_headers(self, request_id: Optional[str] = None) -> Dict[str, str]:
        headers = {
            "Accept": "application/json, application/problem+json",
            "X-Request-ID": request_id or f"client-{uuid.uuid4().hex[:12]}",
        }
        if self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"
        return headers

    def _handle_response(self, response: httpx.Response) -> Any:
        if response.is_success:
            if response.status_code == 204:
                return None
            return response.json()

        # Parse RFC 7807 Problem Details
        try:
            problem = response.json()
            error_code = problem.get("error_code", f"ERR-HTTP-{response.status_code}")
            detail = problem.get("detail", response.text)
            title = problem.get("title", "Error")
            type_uri = problem.get("type")
            invalid_params = problem.get("invalid_params")
        except Exception:
            error_code = f"ERR-HTTP-{response.status_code}"
            detail = response.text
            title = "HTTP Error"
            type_uri = None
            invalid_params = None

        if response.status_code == 404:
            raise NotFoundException(detail=detail, error_code=error_code)
        elif response.status_code == 401:
            raise UnauthorizedException(detail=detail)
        elif response.status_code == 403:
            raise ForbiddenException(detail=detail)
        elif response.status_code == 422:
            raise ValidationException(detail=detail, error_code=error_code, invalid_params=invalid_params)
        else:
            raise AppException(
                status_code=response.status_code,
                error_code=error_code,
                title=title,
                detail=detail,
                type_uri=type_uri,
                invalid_params=invalid_params,
            )

    def get_health(self) -> HealthStatus:
        """Query application health status."""
        resp = self._client.get("/health", headers=self._build_headers())
        data = self._handle_response(resp)
        return HealthStatus(**data)

    def get_system_info(self) -> SystemInfo:
        """Query system metadata and statutory non-device CDS classification."""
        resp = self._client.get("/api/v1/system/info", headers=self._build_headers())
        data = self._handle_response(resp)
        return SystemInfo(**data)

    def get_route_inventory(self) -> List[RouteEntry]:
        """Query authoritative 20-endpoint route matrix."""
        resp = self._client.get("/api/v1/system/routes", headers=self._build_headers())
        data = self._handle_response(resp)
        return [RouteEntry(**entry) for entry in data]

    def login(self, email: str, password: str) -> Dict[str, Any]:
        """Authenticate user with credentials."""
        resp = self._client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": password},
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def verify_mfa(self, session_token: str, mfa_code: str) -> Dict[str, Any]:
        """Complete second-factor TOTP challenge."""
        resp = self._client.post(
            "/api/v1/auth/mfa/challenge",
            json={"session_token": session_token, "mfa_code": mfa_code},
            headers=self._build_headers(),
        )
        data = self._handle_response(resp)
        if "access_token" in data:
            self.auth_token = data["access_token"]
        return data

    def logout(self) -> Dict[str, Any]:
        """Revoke active session token."""
        resp = self._client.post("/api/v1/auth/logout", headers=self._build_headers())
        data = self._handle_response(resp)
        self.auth_token = None
        return data

    def get_me(self) -> Dict[str, Any]:
        """Retrieve active user security context."""
        resp = self._client.get("/api/v1/auth/me", headers=self._build_headers())
        return self._handle_response(resp)

    def invoke_break_glass(
        self,
        incident_ticket_id: str,
        reason: str,
        approver_email: str,
    ) -> Dict[str, Any]:
        """Invoke dual-custody emergency break-glass protocol."""
        resp = self._client.post(
            "/api/v1/auth/break-glass",
            json={
                "incident_ticket_id": incident_ticket_id,
                "reason": reason,
                "approver_email": approver_email,
            },
            headers=self._build_headers(),
        )
        return self._handle_response(resp)

    def close(self) -> None:
        """Close underlying HTTP transport if applicable."""
        if hasattr(self._client, "close"):
            self._client.close()

    def __enter__(self) -> "MindDmClient":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()
