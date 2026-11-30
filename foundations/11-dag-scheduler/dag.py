"""Directed Acyclic Graph (DAG) topological sorting utility."""

from __future__ import annotations

from collections import deque


class CycleError(ValueError):
    """Raised when a dependency graph contains a cycle."""


def resolve_execution_order(dependencies: dict[str, list[str]]) -> list[str]:
    """Return a valid execution order where dependencies appear before dependents."""
    in_degree: dict[str, int] = {}
    dependents: dict[str, list[str]] = {}

    for node, deps in dependencies.items():
        in_degree.setdefault(node, 0)
        dependents.setdefault(node, [])
        for dep in deps:
            in_degree.setdefault(dep, 0)
            dependents.setdefault(dep, []).append(node)
            in_degree[node] += 1

    queue = deque(sorted(node for node, deg in in_degree.items() if deg == 0))
    order: list[str] = []

    while queue:
        current = queue.popleft()
        order.append(current)
        for nxt in sorted(dependents[current]):
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                queue.append(nxt)

    if len(order) != len(in_degree):
        raise CycleError("dependency graph contains a cycle")
    return order
