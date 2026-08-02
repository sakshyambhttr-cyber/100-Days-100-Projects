"""Graph traversal utilities: unweighted BFS and directed cycle detection."""

from __future__ import annotations

from collections import deque


def bfs_shortest_path(graph: dict[str, list[str]], start: str, goal: str) -> list[str] | None:
    if start == goal:
        return [start]
    seen = {start}
    queue = deque([[start]])
    while queue:
        path = queue.popleft()
        for nxt in graph.get(path[-1], []):
            if nxt == goal:
                return path + [nxt]
            if nxt not in seen:
                seen.add(nxt)
                queue.append(path + [nxt])
    return None


def has_directed_cycle(graph: dict[str, list[str]]) -> bool:
    state: dict[str, int] = {}  # 0=visiting, 1=done

    def dfs(node: str) -> bool:
        state[node] = 0
        for nxt in graph.get(node, []):
            nxt_state = state.get(nxt)
            if nxt_state == 0:
                return True
            if nxt_state is None and dfs(nxt):
                return True
        state[node] = 1
        return False

    return any(state.get(node) is None and dfs(node) for node in graph)
