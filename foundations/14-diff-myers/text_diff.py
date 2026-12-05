"""Line-level unified diff and change statistics helper."""

from __future__ import annotations

import difflib


def unified_diff_summary(
    before: str,
    after: str,
    fromfile: str = "before.txt",
    tofile: str = "after.txt",
) -> tuple[str, dict[str, int]]:
    """Compute unified diff text along with added and removed line counts."""
    diff_lines = list(
        difflib.unified_diff(
            before.splitlines(),
            after.splitlines(),
            fromfile=fromfile,
            tofile=tofile,
            lineterm="",
        )
    )
    added = sum(1 for ln in diff_lines if ln.startswith("+") and not ln.startswith("+++"))
    removed = sum(1 for ln in diff_lines if ln.startswith("-") and not ln.startswith("---"))
    return "\n".join(diff_lines), {"added": added, "removed": removed}
