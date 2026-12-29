# Day 008 — HyperLogLog

A probabilistic `HyperLogLog` cardinality estimator in Python using 64-bit `blake2b` hashing, small-range linear counting, and compact binary serialization.

## Features
- Configurable precision `p` (`4`–`16`, `2^p` 1-byte registers) with predictable `1.04 / sqrt(m)` standard error.
- Supports `bytes`, `bytearray`, `str`, and `int` values with type-prefixed hashing so distinct types never collide.
- Applies Flajolet's harmonic mean estimator with linear counting fallback when empty registers remain in the small-range regime.
- Supports lossless merging via `merge()` (in-place) and `union()` / `|` across sketches of equal precision.
- Compact binary `to_bytes()` / `from_bytes()` serialization with header and rank validation.

## Usage
```python
from hyperloglog import HyperLogLog

a = HyperLogLog(precision=12)
b = HyperLogLog(precision=12)
a.add_many(f"user:{i}" for i in range(5000))
b.add_many(f"user:{i}" for i in range(2500, 7500))

merged = a | b
print(merged.count())
```

## Running Tests
```bash
python -m unittest discover -v
```
