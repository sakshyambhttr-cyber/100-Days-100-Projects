"""Fixed-capacity circular ring buffer."""

from __future__ import annotations

from typing import Generic, Optional, TypeVar

T = TypeVar("T")


class BufferFullError(RuntimeError):
    """Raised when pushing to a full non-overwriting ring buffer."""


class RingBuffer(Generic[T]):
    """FIFO circular buffer with configurable overwrite behavior."""

    def __init__(self, capacity: int, *, overwrite: bool = True) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.overwrite = overwrite
        self._buf: list[Optional[T]] = [None] * capacity
        self._head = 0
        self._size = 0

    def push(self, item: T) -> None:
        if self._size == self.capacity:
            if not self.overwrite:
                raise BufferFullError("ring buffer is full")
            self._buf[self._head] = item
            self._head = (self._head + 1) % self.capacity
            return
        tail = (self._head + self._size) % self.capacity
        self._buf[tail] = item
        self._size += 1

    def pop(self) -> T:
        if self._size == 0:
            raise IndexError("pop from empty RingBuffer")
        item = self._buf[self._head]
        self._buf[self._head] = None
        self._head = (self._head + 1) % self.capacity
        self._size -= 1
        assert item is not None
        return item

    def __len__(self) -> int:
        return self._size
