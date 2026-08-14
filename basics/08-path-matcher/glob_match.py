"""POSIX-style path glob matching with `*`, `?`, and `**`."""

from __future__ import annotations

import fnmatch


def match_path(pattern: str, path: str) -> bool:
    """Match a slash-separated path against a glob pattern."""
    pat_parts = [p for p in pattern.strip("/").split("/") if p]
    path_parts = [p for p in path.strip("/").split("/") if p]
    return _match_parts(pat_parts, path_parts)


def _match_parts(pat: list[str], path: list[str]) -> bool:
    if not pat:
        return not path
    if pat[0] == "**":
        if _match_parts(pat[1:], path):
            return True
        return bool(path) and _match_parts(pat, path[1:])
    if not path:
        return False
    return fnmatch.fnmatchcase(path[0], pat[0]) and _match_parts(pat[1:], path[1:])
