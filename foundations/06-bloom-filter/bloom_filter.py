"""Space-efficient probabilistic Bloom filter."""

from __future__ import annotations

import hashlib
import math


class BloomFilter:
    """Probabilistic set membership test with zero false negatives."""

    def __init__(self, expected_items: int, false_positive_rate: float = 0.01) -> None:
        if expected_items <= 0 or not (0.0 < false_positive_rate < 1.0):
            raise ValueError("invalid bloom filter parameters")
        bit_count = int(-(expected_items * math.log(false_positive_rate)) / (math.log(2) ** 2))
        self.size = max(8, bit_count)
        self.hash_count = max(1, round((self.size / expected_items) * math.log(2)))
        self._bits = bytearray((self.size + 7) // 8)

    def _positions(self, item: str) -> list[int]:
        raw = item.encode("utf-8")
        h1 = int.from_bytes(hashlib.sha256(raw).digest()[:8], "big")
        h2 = int.from_bytes(hashlib.blake2b(raw, digest_size=8).digest(), "big") or 1
        return [(h1 + i * h2) % self.size for i in range(self.hash_count)]

    def add(self, item: str) -> None:
        for pos in self._positions(item):
            self._bits[pos // 8] |= 1 << (pos % 8)

    def __contains__(self, item: str) -> bool:
        return all((self._bits[pos // 8] & (1 << (pos % 8))) != 0 for pos in self._positions(item))
