"""Smooth weighted round-robin load balancer."""

from __future__ import annotations

from dataclasses import dataclass
import threading
from typing import Mapping, Sequence


class NoHealthyBackendError(RuntimeError):
    pass


@dataclass(frozen=True)
class BackendStatus:
    name: str
    weight: int
    current_weight: int


@dataclass
class _Backend:
    name: str
    weight: int
    current_weight: int = 0


class WeightedBalancer:
    def __init__(
        self,
        targets: Mapping[str, int] | Sequence[tuple[str, int]] = (),
    ) -> None:
        self._lock = threading.Lock()
        self._backends: dict[str, _Backend] = {}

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

    def next_backend(self) -> str:
        with self._lock:
            if not self._backends:
                raise NoHealthyBackendError("no backends configured")

            total_weight = 0
            selected: _Backend | None = None
            for backend in self._backends.values():
                backend.current_weight += backend.weight
                total_weight += backend.weight
                if selected is None or backend.current_weight > selected.current_weight:
                    selected = backend

            assert selected is not None
            selected.current_weight -= total_weight
            return selected.name

    def backends(self) -> list[str]:
        with self._lock:
            return list(self._backends.keys())

    def snapshot(self) -> list[BackendStatus]:
        with self._lock:
            return [
                BackendStatus(
                    name=b.name,
                    weight=b.weight,
                    current_weight=b.current_weight,
                )
                for b in self._backends.values()
            ]
