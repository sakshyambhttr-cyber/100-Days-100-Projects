"""Retry budget prevents cascading retry storms under overload."""

from __future__ import annotations


class RetryBudget:
    """Allows retries up to a fraction of successful/total requests plus reserve."""

    def __init__(self, ratio: float = 0.2, min_reserve: int = 2, max_tokens: int = 20) -> None:
        if not (0.0 < ratio <= 1.0) or min_reserve < 0 or max_tokens < 1:
            raise ValueError("invalid RetryBudget config")
        self.ratio = ratio
        self.min_reserve = min_reserve
        self.max_tokens = max_tokens
        self._tokens = float(min_reserve)

    def record_request(self) -> None:
        self._tokens = min(float(self.max_tokens), self._tokens + self.ratio)

    def can_retry(self) -> bool:
        if self._tokens >= 1.0:
            self._tokens -= 1.0
            return True
        return False
