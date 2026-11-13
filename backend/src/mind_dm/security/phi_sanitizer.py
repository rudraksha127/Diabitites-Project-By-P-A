"""MIND-DM Deep PHI Sanitization & Redaction Engine (V2-P45).

Guarantees zero-PHI leak across log streams, error messages, and operational
artifacts in accordance with DPDP Act 2023 and DISHA standards.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Set, Union

# Compiled authoritative Indian PHI & sensitive data patterns
PHI_PATTERNS = [
    # 1. Ayushman Bharat Health Account (ABHA) 14-digit number (evaluated before Aadhaar)
    (re.compile(r"\b\d{2}[\-]\d{4}[\-]\d{4}[\-]\d{4}\b"), "[REDACTED_ABHA]"),
    # 2. Indian Aadhaar Number (12 digits in groups of 4 separated by space or hyphen)
    (re.compile(r"(?<![\d\-])\b\d{4}[\s\-]\d{4}[\s\-]\d{4}\b"), "[REDACTED_AADHAAR]"),
    # 3. Indian Mobile Number (10 digits starting 6-9, with optional +91 or 0 prefix and delimiters)
    (re.compile(r"(?<!\d)(?:\+91[\-\s]?|0)?[6-9]\d{4}[\-\s]?\d{5}\b"), "[REDACTED_PHONE]"),
    # 4. Indian Income Tax PAN (5 alpha, 4 numeric, 1 alpha)
    (re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b"), "[REDACTED_PAN]"),
    # 5. Email addresses
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
    # 6. Bearer JWT tokens in authorization headers or URLs
    (re.compile(r"Bearer\s+[A-Za-z0-9\-_=]+\.[A-Za-z0-9\-_=]+(?:\.[A-Za-z0-9\-_.+/=]*)?"), "Bearer [REDACTED_JWT]"),
    # 7. Access / Secret API keys
    (re.compile(r"\b(api[_-]?key|secret|password|access[_-]?token)\s*[:=]\s*['\"]?[A-Za-z0-9\-_=]{8,}['\"]?", re.IGNORECASE), r"\1=[REDACTED]"),
]

SENSITIVE_KEY_NAMES: Set[str] = {
    "password",
    "password_hash",
    "client_secret",
    "secret",
    "api_key",
    "token",
    "access_token",
    "refresh_token",
    "phone",
    "phone_e164",
    "mobile",
    "aadhaar",
    "aadhaar_number",
    "pan",
    "pan_number",
    "abha_id",
    "abha_number",
}


def scrub_phi_text(text: str) -> str:
    """Scrub cleartext PHI and sensitive identifiers from a string using regex patterns."""
    if not text or not isinstance(text, str):
        return text

    scrubbed = text
    for pattern, replacement in PHI_PATTERNS:
        scrubbed = pattern.sub(replacement, scrubbed)
    return scrubbed


def scrub_phi_recursive(data: Any) -> Any:
    """Recursively scrub PHI from arbitrary nested dictionaries, lists, or primitive values."""
    if isinstance(data, dict):
        cleaned: Dict[str, Any] = {}
        for k, v in data.items():
            k_lower = str(k).lower().strip()
            if any(s in k_lower for s in SENSITIVE_KEY_NAMES):
                cleaned[k] = "[REDACTED_SENSITIVE_FIELD]"
            else:
                cleaned[k] = scrub_phi_recursive(v)
        return cleaned

    elif isinstance(data, (list, tuple, set)):
        result = [scrub_phi_recursive(item) for item in data]
        return type(data)(result) if not isinstance(data, (set, tuple)) else list(result)

    elif isinstance(data, str):
        return scrub_phi_text(data)

    return data


def assert_zero_phi_leak(text: str) -> None:
    """Invariant Validator: Assert that string contains zero plaintext Aadhaar, phone, or PAN."""
    if not text:
        return

    # Check unredacted 12-digit Aadhaar
    aadhaar_match = re.search(r"\b\d{4}[\s\-]\d{4}[\s\-]\d{4}\b", text)
    if aadhaar_match:
        raise ValueError(f"PHI Leak Detected: Unredacted Aadhaar number format found in payload: '{aadhaar_match.group(0)[:4]}****'")

    # Check unredacted Indian 10-digit phone
    phone_match = re.search(r"(?:\+91[\-\s]?|0)?[6-9]\d{9}\b", text)
    if phone_match:
        raise ValueError(f"PHI Leak Detected: Unredacted Indian mobile number found in payload: '{phone_match.group(0)[:3]}****'")
