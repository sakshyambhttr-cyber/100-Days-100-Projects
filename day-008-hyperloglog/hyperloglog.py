"""Probabilistic HyperLogLog cardinality estimator with 64-bit hashing and binary serialization."""

from __future__ import annotations

import hashlib
import math
from typing import Iterable, Union

ItemLike = Union[bytes, bytearray, str, int]

_MAGIC = b"HLL1"
_MIN_PRECISION = 4
_MAX_PRECISION = 16


def _encode_item(item: ItemLike) -> bytes:
    if isinstance(item, bool):
        raise TypeError("unsupported item type: bool")
    if isinstance(item, bytes):
        return b"b:" + item
    if isinstance(item, bytearray):
        return b"b:" + bytes(item)
    if isinstance(item, str):
        return b"s:" + item.encode("utf-8")
    if isinstance(item, int):
        length = max(1, (item.bit_length() + 8) // 8)
        return b"i:" + item.to_bytes(length, "little", signed=True)
    raise TypeError(f"unsupported item type: {type(item).__name__}")


def _alpha_for(num_registers: int) -> float:
    if num_registers == 16:
        return 0.673
    if num_registers == 32:
        return 0.697
    if num_registers == 64:
        return 0.709
    return 0.7213 / (1.0 + 1.079 / num_registers)


class HyperLogLog:
    def __init__(self, precision: int = 12) -> None:
        if isinstance(precision, bool) or not isinstance(precision, int):
            raise TypeError("precision must be an int")
        if not _MIN_PRECISION <= precision <= _MAX_PRECISION:
            raise ValueError(
                f"precision must be between {_MIN_PRECISION} and {_MAX_PRECISION}"
            )
        self._precision = precision
        self._num_registers = 1 << precision
        self._suffix_bits = 64 - precision
        self._suffix_mask = (1 << self._suffix_bits) - 1
        self._alpha = _alpha_for(self._num_registers)
        self._registers = bytearray(self._num_registers)

    @property
    def precision(self) -> int:
        return self._precision

    @property
    def num_registers(self) -> int:
        return self._num_registers

    @property
    def standard_error(self) -> float:
        return 1.04 / math.sqrt(self._num_registers)

    def _index_and_rank(self, item: ItemLike) -> tuple[int, int]:
        raw = _encode_item(item)
        digest = hashlib.blake2b(raw, digest_size=8).digest()
        hashed = int.from_bytes(digest, "big")
        index = hashed >> self._suffix_bits
        suffix = hashed & self._suffix_mask
        if suffix == 0:
            rank = self._suffix_bits + 1
        else:
            rank = self._suffix_bits - suffix.bit_length() + 1
        return index, rank

    def add(self, item: ItemLike) -> bool:
        index, rank = self._index_and_rank(item)
        if rank > self._registers[index]:
            self._registers[index] = rank
            return True
        return False

    def add_many(self, items: Iterable[ItemLike]) -> int:
        updated = 0
        for item in items:
            if self.add(item):
                updated += 1
        return updated

    def count(self) -> int:
        m = self._num_registers
        indicator = sum(math.ldexp(1.0, -r) for r in self._registers)
        estimate = self._alpha * m * m / indicator
        if estimate <= 2.5 * m:
            zeros = self._registers.count(0)
            if zeros > 0:
                return round(m * math.log(m / zeros))
        return round(estimate)

    def __len__(self) -> int:
        return self.count()

    def merge(self, other: HyperLogLog) -> None:
        if not isinstance(other, HyperLogLog):
            raise TypeError("other must be a HyperLogLog instance")
        if self._precision != other._precision:
            raise ValueError(
                f"precision mismatch: {self._precision} != {other._precision}"
            )
        regs = self._registers
        other_regs = other._registers
        for i in range(self._num_registers):
            if other_regs[i] > regs[i]:
                regs[i] = other_regs[i]

    def union(self, other: HyperLogLog) -> HyperLogLog:
        combined = HyperLogLog(self._precision)
        combined._registers[:] = self._registers
        combined.merge(other)
        return combined

    def __or__(self, other: HyperLogLog) -> HyperLogLog:
        return self.union(other)

    def clear(self) -> None:
        self._registers[:] = bytes(self._num_registers)

    def to_bytes(self) -> bytes:
        return _MAGIC + bytes((self._precision,)) + bytes(self._registers)

    @classmethod
    def from_bytes(cls, data: bytes) -> HyperLogLog:
        if not isinstance(data, (bytes, bytearray)):
            raise TypeError("data must be bytes or bytearray")
        if len(data) < 5 or data[:4] != _MAGIC:
            raise ValueError("invalid HyperLogLog header")
        precision = data[4]
        if not _MIN_PRECISION <= precision <= _MAX_PRECISION:
            raise ValueError(f"invalid precision in payload: {precision}")
        expected_len = 5 + (1 << precision)
        if len(data) != expected_len:
            raise ValueError(
                f"invalid payload length: expected {expected_len}, got {len(data)}"
            )
        max_rank = 64 - precision + 1
        registers = data[5:]
        if any(r > max_rank for r in registers):
            raise ValueError("register value exceeds maximum possible rank")
        instance = cls(precision)
        instance._registers[:] = registers
        return instance
