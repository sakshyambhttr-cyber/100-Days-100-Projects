"""Prefix tree (Trie) with frequency-ranked autocomplete."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TrieNode:
    children: dict[str, "TrieNode"] = field(default_factory=dict)
    is_end: bool = False
    weight: int = 0


class AutocompleteTrie:
    """Trie supporting insertion, exact lookup, and top-k prefix suggestions."""

    def __init__(self) -> None:
        self.root = TrieNode()

    def insert(self, word: str, weight: int = 1) -> None:
        if not word:
            raise ValueError("word must be non-empty")
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.is_end = True
        node.weight += weight

    def contains(self, word: str) -> bool:
        node = self._traverse(word)
        return bool(node and node.is_end)

    def suggest(self, prefix: str, limit: int = 5) -> list[str]:
        node = self._traverse(prefix)
        if not node or limit <= 0:
            return []
        matches: list[tuple[int, str]] = []
        self._collect(node, prefix, matches)
        matches.sort(key=lambda item: (-item[0], item[1]))
        return [word for _, word in matches[:limit]]

    def _traverse(self, text: str) -> TrieNode | None:
        node = self.root
        for ch in text:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def _collect(self, node: TrieNode, prefix: str, out: list[tuple[int, str]]) -> None:
        if node.is_end:
            out.append((node.weight, prefix))
        for ch, child in node.children.items():
            self._collect(child, prefix + ch, out)
