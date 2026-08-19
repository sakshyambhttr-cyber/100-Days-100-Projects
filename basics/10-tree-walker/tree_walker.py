"""N-ary tree representation and traversal functions."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass
class TreeNode(Generic[T]):
    value: T
    children: list["TreeNode[T]"] = field(default_factory=list)


def preorder(root: TreeNode[T] | None) -> list[T]:
    if root is None:
        return []
    out = [root.value]
    for child in root.children:
        out.extend(preorder(child))
    return out


def level_order(root: TreeNode[T] | None) -> list[list[T]]:
    if root is None:
        return []
    levels: list[list[T]] = []
    q = deque([root])
    while q:
        level_vals: list[T] = []
        for _ in range(len(q)):
            node = q.popleft()
            level_vals.append(node.value)
            q.extend(node.children)
        levels.append(level_vals)
    return levels
