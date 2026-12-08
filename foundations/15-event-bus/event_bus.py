"""Lightweight synchronous publish/subscribe EventBus."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Callable

Handler = Callable[[Any], None]


class EventBus:
    """In-process pub/sub dispatcher supporting persistent and once listeners."""

    def __init__(self) -> None:
        self._listeners: dict[str, list[tuple[Handler, bool]]] = defaultdict(list)

    def subscribe(self, topic: str, handler: Handler, *, once: bool = False) -> Callable[[], None]:
        entry = (handler, once)
        self._listeners[topic].append(entry)

        def unsubscribe() -> None:
            entries = self._listeners.get(topic, [])
            if entry in entries:
                entries.remove(entry)

        return unsubscribe

    def publish(self, topic: str, payload: Any = None) -> int:
        entries = list(self._listeners.get(topic, []))
        if not entries:
            return 0
        self._listeners[topic] = [(h, once) for h, once in entries if not once]
        for handler, _ in entries:
            handler(payload)
        return len(entries)
