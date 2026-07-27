"""Sliding window numeric statistics."""

from __future__ import annotations

from collections import deque


class MovingAverage:
    """Computes running average over the last `size` samples in O(1)."""

    def __init__(self, size: int) -> None:
        if size < 1:
            raise ValueError("size must be >= 1")
        self.size = size
        self._buf: deque[float] = deque()
        self._sum = 0.0

    def next(self, value: float) -> float:
        if len(self._buf) == self.size:
            self._sum -= self._buf.popleft()
        self._buf.append(value)
        self._sum += value
        return self._sum / len(self._buf)


def sliding_window_max(nums: list[int], k: int) -> list[int]:
    """Return maximum of each contiguous subarray of length `k` in O(n)."""
    if k < 1 or k > len(nums):
        raise ValueError("invalid window size k")
    dq: deque[int] = deque()
    out: list[int] = []
    for i, val in enumerate(nums):
        while dq and dq[0] <= i - k:
            dq.popleft()
        while dq and nums[dq[-1]] <= val:
            dq.pop()
        dq.append(i)
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out
