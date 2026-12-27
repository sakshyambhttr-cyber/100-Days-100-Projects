"""Smooth weighted round-robin load balancer with passive health tracking."""

from __future__ import annotations

from dataclasses import dataclass
import threading
import time
from typing import Callable, Mapping, Sequence


class NoHealthyBackendError(RuntimeError):
    pass


@dataclass(frozen=True)
class BackendStatus:
    name: str
    weight: int
    current_weight: int
    healthy: bool
    consecutive_failures: int


@dataclass
class _Backend:
    name: str
    weight: int
    current_weight: int = 0
    healthy: bool = True
    consecutive_failures: int = 0
    unhealthy_until: float | None = None


class WeightedBalancer:
    def __init__(
        self,
        targets: Mapping[str, int] | Sequence[tuple[str, int]] = (),
        failure_threshold: int = 3,
        cooldown_seconds: float = 30.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if failure_threshold < 1:
            raise ValueError("failure_threshold must be at least 1")
        if cooldown_seconds < 0:
            raise ValueError("cooldown_seconds must be non-negative")

        self._lock = threading.Lock()
        self._backends: dict[str, _Backend] = {}
        self._failure_threshold = failure_threshold
        self._cooldown_seconds = cooldown_seconds
        self._clock = clock

        items = targets.items() if isinstance(targets, Mapping) else targets
        for name, weight in items:
            self.add_backend(name, weight)

    def add_backend(self, name: str, weight: int) -> None:
        if not name or not name.strip():
            raise ValueError("backend name must be a non-empty string")
        if weight <= 0:
            raise ValueError("backend weight must be greater than zero")

        with self._lock:
            if name in self._backends:
                raise ValueError(f"backend {name!r} already exists")
            self._backends[name] = _Backend(name=name, weight=weight)

    def remove_backend(self, name: str) -> bool:
        with self._lock:
            return self._backends.pop(name, None) is not None

    def update_weight(self, name: str, weight: int) -> None:
        if weight <= 0:
            raise ValueError("backend weight must be greater than zero")
        with self._lock:
            backend = self._get_backend(name)
            backend.weight = weight

    def next_backend(self) -> str:
        with self._lock:
            if not self._backends:
                raise NoHealthyBackendError("no backends configured")

            now = self._clock()
            eligible = [b for b in self._backends.values() if self._refresh_health(b, now)]
            if not eligible:
                raise NoHealthyBackendError("all backends are currently unhealthy")

            total_weight = 0
            selected: _Backend | None = None
            for backend in eligible:
                backend.current_weight += backend.weight
                total_weight += backend.weight
                if selected is None or backend.current_weight > selected.current_weight:
                    selected = backend

            assert selected is not None
            selected.current_weight -= total_weight
            return selected.name

    def next_n(self, count: int) -> list[str]:
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise ValueError("count must be a non-negative integer")
        return [self.next_backend() for _ in range(count)]

    def record_success(self, name: str) -> None:
        with self._lock:
            backend = self._get_backend(name)
            was_unhealthy = not backend.healthy
            backend.healthy = True
            backend.consecutive_failures = 0
            backend.unhealthy_until = None
            if was_unhealthy:
                backend.current_weight = 0

    def record_failure(self, name: str) -> bool:
        with self._lock:
            backend = self._get_backend(name)
            backend.consecutive_failures += 1
            if backend.consecutive_failures >= self._failure_threshold:
                backend.healthy = False
                backend.unhealthy_until = self._clock() + self._cooldown_seconds
                backend.current_weight = 0
                return True
            return False

    def mark_unhealthy(self, name: str, cooldown_seconds: float | None = None) -> None:
        if cooldown_seconds is not None and cooldown_seconds < 0:
            raise ValueError("cooldown_seconds must be non-negative")
        with self._lock:
            backend = self._get_backend(name)
            duration = self._cooldown_seconds if cooldown_seconds is None else cooldown_seconds
            backend.healthy = False
            backend.unhealthy_until = self._clock() + duration
            backend.current_weight = 0

    def mark_healthy(self, name: str) -> None:
        self.record_success(name)

    def reset_health(self, name: str | None = None) -> None:
        with self._lock:
            targets = [self._get_backend(name)] if name is not None else list(self._backends.values())
            for backend in targets:
                backend.healthy = True
                backend.consecutive_failures = 0
                backend.unhealthy_until = None
                backend.current_weight = 0

    def backends(self) -> list[str]:
        with self._lock:
            return list(self._backends.keys())

    def healthy_backends(self) -> list[str]:
        with self._lock:
            now = self._clock()
            return [b.name for b in self._backends.values() if self._refresh_health(b, now)]

    def snapshot(self) -> list[BackendStatus]:
        with self._lock:
            now = self._clock()
            result: list[BackendStatus] = []
            for b in self._backends.values():
                self._refresh_health(b, now)
                result.append(
                    BackendStatus(
                        name=b.name,
                        weight=b.weight,
                        current_weight=b.current_weight,
                        healthy=b.healthy,
                        consecutive_failures=b.consecutive_failures,
                    )
                )
            return result

    def _get_backend(self, name: str) -> _Backend:
        backend = self._backends.get(name)
        if backend is None:
            raise KeyError(f"unknown backend {name!r}")
        return backend

    @staticmethod
    def _refresh_health(backend: _Backend, now: float) -> bool:
        if backend.healthy:
            return True
        if backend.unhealthy_until is not None and now >= backend.unhealthy_until:
            backend.healthy = True
            backend.consecutive_failures = 0
            backend.unhealthy_until = None
            # Reset current_weight so recovered backends do not burst ahead.
            backend.current_weight = 0
            return True
        return False
