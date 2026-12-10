"""Token-bucket rate limiter implementation."""

from __future__ import annotations

import time
from typing import Callable


class TokenBucket:
    """Thread-safe-friendly token bucket rate limiter with injectable clock."""

    def __init__(
        self,
        capacity: float,
        refill_rate: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if capacity <= 0 or refill_rate <= 0:
            raise ValueError("capacity and refill_rate must be positive")
        self.capacity = float(capacity)
        self.refill_rate = float(refill_rate)
        self._clock = clock
        self._tokens = float(capacity)
        self._last_refill = clock()

    def _refill(self) -> None:
        now = self._clock()
        elapsed = max(0.0, now - self._last_refill)
        self._tokens = min(self.capacity, self._tokens + elapsed * self.refill_rate)
        self._last_refill = now

    def allow(self, cost: float = 1.0) -> bool:
        """Consume `cost` tokens if available and return True, else False."""
        if cost <= 0:
            raise ValueError("cost must be positive")
        self._refill()
        if self._tokens >= cost:
            self._tokens -= cost
            return True
        return False

    @property
    def available_tokens(self) -> float:
        """Current token count after applying elapsed refill."""
        self._refill()
        return self._tokens
