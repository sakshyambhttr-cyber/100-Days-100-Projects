"""Idempotency key store with request fingerprinting, in-flight locking, and TTL."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import hashlib
import json
import threading
import time
from typing import Any, Callable


class IdempotencyError(Exception):
    """Base exception for idempotency store failures."""


class RequestInFlightError(IdempotencyError):
    """Raised when a matching key is currently being processed by another call."""


class PayloadMismatchError(IdempotencyError):
    """Raised when an existing key is reused with a different request payload."""


class EntryStatus(str, Enum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


@dataclass(frozen=True)
class IdempotencyRecord:
    """Stored state for a tracked idempotency key."""

    key: str
    fingerprint: str
    status: EntryStatus
    created_at: float
    expires_at: float
    response: Any = None


@dataclass(frozen=True)
class BeginResult:
    """Outcome returned by ``IdempotencyStore.begin``."""

    is_replay: bool
    record: IdempotencyRecord


def fingerprint_request(method: str, path: str, payload: Any = None) -> str:
    """Compute a deterministic SHA-256 fingerprint for an HTTP-style request."""
    canonical_payload = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )
    raw = f"{method.upper()}:{path}:{canonical_payload}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


class IdempotencyStore:
    """Thread-safe in-memory store enforcing idempotent request execution.

    Lifecycle for a key:
      1. ``begin(key, fingerprint)`` reserves an in-flight slot, or returns a
         cached completed record on replay.
      2. ``complete(key, response)`` finalizes the record with its response.
      3. ``abort(key)`` releases an in-flight reservation after transient failure.
    """

    def __init__(
        self,
        ttl_seconds: float = 3600.0,
        clock: Callable[[], float] | None = None,
    ) -> None:
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive")
        self._ttl_seconds = float(ttl_seconds)
        self._clock = clock or time.monotonic
        self._lock = threading.Lock()
        self._records: dict[str, IdempotencyRecord] = {}

    def _evict_expired_locked(self, now: float) -> None:
        expired = [k for k, rec in self._records.items() if now >= rec.expires_at]
        for key in expired:
            del self._records[key]

    def begin(self, key: str, fingerprint: str) -> BeginResult:
        """Start or replay an idempotent operation for ``key``.

        Raises:
            ValueError: If ``key`` or ``fingerprint`` is empty.
            PayloadMismatchError: If ``key`` exists with a different fingerprint.
            RequestInFlightError: If ``key`` is currently ``IN_PROGRESS``.
        """
        if not key or not key.strip():
            raise ValueError("key must be a non-empty string")
        if not fingerprint or not fingerprint.strip():
            raise ValueError("fingerprint must be a non-empty string")

        with self._lock:
            now = self._clock()
            self._evict_expired_locked(now)

            existing = self._records.get(key)
            if existing is not None:
                if existing.fingerprint != fingerprint:
                    raise PayloadMismatchError(
                        f"Idempotency key {key!r} reused with a different request payload"
                    )
                if existing.status == EntryStatus.IN_PROGRESS:
                    raise RequestInFlightError(
                        f"Idempotency key {key!r} is currently in flight"
                    )
                return BeginResult(is_replay=True, record=existing)

            record = IdempotencyRecord(
                key=key,
                fingerprint=fingerprint,
                status=EntryStatus.IN_PROGRESS,
                created_at=now,
                expires_at=now + self._ttl_seconds,
            )
            self._records[key] = record
            return BeginResult(is_replay=False, record=record)

    def complete(self, key: str, response: Any) -> IdempotencyRecord:
        """Mark an in-flight key as completed and cache ``response``."""
        with self._lock:
            now = self._clock()
            existing = self._records.get(key)
            if existing is None or now >= existing.expires_at:
                self._records.pop(key, None)
                raise KeyError(f"Unknown or expired idempotency key: {key!r}")
            if existing.status == EntryStatus.COMPLETED:
                raise RuntimeError(f"Idempotency key {key!r} is already completed")

            completed = IdempotencyRecord(
                key=existing.key,
                fingerprint=existing.fingerprint,
                status=EntryStatus.COMPLETED,
                created_at=existing.created_at,
                expires_at=now + self._ttl_seconds,
                response=response,
            )
            self._records[key] = completed
            return completed

    def abort(self, key: str) -> bool:
        """Release an in-flight key on failure so clients can safely retry."""
        with self._lock:
            existing = self._records.get(key)
            if existing is None or existing.status != EntryStatus.IN_PROGRESS:
                return False
            del self._records[key]
            return True

    def execute(
        self,
        key: str,
        fingerprint: str,
        fn: Callable[[], Any],
    ) -> tuple[Any, bool]:
        """Run ``fn`` once for ``key`` or return the cached response.

        Returns:
            A ``(response, replayed)`` tuple. If ``fn`` raises, the in-flight
            reservation is automatically aborted before re-raising.
        """
        result = self.begin(key, fingerprint)
        if result.is_replay:
            return result.record.response, True

        try:
            response = fn()
        except Exception:
            self.abort(key)
            raise

        self.complete(key, response)
        return response, False

    def purge_expired(self) -> int:
        """Remove all expired records and return the number of entries evicted."""
        with self._lock:
            now = self._clock()
            before = len(self._records)
            self._evict_expired_locked(now)
            return before - len(self._records)

    def __len__(self) -> int:
        with self._lock:
            self._evict_expired_locked(self._clock())
            return len(self._records)
