# Day 003 — Singleflight Request Coalescing

A thread-safe, dependency-free Python `SingleflightGroup` that deduplicates concurrent calls sharing the same key so expensive lookups execute once and share their outcome with all in-flight waiters.

## Features
- Coalesces concurrent `do(key, fn)` calls under the same key using a per-flight `threading.Event` and `threading.Lock`.
- Returns `FlightResult(value, shared, waiters)` indicating whether the result was shared and how many callers waited on the flight.
- Propagates exceptions from `fn()` to all waiters while clearing the flight so subsequent calls can retry cleanly.
- Supports `forget(key)` to detach an active flight early, plus `is_in_flight(key)`, `active_keys()`, `stats()`, and `reset_stats()`.

## Usage
```python
from singleflight import SingleflightGroup

group = SingleflightGroup()
result = group.do("user:42", lambda: fetch_user_profile(42))
print(result.value, result.shared, result.waiters)
```

## Running Tests
```bash
python -m unittest discover -v
```
