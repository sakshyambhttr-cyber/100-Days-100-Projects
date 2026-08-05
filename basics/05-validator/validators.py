"""Lightweight input validation helpers."""

from __future__ import annotations

import re

_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def validate_port(port: int) -> int:
    if not isinstance(port, int) or isinstance(port, bool) or not (1 <= port <= 65535):
        raise ValueError(f"invalid TCP/UDP port: {port!r}")
    return port


def validate_email(email: str) -> str:
    cleaned = email.strip()
    if not _EMAIL_RE.match(cleaned):
        raise ValueError(f"invalid email: {email!r}")
    return cleaned.lower()


def validate_range(value: float, minimum: float, maximum: float) -> float:
    if not (minimum <= value <= maximum):
        raise ValueError(f"{value} not in [{minimum}, {maximum}]")
    return value
