"""Parse logfmt (`key=value key2="quoted value"`) structured log lines."""

from __future__ import annotations

import re

_PAIR_RE = re.compile(r'([A-Za-z0-9_.-]+)=("([^"]*)"|(\S+))')


def parse_logfmt(line: str) -> dict[str, str]:
    """Extract key/value pairs from a single logfmt line."""
    record: dict[str, str] = {}
    for match in _PAIR_RE.finditer(line):
        key = match.group(1)
        val = match.group(3) if match.group(3) is not None else match.group(4)
        record[key] = val
    return record
