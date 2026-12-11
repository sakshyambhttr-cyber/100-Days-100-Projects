"""In-memory idempotency key store with request fingerprinting and TTL."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import hashlib
import json
import threading
import time
from typing import Any, Callable


class IdempotencyError(Exception):
    pass


class RequestInFlightError(IdempotencyError):
    pass


class PayloadMismatchError(IdempotencyError):
    pass


class EntryStatus(str, Enum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


@dataclass(frozen=True)
class IdempotencyRecord:
    key: str
    fingerprint: str
    status: EntryStatus
    created_at: float
    expires_at: float
    response: Any = None


@dataclass(frozen=True)
class BeginResult:
    is_replay: bool
    record: IdempotencyRecord


def fingerprint_request(method: str, path: str, payload: Any = None) -> str:
    canonical_payload = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )
    raw = f"{method.upper()}:{path}:{canonical_payload}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


class IdempotencyStore:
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
        with self._lock:
            now = self._clock()
            before = len(self._records)
            self._evict_expired_locked(now)
            return before - len(self._records)

    def __len__(self) -> int:
        with self._lock:
            self._evict_expired_locked(self._clock())
            return len(self._records)
