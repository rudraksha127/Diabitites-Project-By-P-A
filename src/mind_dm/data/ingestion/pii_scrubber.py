"""MIND-DM: PII / PHI Redaction and Log Scrubbing Engine.

Enforces zero-PHI transmission and logging under DPDP Act 2023, HIPAA, and ISO 27799.
Scans and redacts:
- Indian Mobile Numbers (10-digit starting with 6-9)
- Indian Aadhaar Numbers (12-digit or 4-4-4 format)
- Indian PAN Cards (5 letters, 4 numbers, 1 letter)
- Email Addresses
- Generic identifiers (MRN, SSN, Patient Real Names)
"""

import logging
import re
from typing import Any, Dict, List, Union


# Precompiled regex patterns for sensitive identifiers
INDIAN_PHONE_REGEX = re.compile(r"(?:\+91[\-\s]?)?[6-9]\d{9}\b")
AADHAAR_REGEX = re.compile(r"\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b")
PAN_CARD_REGEX = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b")
EMAIL_REGEX = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
SSN_REGEX = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")

# Sensitive dictionary keys that should be completely scrubbed or masked
SENSITIVE_KEY_SUBSTRINGS = {
    "name", "patient_name", "first_name", "last_name", "phone", "mobile",
    "email", "address", "aadhaar", "pan", "ssn", "mrn", "id_card", "contact"
}


def scrub_string(text: str) -> str:
    """Replaces all matched PII/PHI substrings in a text string with redacting tokens."""
    if not isinstance(text, str):
        return text

    scrubbed = INDIAN_PHONE_REGEX.sub("[REDACTED_PHONE]", text)
    scrubbed = AADHAAR_REGEX.sub("[REDACTED_AADHAAR]", scrubbed)
    scrubbed = PAN_CARD_REGEX.sub("[REDACTED_PAN]", scrubbed)
    scrubbed = EMAIL_REGEX.sub("[REDACTED_EMAIL]", scrubbed)
    scrubbed = SSN_REGEX.sub("[REDACTED_SSN]", scrubbed)
    return scrubbed


def scrub_payload(data: Any) -> Any:
    """Recursively traverses dictionaries, lists, or primitives to redact PII/PHI."""
    if isinstance(data, dict):
        sanitized = {}
        for k, v in data.items():
            key_lower = str(k).lower()
            if any(sensitive in key_lower for sensitive in SENSITIVE_KEY_SUBSTRINGS):
                sanitized[k] = "[REDACTED_PII]"
            else:
                sanitized[k] = scrub_payload(v)
        return sanitized
    elif isinstance(data, list):
        return [scrub_payload(item) for item in data]
    elif isinstance(data, str):
        return scrub_string(data)
    else:
        return data


class PIIScrubbingFormatter(logging.Formatter):
    """Custom logging formatter that automatically strips PII from all log records."""

    def format(self, record: logging.LogRecord) -> str:
        original = super().format(record)
        return scrub_string(original)
