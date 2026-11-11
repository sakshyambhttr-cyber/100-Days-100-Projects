"""O(1) Least Recently Used (LRU) cache with basic hit/miss metrics."""

from __future__ import annotations

from collections import OrderedDict
from typing import Generic, Optional, TypeVar

K = TypeVar("K")
V = TypeVar("V")


class LRUCache(Generic[K, V]):
    """Fixed-capacity LRU cache using an ordered dictionary."""

    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self._store: OrderedDict[K, V] = OrderedDict()
        self.hits = 0
        self.misses = 0

    def get(self, key: K) -> Optional[V]:
        if key not in self._store:
            self.misses += 1
            return None
        self.hits += 1
        self._store.move_to_end(key)
        return self._store[key]

    def peek(self, key: K) -> Optional[V]:
        """Return value without updating recency or metrics."""
        return self._store.get(key)

    def put(self, key: K, value: V) -> Optional[tuple[K, V]]:
        evicted: Optional[tuple[K, V]] = None
        if key in self._store:
            self._store.move_to_end(key)
        elif len(self._store) >= self.capacity:
            evicted = self._store.popitem(last=False)
        self._store[key] = value
        return evicted

    def delete(self, key: K) -> bool:
        return self._store.pop(key, None) is not None

    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return self.hits / total if total else 0.0

    def __len__(self) -> int:
        return len(self._store)

    def __contains__(self, key: object) -> bool:
        return key in self._store
