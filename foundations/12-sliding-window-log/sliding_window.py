"""Sliding-window log rate limiter."""

from __future__ import annotations

from collections import defaultdict, deque
import time
from typing import Callable


class SlidingWindowLimiter:
    """Allows at most `max_requests` per `window_seconds` per client key."""

    def __init__(
        self,
        max_requests: int,
        window_seconds: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if max_requests < 1 or window_seconds <= 0:
            raise ValueError("invalid limiter settings")
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._clock = clock
        self._events: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now = self._clock()
        cutoff = now - self.window_seconds
        log = self._events[key]
        while log and log[0] <= cutoff:
            log.popleft()
        if len(log) >= self.max_requests:
            return False
        log.append(now)
        return True
