# Day 007 — Cuckoo Filter

A probabilistic `CuckooFilter` in Python supporting insertion, membership queries, deletion, and bounded-kick rollback.

## Features
- Power-of-two bucket sizing with configurable `bucket_size`, `fingerprint_bits` (4–32), `max_kicks`, and deterministic `seed` for reproducible relocation paths.
- Uses `blake2b` for primary bucket index and non-zero fingerprint derivation, with a self-inverse XOR alternate-bucket calculation.
- Supports `bytes`, `bytearray`, and `str` items with distinct type-prefixed hashing and `in` / `len()` protocol methods.
- Bounded cuckoo eviction loop with full rollback on overflow so a failed `add()` leaves filter state and count unchanged.
- Supports duplicate insertions (each `add()` consumes one slot; `delete()` removes a single matching fingerprint).

## Usage
```python
from cuckoo_filter import CuckooFilter

cf = CuckooFilter(capacity=1024, bucket_size=4, fingerprint_bits=16)
cf.add("session:abc")
assert "session:abc" in cf
assert cf.delete("session:abc")
```

## Running Tests
```bash
python -m unittest discover -v
```
