# Day 001 — Token-Bucket Rate Limiter

A dependency-free Python `TokenBucket` rate limiter with an injectable monotonic clock for deterministic unit testing.

## Features
- Configurable bucket `capacity` and `refill_rate` (tokens/sec).
- Arbitrary per-call `cost` support via `allow(cost=1.0)`.
- Injectable `clock` callable for deterministic, sleep-free tests.

## Running Tests
```bash
python -m unittest discover -v
```
