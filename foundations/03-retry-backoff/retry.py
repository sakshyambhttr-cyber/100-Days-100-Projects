"""Exponential backoff with jitter retry utility."""

from __future__ import annotations

import random
import time
from typing import Callable, TypeVar

T = TypeVar("T")


def compute_delay(
    attempt: int,
    base_delay: float = 0.5,
    max_delay: float = 30.0,
    jitter: bool = True,
    rng: Callable[[float, float], float] = random.uniform,
) -> float:
    """Compute exponential backoff delay for zero-indexed attempt."""
    if attempt < 0 or base_delay <= 0 or max_delay <= 0:
        raise ValueError("invalid backoff parameters")
    cap = min(max_delay, base_delay * (2**attempt))
    return rng(0.0, cap) if jitter else cap


def retry_call(
    fn: Callable[[], T],
    *,
    max_attempts: int = 3,
    retry_on: tuple[type[BaseException], ...] = (Exception,),
    base_delay: float = 0.5,
    max_delay: float = 30.0,
    jitter: bool = True,
    sleeper: Callable[[float], None] = time.sleep,
) -> T:
    """Execute `fn` up to `max_attempts` times on matching exceptions."""
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")
    last_exc: BaseException | None = None
    for attempt in range(max_attempts):
        try:
            return fn()
        except retry_on as exc:
            last_exc = exc
            if attempt == max_attempts - 1:
                break
            sleeper(compute_delay(attempt, base_delay=base_delay, max_delay=max_delay, jitter=jitter))
    assert last_exc is not None
    raise last_exc
