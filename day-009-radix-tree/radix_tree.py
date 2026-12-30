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

    def __delitem__(self, key: str) -> None:
        if not self.delete(key):
            raise KeyError(key)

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

    def delete(self, key: str) -> bool:
        if not isinstance(key, str):
            raise TypeError(f"key must be str, got {type(key).__name__}")

        if key == "":
            if not self._root.has_value:
                return False
            self._root.has_value = False
            self._root.value = None
            self._size -= 1
            return True

        node = self._root
        rest = key
        path: list[tuple[_Node[T], str, str, _Node[T]]] = []
        while rest:
            first = rest[0]
            entry = node.children.get(first)
            if entry is None:
                return False
            edge, child = entry
            if not rest.startswith(edge):
                return False
            path.append((node, first, edge, child))
            rest = rest[len(edge):]
            node = child

        if not node.has_value:
            return False

        node.has_value = False
        node.value = None
        self._size -= 1

        # Compact dangling or single-child branch nodes back into compressed edges.
        for parent, first, edge, child in reversed(path):
            if not child.has_value and not child.children:
                del parent.children[first]
            elif not child.has_value and len(child.children) == 1:
                sub_edge, grandchild = next(iter(child.children.values()))
                parent.children[first] = (edge + sub_edge, grandchild)
            else:
                break

        return True

    def longest_prefix(self, key: str) -> tuple[str, T] | None:
        if not isinstance(key, str):
            raise TypeError(f"key must be str, got {type(key).__name__}")

        best: tuple[str, T] | None = None
        if self._root.has_value:
            best = ("", self._root.value)  # type: ignore[assignment]

        node = self._root
        rest = key
        matched_len = 0
        while rest:
            entry = node.children.get(rest[0])
            if entry is None:
                break
            edge, child = entry
            if not rest.startswith(edge):
                break
            matched_len += len(edge)
            rest = rest[len(edge):]
            node = child
            if node.has_value:
                best = (key[:matched_len], node.value)  # type: ignore[assignment]
        return best

    def prefix_items(self, prefix: str) -> list[tuple[str, T]]:
        if not isinstance(prefix, str):
            raise TypeError(f"prefix must be str, got {type(prefix).__name__}")

        node = self._root
        rest = prefix
        acc_prefix = ""
        while rest:
            entry = node.children.get(rest[0])
            if entry is None:
                return []
            edge, child = entry
            if edge.startswith(rest):
                acc_prefix += edge
                node = child
                break
            if rest.startswith(edge):
                acc_prefix += edge
                rest = rest[len(edge):]
                node = child
                continue
            return []

        return list(self._collect(node, acc_prefix))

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
