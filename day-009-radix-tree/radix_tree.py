"""Compact radix tree (Patricia trie) for string keys."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Generic, TypeVar

T = TypeVar("T")
D = TypeVar("D")


def _common_prefix_len(a: str, b: str) -> int:
    limit = min(len(a), len(b))
    for idx in range(limit):
        if a[idx] != b[idx]:
            return idx
    return limit


class _Node(Generic[T]):
    __slots__ = ("value", "has_value", "children")

    def __init__(self, value: T | None = None, has_value: bool = False) -> None:
        self.value: T | None = value
        self.has_value = has_value
        # Keyed by edge[0] since outgoing edges from a compressed node have distinct first chars.
        self.children: dict[str, tuple[str, _Node[T]]] = {}


class RadixTree(Generic[T]):
    def __init__(self) -> None:
        self._root: _Node[T] = _Node()
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key: object) -> bool:
        if not isinstance(key, str):
            return False
        node = self._find_node(key)
        return node is not None and node.has_value

    def __getitem__(self, key: str) -> T:
        if not isinstance(key, str):
            raise TypeError(f"key must be str, got {type(key).__name__}")
        node = self._find_node(key)
        if node is None or not node.has_value:
            raise KeyError(key)
        return node.value  # type: ignore[return-value]

    def __setitem__(self, key: str, value: T) -> None:
        self.insert(key, value)

    def insert(self, key: str, value: T) -> bool:
        if not isinstance(key, str):
            raise TypeError(f"key must be str, got {type(key).__name__}")

        if key == "":
            is_new = not self._root.has_value
            self._root.value = value
            self._root.has_value = True
            if is_new:
                self._size += 1
            return is_new

        node = self._root
        rest = key
        while rest:
            first = rest[0]
            entry = node.children.get(first)
            if entry is None:
                node.children[first] = (rest, _Node(value=value, has_value=True))
                self._size += 1
                return True

            edge, child = entry
            common = _common_prefix_len(edge, rest)
            if common == len(edge):
                if common == len(rest):
                    is_new = not child.has_value
                    child.value = value
                    child.has_value = True
                    if is_new:
                        self._size += 1
                    return is_new
                node = child
                rest = rest[common:]
                continue

            prefix = edge[:common]
            old_suffix = edge[common:]
            new_suffix = rest[common:]

            split: _Node[T] = _Node()
            split.children[old_suffix[0]] = (old_suffix, child)
            node.children[first] = (prefix, split)

            if new_suffix == "":
                split.value = value
                split.has_value = True
            else:
                split.children[new_suffix[0]] = (new_suffix, _Node(value=value, has_value=True))

            self._size += 1
            return True

        return False

    def get(self, key: str, default: D = None) -> T | D:
        if not isinstance(key, str):
            raise TypeError(f"key must be str, got {type(key).__name__}")
        node = self._find_node(key)
        if node is None or not node.has_value:
            return default
        return node.value  # type: ignore[return-value]

    def items(self) -> Iterator[tuple[str, T]]:
        yield from self._collect(self._root, "")

    def keys(self) -> Iterator[str]:
        for key, _ in self.items():
            yield key

    def node_count(self) -> int:
        count = 0
        stack = [self._root]
        while stack:
            current = stack.pop()
            count += 1
            for _, child in current.children.values():
                stack.append(child)
        return count

    def _find_node(self, key: str) -> _Node[T] | None:
        node = self._root
        rest = key
        while rest:
            entry = node.children.get(rest[0])
            if entry is None:
                return None
            edge, child = entry
            if not rest.startswith(edge):
                return None
            rest = rest[len(edge):]
            node = child
        return node

    def _collect(self, node: _Node[T], prefix: str) -> Iterator[tuple[str, T]]:
        if node.has_value:
            yield (prefix, node.value)  # type: ignore[misc]
        for first in sorted(node.children):
            edge, child = node.children[first]
            yield from self._collect(child, prefix + edge)
