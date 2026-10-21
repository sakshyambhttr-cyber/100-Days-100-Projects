"""Bounded memoization decorator supporting positional and keyword args."""

from __future__ import annotations

from collections import deque
from functools import wraps
from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


def bounded_memoize(maxsize: int = 128) -> Callable[[F], F]:
    """Cache up to `maxsize` distinct argument tuples using FIFO eviction."""
    if maxsize < 1:
        raise ValueError("maxsize must be >= 1")

    def decorator(fn: F) -> F:
        cache: dict[tuple[Any, ...], Any] = {}
        order: deque[tuple[Any, ...]] = deque()

        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            key = (args, tuple(sorted(kwargs.items())))
            if key in cache:
                return cache[key]
            result = fn(*args, **kwargs)
            if len(order) >= maxsize:
                oldest = order.popleft()
                cache.pop(oldest, None)
            cache[key] = result
            order.append(key)
            return result

        return wrapper  # type: ignore[return-value]

    return decorator
