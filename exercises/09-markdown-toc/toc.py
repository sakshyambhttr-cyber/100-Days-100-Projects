"""Generate a Markdown table of contents while ignoring fenced code blocks."""

from __future__ import annotations

from collections import Counter
import re

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def _anchor_slug(title: str) -> str:
    cleaned = re.sub(r"[^a-z0-9\s-]", "", title.lower()).strip()
    return re.sub(r"\s+", "-", cleaned)


def generate_toc(markdown_text: str, max_depth: int = 3) -> list[str]:
    """Return Markdown list items linking to headings up to `max_depth`."""
    in_fence = False
    seen: Counter[str] = Counter()
    lines: list[str] = []

    for raw in markdown_text.splitlines():
        stripped = raw.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = _HEADING_RE.match(stripped)
        if not match:
            continue
        level = len(match.group(1))
        if level > max_depth:
            continue
        title = match.group(2)
        base = _anchor_slug(title)
        suffix = f"-{seen[base]}" if seen[base] else ""
        seen[base] += 1
        indent = "  " * (level - 1)
        lines.append(f"{indent}- [{title}](#{base}{suffix})")
    return lines
