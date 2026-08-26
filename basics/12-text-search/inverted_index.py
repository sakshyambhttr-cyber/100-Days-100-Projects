"""Simple inverted index for case-insensitive multi-term document lookup."""

from __future__ import annotations

from collections import defaultdict
import re

_WORD_RE = re.compile(r"[a-z0-9]+")


def _tokenize(text: str) -> set[str]:
    return set(_WORD_RE.findall(text.lower()))


class InvertedIndex:
    """Indexes string documents by ID and supports multi-word AND queries."""

    def __init__(self) -> None:
        self._postings: dict[str, set[str]] = defaultdict(set)

    def add(self, doc_id: str, content: str) -> None:
        for token in _tokenize(content):
            self._postings[token].add(doc_id)

    def search(self, query: str) -> list[str]:
        terms = _tokenize(query)
        if not terms:
            return []
        sets = [self._postings.get(term, set()) for term in terms]
        matches = set.intersection(*sets)
        return sorted(matches)
