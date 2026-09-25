"""Dijkstra shortest-path solver for non-negative weighted graphs."""

from __future__ import annotations

import heapq


def shortest_path(
    graph: dict[str, list[tuple[str, float]]], start: str, goal: str
) -> tuple[float, list[str]] | None:
    """Return `(distance, path)` from `start` to `goal`, or None if unreachable."""
    dist: dict[str, float] = {start: 0.0}
    prev: dict[str, str] = {}
    pq: list[tuple[float, str]] = [(0.0, start)]

    while pq:
        cur_dist, node = heapq.heappop(pq)
        if cur_dist > dist.get(node, float("inf")):
            continue
        if node == goal:
            path = [goal]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            path.reverse()
            return cur_dist, path
        for nxt, weight in graph.get(node, []):
            if weight < 0:
                raise ValueError("negative edge weight not supported")
            cand = cur_dist + weight
            if cand < dist.get(nxt, float("inf")):
                dist[nxt] = cand
                prev[nxt] = node
                heapq.heappush(pq, (cand, nxt))
    return None
