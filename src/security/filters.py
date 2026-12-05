"""Last-line safety net: mask contact details before data leaves the server.

The real protection is keeping personal data out of data/public and
rag_documents in the first place (see CLAUDE.md). This filter only catches
text that *looks like* an email address or a phone number, so ordinary words
such as "IP address" or "visa" are left alone.
"""

from __future__ import annotations

import re
from typing import Any

REDACTED = "[REDACTED]"

_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

# Phone-number candidates: start with "+" (international) or "0" (local trunk
# prefix, as in Australia and Japan), then digits with optional spaces,
# hyphens or brackets. A candidate counts only if it has 9-13 digits, so years
# ("2016 - 2020"), versions and scores are not touched.
_PHONE_CANDIDATE = re.compile(r"(?<![\w.])(?:\+|0)[\d\s()\-]{7,}\d(?![\w.])")


def _mask_phone(match: re.Match[str]) -> str:
    digits = sum(ch.isdigit() for ch in match.group(0))
    return REDACTED if 9 <= digits <= 13 else match.group(0)


def _sanitize_text(value: str) -> str:
    value = _EMAIL.sub(REDACTED, value)
    return _PHONE_CANDIDATE.sub(_mask_phone, value)


def sanitize_response(data: Any) -> Any:
    """Apply the filter to every string inside dicts and lists."""
    if isinstance(data, dict):
        return {k: sanitize_response(v) for k, v in data.items()}
    if isinstance(data, list):
        return [sanitize_response(v) for v in data]
    if isinstance(data, str):
        return _sanitize_text(data)
    return data
