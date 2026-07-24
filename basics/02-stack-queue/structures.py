"""Classic stack and queue implementations."""

from __future__ import annotations

from typing import Generic, TypeVar

T = TypeVar("T")


class MinStack:
    """Stack supporting O(1) push, pop, and get_min."""

    def __init__(self) -> None:
        self._items: list[int] = []
        self._mins: list[int] = []

    def push(self, val: int) -> None:
        self._items.append(val)
        cur_min = val if not self._mins else min(val, self._mins[-1])
        self._mins.append(cur_min)

    def pop(self) -> int:
        if not self._items:
            raise IndexError("pop from empty MinStack")
        self._mins.pop()
        return self._items.pop()

    def get_min(self) -> int:
        if not self._mins:
            raise IndexError("empty MinStack")
        return self._mins[-1]


class TwoStackQueue(Generic[T]):
    """FIFO queue built from two stacks with amortized O(1) operations."""

    def __init__(self) -> None:
        self._in: list[T] = []
        self._out: list[T] = []

    def enqueue(self, item: T) -> None:
        self._in.append(item)

    def dequeue(self) -> T:
        if not self._out:
            while self._in:
                self._out.append(self._in.pop())
        if not self._out:
            raise IndexError("dequeue from empty queue")
        return self._out.pop()

    def __len__(self) -> int:
        return len(self._in) + len(self._out)
