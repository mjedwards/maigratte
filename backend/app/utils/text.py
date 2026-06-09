from __future__ import annotations

import html
import re

_TAG_RE = re.compile(r"<[^>]+>")
_WHITESPACE_RE = re.compile(r"\s+")


def plain_text(value: str | None) -> str | None:
    if value is None:
        return None

    normalized = html.unescape(value)
    normalized = _TAG_RE.sub(" ", normalized)
    normalized = _WHITESPACE_RE.sub(" ", normalized).strip()
    return normalized or None
