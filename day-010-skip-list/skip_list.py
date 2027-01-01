"""Probabilistic skip list with ordered lookups, floor/ceiling queries, and range scans."""

from __future__ import annotations

from collections.abc import Iterator
import random
from typing import Any, Generic, Protocol, TypeVar


class Comparable(Protocol):
    def __lt__(self, other: Any, /) -> bool: ...
    def __le__(self, other: Any, /) -> bool: ...
    def __gt__(self, other: Any, /) -> bool: ...


K = TypeVar("K", bound=Comparable)
V = TypeVar("V")
D = TypeVar("D")


class _Node(Generic[K, V]):
    __slots__ = ("key", "value", "forward")

    def __init__(self, key: K, value: V, level: int) -> None:
        self.key: K = key
        self.value: V = value
        self.forward: list[_Node[K, V] | None] = [None] * level


class SkipList(Generic[K, V]):
    def __init__(self, *, max_level: int = 16, p: float = 0.5, seed: int | None = None) -> None:
        if max_level < 1:
            raise ValueError("max_level must be >= 1")
        if not (0.0 < p < 1.0):
            raise ValueError("p must be in (0.0, 1.0)")

        self._max_level = max_level
        self._p = p
        self._rng = random.Random(seed)
        self._level = 1
        self._size = 0
        self._head: _Node[K, V] = _Node(None, None, max_level)  # type: ignore[arg-type]

    def __len__(self) -> int:
        return self._size

    def __bool__(self) -> bool:
        return self._size > 0

    def __contains__(self, key: K) -> bool:
        node = self._find_ge(key)
        return node is not None and node.key == key

    def __getitem__(self, key: K) -> V:
        node = self._find_ge(key)
        if node is None or node.key != key:
            raise KeyError(key)
        return node.value

    def __setitem__(self, key: K, value: V) -> None:
        self.insert(key, value)

    def __delitem__(self, key: K) -> None:
        if not self.delete(key):
            raise KeyError(key)

    def _random_level(self) -> int:
        level = 1
        while level < self._max_level and self._rng.random() < self._p:
            level += 1
        return level

    def _find_ge(self, key: K) -> _Node[K, V] | None:
        node = self._head
        for lvl in range(self._level - 1, -1, -1):
            while (nxt := node.forward[lvl]) is not None and nxt.key < key:
                node = nxt
        return node.forward[0]

    def insert(self, key: K, value: V) -> bool:
        update: list[_Node[K, V]] = [self._head] * self._max_level
        node = self._head
        for lvl in range(self._level - 1, -1, -1):
            while (nxt := node.forward[lvl]) is not None and nxt.key < key:
                node = nxt
            update[lvl] = node

        candidate = update[0].forward[0]
        if candidate is not None and candidate.key == key:
            candidate.value = value
            return False

        new_level = self._random_level()
        if new_level > self._level:
            self._level = new_level

        new_node = _Node(key, value, new_level)
        for lvl in range(new_level):
            new_node.forward[lvl] = update[lvl].forward[lvl]
            update[lvl].forward[lvl] = new_node

        self._size += 1
        return True

    def get(self, key: K, default: D = None) -> V | D:
        node = self._find_ge(key)
        if node is None or node.key != key:
            return default
        return node.value

    def delete(self, key: K) -> bool:
        update: list[_Node[K, V]] = [self._head] * self._level
        node = self._head
        for lvl in range(self._level - 1, -1, -1):
            while (nxt := node.forward[lvl]) is not None and nxt.key < key:
                node = nxt
            update[lvl] = node

        target = update[0].forward[0]
        if target is None or target.key != key:
            return False

        for lvl in range(len(target.forward)):
            if update[lvl].forward[lvl] is target:
                update[lvl].forward[lvl] = target.forward[lvl]

        while self._level > 1 and self._head.forward[self._level - 1] is None:
            self._level -= 1

        self._size -= 1
        return True

    def min_item(self) -> tuple[K, V] | None:
        first = self._head.forward[0]
        if first is None:
            return None
        return (first.key, first.value)

    def max_item(self) -> tuple[K, V] | None:
        if self._size == 0:
            return None
        node = self._head
        for lvl in range(self._level - 1, -1, -1):
            while (nxt := node.forward[lvl]) is not None:
                node = nxt
        return (node.key, node.value)

    def pop_min(self) -> tuple[K, V]:
        first = self._head.forward[0]
        if first is None:
            raise KeyError("pop_min from empty SkipList")
        item = (first.key, first.value)
        for lvl in range(len(first.forward)):
            self._head.forward[lvl] = first.forward[lvl]
        while self._level > 1 and self._head.forward[self._level - 1] is None:
            self._level -= 1
        self._size -= 1
        return item

    def floor(self, key: K) -> tuple[K, V] | None:
        node = self._head
        for lvl in range(self._level - 1, -1, -1):
            while (nxt := node.forward[lvl]) is not None and nxt.key <= key:
                node = nxt
        if node is self._head:
            return None
        return (node.key, node.value)

    def ceiling(self, key: K) -> tuple[K, V] | None:
        node = self._find_ge(key)
        if node is None:
            return None
        return (node.key, node.value)

    def range_scan(
        self,
        start: K | None = None,
        end: K | None = None,
        *,
        inclusive_end: bool = False,
    ) -> Iterator[tuple[K, V]]:
        if start is not None and end is not None:
            if start > end or (start == end and not inclusive_end):
                return

        node = self._find_ge(start) if start is not None else self._head.forward[0]
        while node is not None:
            if end is not None:
                if inclusive_end:
                    if node.key > end:
                        break
                elif not (node.key < end):
                    break
            yield (node.key, node.value)
            node = node.forward[0]

    def items(self) -> Iterator[tuple[K, V]]:
        node = self._head.forward[0]
        while node is not None:
            yield (node.key, node.value)
            node = node.forward[0]

    def keys(self) -> Iterator[K]:
        for key, _ in self.items():
            yield key

    def values(self) -> Iterator[V]:
        for _, value in self.items():
            yield value

    def clear(self) -> None:
        self._head.forward = [None] * self._max_level
        self._level = 1
        self._size = 0
