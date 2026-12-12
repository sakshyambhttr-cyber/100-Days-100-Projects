# Day 002 — Idempotency Key Store

A thread-safe, dependency-free Python `IdempotencyStore` with canonical request fingerprinting, in-flight conflict detection, and configurable TTL eviction.

## Features
- Canonical SHA-256 request fingerprinting via `fingerprint_request(method, path, payload)` (normalizes HTTP method case and JSON key order).
- Thread-safe `begin`, `complete`, `abort`, and `execute` lifecycle methods backed by `threading.Lock`.
- Rejects concurrent duplicate requests with `RequestInFlightError` and mismatched payloads with `PayloadMismatchError`.
- Injectable `clock` callable for deterministic TTL expiration testing and `purge_expired()` cleanup.

## Usage
```python
from idempotency import IdempotencyStore, fingerprint_request

store = IdempotencyStore(ttl_seconds=3600.0)
fp = fingerprint_request("POST", "/v1/charges", {"amount": 500, "currency": "USD"})

response, is_replay = store.execute("req-123", fp, lambda: {"charge_id": "ch_1"})
```

## Running Tests
```bash
python -m unittest discover -v
```
