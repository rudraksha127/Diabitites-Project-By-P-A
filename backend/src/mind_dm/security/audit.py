"""MIND-DM Immutable Cryptographic Audit Ledger.

Implements tamper-evident audit logging with SHA-256 blockchain-style chaining
for NMC 3-Year record retention and DPDP Act 2023 compliance.
"""

from __future__ import annotations

import hashlib
import json
import threading
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from mind_dm.core.logging import scrub_phi


class AuditEntry(BaseModel):
    """Cryptographically chained audit ledger record."""
    entry_id: str = Field(..., description="Unique entry UUID")
    timestamp: str = Field(..., description="UTC ISO 8601 timestamp")
    tenant_id: str = Field(..., description="Organization tenant boundary")
    user_id: str = Field(..., description="Subject identity UUID")
    action: str = Field(..., description="Audited operation verb")
    resource_type: str = Field(..., description="Affected resource category")
    resource_id: Optional[str] = Field(None, description="Specific resource identifier")
    correlation_id: Optional[str] = Field(None, description="Request trace correlation ID")
    details: Dict[str, Any] = Field(default_factory=dict, description="Metadata with PHI scrubbed")
    prev_hash: str = Field(..., description="SHA-256 hash of preceding audit entry")
    entry_hash: str = Field(..., description="SHA-256 hash of this entry contents and prev_hash")


class AuditLedger:
    """Thread-safe cryptographic audit ledger."""

    GENESIS_HASH = "0" * 64

    def __init__(self) -> None:
        self._entries: List[AuditEntry] = []
        self._lock = threading.Lock()

    def _compute_hash(self, entry_dict: Dict[str, Any], prev_hash: str) -> str:
        # Create deterministic canonical representation
        payload = {
            "entry_id": entry_dict["entry_id"],
            "timestamp": entry_dict["timestamp"],
            "tenant_id": entry_dict["tenant_id"],
            "user_id": entry_dict["user_id"],
            "action": entry_dict["action"],
            "resource_type": entry_dict["resource_type"],
            "resource_id": entry_dict.get("resource_id"),
            "correlation_id": entry_dict.get("correlation_id"),
            "details": entry_dict.get("details", {}),
            "prev_hash": prev_hash,
        }
        canonical_str = json.dumps(payload, sort_keys=True)
        return hashlib.sha256(canonical_str.encode("utf-8")).hexdigest()

    def record_event(
        self,
        tenant_id: str,
        user_id: str,
        action: str,
        resource_type: str,
        resource_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        correlation_id: Optional[str] = None,
    ) -> AuditEntry:
        """Append a new tamper-evident audit record to the ledger."""
        with self._lock:
            prev_hash = self._entries[-1].entry_hash if self._entries else self.GENESIS_HASH
            entry_id = f"aud-{uuid.uuid4().hex}"
            now_iso = datetime.now(timezone.utc).isoformat()

            # Ensure all text in details is scrubbed of PHI
            clean_details: Dict[str, Any] = {}
            if details:
                for k, v in details.items():
                    if isinstance(v, str):
                        clean_details[k] = scrub_phi(v)
                    else:
                        clean_details[k] = v

            entry_dict: Dict[str, Any] = {
                "entry_id": entry_id,
                "timestamp": now_iso,
                "tenant_id": tenant_id,
                "user_id": user_id,
                "action": action,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "correlation_id": correlation_id,
                "details": clean_details,
            }

            entry_hash = self._compute_hash(entry_dict, prev_hash)

            entry = AuditEntry(
                entry_id=entry_id,
                timestamp=now_iso,
                tenant_id=tenant_id,
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                correlation_id=correlation_id,
                details=clean_details,
                prev_hash=prev_hash,
                entry_hash=entry_hash,
            )

            self._entries.append(entry)
            return entry

    def verify_integrity(self) -> bool:
        """Verify unbroken cryptographic chaining across the entire ledger."""
        with self._lock:
            if not self._entries:
                return True

            expected_prev = self.GENESIS_HASH
            for entry in self._entries:
                if entry.prev_hash != expected_prev:
                    return False
                computed_hash = self._compute_hash(entry.model_dump(), entry.prev_hash)
                if computed_hash != entry.entry_hash:
                    return False
                expected_prev = entry.entry_hash

            return True

    def get_entries(
        self,
        tenant_id: Optional[str] = None,
        limit: int = 50,
    ) -> List[AuditEntry]:
        """Retrieve audit entries filtered by tenant boundary."""
        with self._lock:
            if tenant_id:
                filtered = [e for e in self._entries if e.tenant_id == tenant_id]
            else:
                filtered = list(self._entries)
            return filtered[-limit:]

    def clear(self) -> None:
        """Clear ledger (test fixtures only)."""
        with self._lock:
            self._entries.clear()


# Global audit ledger singleton
audit_ledger = AuditLedger()
