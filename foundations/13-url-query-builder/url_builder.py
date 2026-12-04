"""Deterministic URL and query parameter builder."""

from __future__ import annotations

from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


def build_url(base_url: str, params: dict[str, str | int | bool | None] | None = None) -> str:
    """Merge and sort query parameters onto `base_url`."""
    parts = urlsplit(base_url)
    merged: dict[str, str] = dict(parse_qsl(parts.query, keep_blank_values=True))
    if params:
        for key, value in params.items():
            if value is None:
                merged.pop(key, None)
            elif isinstance(value, bool):
                merged[key] = "true" if value else "false"
            else:
                merged[key] = str(value)
    encoded = urlencode(sorted(merged.items()))
    return urlunsplit((parts.scheme, parts.netloc, parts.path, encoded, parts.fragment))
