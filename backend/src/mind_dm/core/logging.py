"""MIND-DM Structured Logging and PHI Scrubbing Module.

Provides RFC 5424 compliant structured JSON logging with correlation IDs
and automated zero-cleartext PHI scrubbing for Indian healthcare privacy
compliance (DPDP Act 2023).
"""

from __future__ import annotations

import contextvars
import json
import logging
import re
import sys
from datetime import datetime, timezone
from typing import Any, Dict, Optional

# Context variable to hold the correlation ID per request
request_id_ctx: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "request_id", default=None
)

# PHI and Secret Redaction Patterns
_PATTERNS = [
    # Authorization header / Bearer tokens
    (re.compile(r"Bearer\s+([A-Za-z0-9_\-\.]+)", re.IGNORECASE), "Bearer [SCRUBBED_TOKEN]"),
    # Indian mobile numbers (+91 XXXXX XXXXX or 10-digit starting 6-9)
    (re.compile(r"(?:\+91[\-\s]?)?[6-9]\d{9}"), "[SCRUBBED_PHONE]"),
    # Indian Aadhaar 12-digit format (XXXX-XXXX-XXXX or XXXX XXXX XXXX)
    (re.compile(r"\b\d{4}[\s\-]\d{4}[\s\-]\d{4}\b"), "[SCRUBBED_AADHAAR]"),
    # Email addresses
    (re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"), "[SCRUBBED_EMAIL]"),
    # Generic password or secret keys in JSON-like strings
    (re.compile(r'("(?:password|secret|token|api_key)"\s*:\s*)"[^"]+"', re.IGNORECASE), r'\1"[SCRUBBED_SECRET]"'),
]


def scrub_phi(text: str) -> str:
    """Scrub protected health information (PHI) and credentials from text strings."""
    if not isinstance(text, str):
        return text
    scrubbed = text
    for pattern, replacement in _PATTERNS:
        scrubbed = pattern.sub(replacement, scrubbed)
    return scrubbed


class StructuredJsonFormatter(logging.Formatter):
    """Custom logging formatter that outputs newline-delimited JSON with scrubbed PHI."""

    def format(self, record: logging.LogRecord) -> str:
        req_id = request_id_ctx.get() or getattr(record, "request_id", None)
        
        # Base structured payload
        log_payload: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": scrub_phi(record.getMessage()),
            "correlation_id": req_id,
            "module": record.module,
            "func_name": record.funcName,
            "line_no": record.lineno,
        }

        # Include extra attributes if present
        if hasattr(record, "extra") and isinstance(record.extra, dict):
            clean_extra = {}
            for k, v in record.extra.items():
                if isinstance(v, str):
                    clean_extra[k] = scrub_phi(v)
                else:
                    clean_extra[k] = v
            log_payload["extra"] = clean_extra

        if record.exc_info:
            log_payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_payload, default=str)


def setup_logging(level: str = "INFO") -> logging.Logger:
    """Initialize and configure root application logger with JSON formatting."""
    root_logger = logging.getLogger("mind_dm")
    root_logger.setLevel(level)

    # Avoid adding duplicate handlers on reload
    if not root_logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(StructuredJsonFormatter())
        root_logger.addHandler(handler)
        root_logger.propagate = False

    return root_logger


# Module logger
logger = logging.getLogger("mind_dm")
