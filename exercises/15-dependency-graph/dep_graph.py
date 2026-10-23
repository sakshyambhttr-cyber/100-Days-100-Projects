"""Query transitive dependencies and downstream impact in package graphs."""

from __future__ import annotations

from collections import deque


def transitive_dependencies(graph: dict[str, list[str]], root: str) -> list[str]:
    """Return sorted unique transitive dependencies of `root`."""
    seen: set[str] = set()
    queue = deque(graph.get(root, []))
    while queue:
        dep = queue.popleft()
        if dep in seen or dep == root:
            continue
        seen.add(dep)
        queue.extend(graph.get(dep, []))
    return sorted(seen)


def impacted_packages(graph: dict[str, list[str]], target: str) -> list[str]:
    """Return sorted packages that directly or transitively depend on `target`."""
    reverse: dict[str, list[str]] = {}
    for pkg, deps in graph.items():
        for dep in deps:
            reverse.setdefault(dep, []).append(pkg)

    seen: set[str] = set()
    queue = deque(reverse.get(target, []))
    while queue:
        pkg = queue.popleft()
        if pkg in seen or pkg == target:
            continue
        seen.add(pkg)
        queue.extend(reverse.get(pkg, []))
    return sorted(seen)
