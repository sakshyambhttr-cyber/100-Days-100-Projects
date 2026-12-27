"""Probabilistic Cuckoo filter supporting insertion, lookup, deletion, and kick rollback."""

from __future__ import annotations

import hashlib
import random
from typing import Union

ItemLike = Union[bytes, bytearray, str]


def _encode_item(item: ItemLike) -> bytes:
    if isinstance(item, bytes):
        return b"b:" + item
    if isinstance(item, bytearray):
        return b"b:" + bytes(item)
    if isinstance(item, str):
        return b"s:" + item.encode("utf-8")
    raise TypeError(f"unsupported item type: {type(item).__name__}")


class CuckooFilter:
    def __init__(
        self,
        capacity: int = 1024,
        *,
        bucket_size: int = 4,
        fingerprint_bits: int = 16,
        max_kicks: int = 500,
        seed: int | None = None,
    ) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        if bucket_size < 1:
            raise ValueError("bucket_size must be at least 1")
        if not 4 <= fingerprint_bits <= 32:
            raise ValueError("fingerprint_bits must be between 4 and 32")
        if max_kicks < 1:
            raise ValueError("max_kicks must be at least 1")

        min_buckets = max(1, (capacity + bucket_size - 1) // bucket_size)
        self._num_buckets = 1 << (min_buckets - 1).bit_length()
        self._bucket_mask = self._num_buckets - 1
        self._bucket_size = bucket_size
        self._fingerprint_bits = fingerprint_bits
        self._fp_mask = (1 << fingerprint_bits) - 1
        self._max_kicks = max_kicks
        self._rng = random.Random(seed)
        self._buckets: list[list[int]] = [[] for _ in range(self._num_buckets)]
        self._count = 0

    @property
    def capacity(self) -> int:
        return self._num_buckets * self._bucket_size

    @property
    def num_buckets(self) -> int:
        return self._num_buckets

    @property
    def bucket_size(self) -> int:
        return self._bucket_size

    @property
    def fingerprint_bits(self) -> int:
        return self._fingerprint_bits

    @property
    def load_factor(self) -> float:
        return self._count / self.capacity

    def __len__(self) -> int:
        return self._count

    def __contains__(self, item: object) -> bool:
        if not isinstance(item, (bytes, bytearray, str)):
            return False
        return self.contains(item)

    def _index_and_fingerprint(self, item: ItemLike) -> tuple[int, int]:
        raw = _encode_item(item)
        digest = hashlib.blake2b(raw, digest_size=16).digest()
        index = int.from_bytes(digest[:8], "little") & self._bucket_mask
        fp = int.from_bytes(digest[8:], "little") & self._fp_mask
        return index, (fp if fp != 0 else 1)

    def _alt_index(self, index: int, fp: int) -> int:
        digest = hashlib.blake2b(
            fp.to_bytes(4, "little"), digest_size=8, person=b"cf_alt"
        ).digest()
        offset = int.from_bytes(digest, "little") & self._bucket_mask
        # Keep offset non-zero when multiple buckets exist; remains self-inverse under XOR.
        if self._num_buckets > 1 and offset == 0:
            offset = 1
        return index ^ offset

    def contains(self, item: ItemLike) -> bool:
        i1, fp = self._index_and_fingerprint(item)
        if fp in self._buckets[i1]:
            return True
        i2 = self._alt_index(i1, fp)
        return fp in self._buckets[i2]

    def add(self, item: ItemLike) -> bool:
        i1, fp = self._index_and_fingerprint(item)
        if len(self._buckets[i1]) < self._bucket_size:
            self._buckets[i1].append(fp)
            self._count += 1
            return True

        i2 = self._alt_index(i1, fp)
        if len(self._buckets[i2]) < self._bucket_size:
            self._buckets[i2].append(fp)
            self._count += 1
            return True

        idx = self._rng.choice((i1, i2))
        evictions: list[tuple[int, int, int]] = []
        for _ in range(self._max_kicks):
            slot = self._rng.randrange(self._bucket_size)
            evicted = self._buckets[idx][slot]
            evictions.append((idx, slot, evicted))
            self._buckets[idx][slot] = fp
            fp = evicted
            idx = self._alt_index(idx, fp)
            if len(self._buckets[idx]) < self._bucket_size:
                self._buckets[idx].append(fp)
                self._count += 1
                return True

        for b_idx, s_idx, prev_fp in reversed(evictions):
            self._buckets[b_idx][s_idx] = prev_fp
        return False

    def delete(self, item: ItemLike) -> bool:
        i1, fp = self._index_and_fingerprint(item)
        bucket1 = self._buckets[i1]
        if fp in bucket1:
            bucket1.remove(fp)
            self._count -= 1
            return True

        i2 = self._alt_index(i1, fp)
        bucket2 = self._buckets[i2]
        if fp in bucket2:
            bucket2.remove(fp)
            self._count -= 1
            return True

        return False

    def clear(self) -> None:
        for bucket in self._buckets:
            bucket.clear()
        self._count = 0
