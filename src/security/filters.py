from __future__ import annotations

import re
from typing import Any

SENSITIVE_PATTERNS = [
    r"\b\d{2,4}[- ]?\d{2,4}[- ]?\d{3,4}\b",  # phone-like patterns
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",  # email
    r"\bvisa\b",
    r"\baddress\b",
    r"\bphone\b",
    r"\bpostal code\b",
    r"\bzip code\b",
]


def _sanitize_text(value: str) -> str:
    sanitized = value
    for pattern in SENSITIVE_PATTERNS:
        sanitized = re.sub(pattern, "[REDACTED]", sanitized, flags=re.IGNORECASE)
    return sanitized


def sanitize_response(data: Any) -> Any:
    if isinstance(data, dict):
        return {k: sanitize_response(v) for k, v in data.items()}
    if isinstance(data, list):
        return [sanitize_response(v) for v in data]
    if isinstance(data, str):
        return _sanitize_text(data)
    return data
