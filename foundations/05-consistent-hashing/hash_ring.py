"""Consistent hashing ring with virtual nodes."""

from __future__ import annotations

from bisect import bisect_right, insort
import hashlib


def _hash_key(value: str) -> int:
    digest = hashlib.sha256(value.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


class ConsistentHashRing:
    """Maps string keys onto nodes while minimizing remapping on topology changes."""

    def __init__(self, replicas: int = 64) -> None:
        if replicas < 1:
            raise ValueError("replicas must be >= 1")
        self.replicas = replicas
        self._ring: list[int] = []
        self._owners: dict[int, str] = {}
        self._nodes: set[str] = set()

    def add_node(self, node: str) -> None:
        if node in self._nodes:
            return
        self._nodes.add(node)
        for idx in range(self.replicas):
            pos = _hash_key(f"{node}#{idx}")
            while pos in self._owners:
                pos += 1
            self._owners[pos] = node
            insort(self._ring, pos)

    def remove_node(self, node: str) -> None:
        if node not in self._nodes:
            return
        self._nodes.remove(node)
        to_remove = {pos for pos, owner in self._owners.items() if owner == node}
        for pos in to_remove:
            del self._owners[pos]
        self._ring = [pos for pos in self._ring if pos not in to_remove]

    def get_node(self, key: str) -> str | None:
        if not self._ring:
            return None
        pos = _hash_key(key)
        idx = bisect_right(self._ring, pos)
        if idx == len(self._ring):
            idx = 0
        return self._owners[self._ring[idx]]
