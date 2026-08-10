"""Numeric distribution summary and nearest-rank percentiles."""

from __future__ import annotations

import math


def percentile(values: list[float], p: float) -> float:
    if not values:
        raise ValueError("values must be non-empty")
    if not (0.0 <= p <= 100.0):
        raise ValueError("p must be in [0, 100]")
    ordered = sorted(values)
    if p == 0.0:
        return ordered[0]
    rank = max(1, math.ceil((p / 100.0) * len(ordered)))
    return ordered[rank - 1]


def summarize(values: list[float]) -> dict[str, float]:
    if not values:
        raise ValueError("values must be non-empty")
    return {
        "count": float(len(values)),
        "min": min(values),
        "p50": percentile(values, 50),
        "p95": percentile(values, 95),
        "max": max(values),
        "mean": sum(values) / len(values),
    }
