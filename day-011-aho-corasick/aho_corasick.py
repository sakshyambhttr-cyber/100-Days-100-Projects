"""Aho-Corasick multi-pattern string matching automaton."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class Match(Generic[T]):
    start: int
    end: int
    pattern: str
    value: T


class _Node(Generic[T]):
    __slots__ = ("children", "fail", "dict_link", "output")

    def __init__(self) -> None:
        self.children: dict[str, int] = {}
        self.fail: int = 0
        self.dict_link: int = 0
        self.output: tuple[str, T] | None = None


class AhoCorasick(Generic[T]):
    def __init__(
        self,
        patterns: Iterable[str] | Mapping[str, T] | None = None,
    ) -> None:
        self._nodes: list[_Node[T]] = [_Node()]
        self._patterns: dict[str, T] = {}
        self._built = True

        if patterns is not None:
            if isinstance(patterns, Mapping):
                for pat, val in patterns.items():
                    self.add(pat, val)
            else:
                for pat in patterns:
                    self.add(pat)

    def __len__(self) -> int:
        return len(self._patterns)

    def __contains__(self, pattern: str) -> bool:
        return pattern in self._patterns

    def add(self, pattern: str, value: T | None = None) -> None:
        if not pattern:
            raise ValueError("pattern must be non-empty")

        stored = pattern if value is None else value
        state = 0
        for ch in pattern:
            nxt = self._nodes[state].children.get(ch)
            if nxt is None:
                nxt = len(self._nodes)
                self._nodes[state].children[ch] = nxt
                self._nodes.append(_Node())
            state = nxt

        self._nodes[state].output = (pattern, stored)  # type: ignore[assignment]
        self._patterns[pattern] = stored  # type: ignore[assignment]
        self._built = False

    def build(self) -> None:
        if self._built:
            return

        queue: deque[int] = deque()
        root = self._nodes[0]
        for nxt in root.children.values():
            self._nodes[nxt].fail = 0
            self._nodes[nxt].dict_link = 0
            queue.append(nxt)

        while queue:
            u = queue.popleft()
            for ch, v in self._nodes[u].children.items():
                f = self._nodes[u].fail
                while f != 0 and ch not in self._nodes[f].children:
                    f = self._nodes[f].fail
                fail_state = self._nodes[f].children.get(ch, 0)
                self._nodes[v].fail = fail_state
                self._nodes[v].dict_link = (
                    fail_state
                    if self._nodes[fail_state].output is not None
                    else self._nodes[fail_state].dict_link
                )
                queue.append(v)

        self._built = True

    def iter_matches(self, text: str) -> Iterator[Match[T]]:
        if not self._patterns or not text:
            return
        if not self._built:
            self.build()

        state = 0
        nodes = self._nodes
        for i, ch in enumerate(text):
            while state != 0 and ch not in nodes[state].children:
                state = nodes[state].fail
            state = nodes[state].children.get(ch, 0)

            cur = state if nodes[state].output is not None else nodes[state].dict_link
            end = i + 1
            while cur != 0:
                out = nodes[cur].output
                if out is not None:
                    pattern, value = out
                    yield Match(
                        start=end - len(pattern),
                        end=end,
                        pattern=pattern,
                        value=value,
                    )
                cur = nodes[cur].dict_link

    def find_all(self, text: str, *, allow_overlaps: bool = True) -> list[Match[T]]:
        matches = list(self.iter_matches(text))
        if allow_overlaps or len(matches) <= 1:
            return matches

        # Leftmost-longest selection resolves overlaps deterministically.
        matches.sort(key=lambda m: (m.start, -(m.end - m.start)))
        selected: list[Match[T]] = []
        cursor = 0
        for match in matches:
            if match.start >= cursor:
                selected.append(match)
                cursor = match.end
        return selected

    def contains_any(self, text: str) -> bool:
        return next(self.iter_matches(text), None) is not None

    def replace_all(
        self,
        text: str,
        replacer: str | Callable[[Match[T]], str],
    ) -> str:
        matches = self.find_all(text, allow_overlaps=False)
        if not matches:
            return text

        parts: list[str] = []
        cursor = 0
        for match in matches:
            if match.start > cursor:
                parts.append(text[cursor:match.start])
            parts.append(replacer(match) if callable(replacer) else replacer)
            cursor = match.end
        if cursor < len(text):
            parts.append(text[cursor:])
        return "".join(parts)
