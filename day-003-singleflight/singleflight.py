"""Request coalescing (singleflight) group to deduplicate concurrent work by key."""

from __future__ import annotations

from dataclasses import dataclass
import threading
from typing import Callable, Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class FlightResult(Generic[T]):
    value: T
    shared: bool
    waiters: int


@dataclass(frozen=True)
class FlightStats:
    executed: int
    coalesced: int
    errors: int


class _Call(Generic[T]):
    def __init__(self) -> None:
        self.event = threading.Event()
        self.value: T | None = None
        self.error: BaseException | None = None
        self.waiters = 1


class SingleflightGroup:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._flights: dict[str, _Call[object]] = {}
        self._executed = 0
        self._coalesced = 0
        self._errors = 0

    def do(self, key: str, fn: Callable[[], T]) -> FlightResult[T]:
        if not key or not key.strip():
            raise ValueError("key must be a non-empty string")

        with self._lock:
            existing = self._flights.get(key)
            if existing is not None:
                existing.waiters += 1
                self._coalesced += 1
                call: _Call[T] = existing  # type: ignore[assignment]
                is_leader = False
            else:
                call = _Call()
                self._flights[key] = call  # type: ignore[assignment]
                self._executed += 1
                is_leader = True

        if not is_leader:
            call.event.wait()
            if call.error is not None:
                raise call.error
            return FlightResult(
                value=call.value,  # type: ignore[arg-type]
                shared=True,
                waiters=call.waiters,
            )

        waiters_count = 1
        try:
            call.value = fn()
        except BaseException as exc:
            call.error = exc
            with self._lock:
                self._errors += 1
            raise
        finally:
            with self._lock:
                if self._flights.get(key) is call:
                    del self._flights[key]
                waiters_count = call.waiters
                # Signal waiters only after removing the flight so new callers start fresh.
                call.event.set()

        return FlightResult(
            value=call.value,  # type: ignore[arg-type]
            shared=waiters_count > 1,
            waiters=waiters_count,
        )

    def forget(self, key: str) -> bool:
        with self._lock:
            return self._flights.pop(key, None) is not None

    def is_in_flight(self, key: str) -> bool:
        with self._lock:
            return key in self._flights

    def active_keys(self) -> list[str]:
        with self._lock:
            return list(self._flights.keys())

    def stats(self) -> FlightStats:
        with self._lock:
            return FlightStats(
                executed=self._executed,
                coalesced=self._coalesced,
                errors=self._errors,
            )

    def reset_stats(self) -> None:
        with self._lock:
            self._executed = 0
            self._coalesced = 0
            self._errors = 0
