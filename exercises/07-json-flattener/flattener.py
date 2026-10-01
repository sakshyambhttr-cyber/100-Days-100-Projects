"""Flatten and unflatten nested dictionaries using dotted key paths."""

from __future__ import annotations

from typing import Any


def flatten_dict(data: dict[str, Any], sep: str = ".", _prefix: str = "") -> dict[str, Any]:
    """Flatten nested dictionaries into single-level dotted keys."""
    out: dict[str, Any] = {}
    for key, value in data.items():
        full_key = f"{_prefix}{sep}{key}" if _prefix else key
        if isinstance(value, dict) and value:
            out.update(flatten_dict(value, sep=sep, _prefix=full_key))
        else:
            out[full_key] = value
    return out


def unflatten_dict(flat: dict[str, Any], sep: str = ".") -> dict[str, Any]:
    """Reconstruct a nested dictionary from dotted keys."""
    root: dict[str, Any] = {}
    for compound_key, value in flat.items():
        parts = compound_key.split(sep)
        cur = root
        for part in parts[:-1]:
            cur = cur.setdefault(part, {})
        cur[parts[-1]] = value
    return root
