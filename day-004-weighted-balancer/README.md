# Day 004 — Smooth Weighted Round-Robin Balancer

A thread-safe, dependency-free Python `WeightedBalancer` implementing smooth weighted round-robin selection with passive health tracking and cooldown-based recovery.

## Features
- Distributes selections smoothly proportional to backend weights without bursty runs (Nginx-style smooth weighted round-robin), with `next_n(count)` for batch selection.
- Supports dynamic backend management via `add_backend(name, weight)`, `remove_backend(name)`, and `update_weight(name, weight)`.
- Tracks passive health with `record_success(name)` and `record_failure(name)`, tripping a backend unhealthy after `failure_threshold` consecutive failures.
- Automatically restores unhealthy backends once `cooldown_seconds` elapses (using an injectable monotonic `clock`), or manually via `mark_healthy(name)` / `mark_unhealthy(name, cooldown_seconds=...)` / `reset_health(name=None)`.
- Exposes `backends()`, `healthy_backends()`, and `snapshot()` returning `BackendStatus` records, raising `NoHealthyBackendError` when no backend is eligible.

## Usage
```python
from balancer import WeightedBalancer

lb = WeightedBalancer({"api-1": 5, "api-2": 1, "api-3": 1}, failure_threshold=3, cooldown_seconds=30.0)
target = lb.next_backend()
lb.record_success(target)
```

## Running Tests
```bash
python -m unittest discover -v
```
