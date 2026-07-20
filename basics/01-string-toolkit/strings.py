"""String case conversion and word-wrapping helpers."""

from __future__ import annotations

import re
import textwrap


def to_snake_case(text: str) -> str:
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", text)
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s)
    return re.sub(r"[\s-]+", "_", s).strip("_").lower()


def to_camel_case(text: str) -> str:
    parts = [p for p in re.split(r"[\s_-]+", text.strip()) if p]
    if not parts:
        return ""
    return parts[0].lower() + "".join(p.capitalize() for p in parts[1:])


def wrap_lines(text: str, width: int = 72) -> list[str]:
    if width < 1:
        raise ValueError("width must be >= 1")
    return textwrap.wrap(text, width=width)
