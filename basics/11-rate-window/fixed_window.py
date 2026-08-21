"""Fixed-window request counter."""

from __future__ import annotations

import time
from typing import Callable


class FixedWindowCounter:
    """Allows up to `limit` requests per discrete `window_seconds` bucket."""

    def __init__(
        self,
        limit: int,
        window_seconds: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if limit < 1 or window_seconds <= 0:
            raise ValueError("invalid fixed window parameters")
        self.limit = limit
        self.window_seconds = window_seconds
        self._clock = clock
        self._buckets: dict[str, tuple[int, int]] = {}

    def allow(self, key: str) -> bool:
        bucket_id = int(self._clock() // self.window_seconds)
        prev_bucket, count = self._buckets.get(key, (-1, 0))
        if prev_bucket != bucket_id:
            count = 0
        if count >= self.limit:
            self._buckets[key] = (bucket_id, count)
            return False
        self._buckets[key] = (bucket_id, count + 1)
        return True
