"""Convert arbitrary Unicode titles into clean URL slugs."""

from __future__ import annotations

import re
import unicodedata


def slugify(text: str, max_length: int = 64) -> str:
    """Normalize text to lowercase ASCII hyphen-separated slug."""
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii").lower()
    collapsed = re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-")
    if len(collapsed) <= max_length:
        return collapsed
    return collapsed[:max_length].rstrip("-")
