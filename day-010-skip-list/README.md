# Day 010 — Skip List

A probabilistic, ordered key-value skip list in Python supporting O(log n) search, insertion, deletion, floor/ceiling queries, and bounded range scans.

## Features
- Configurable `max_level`, promotion probability `p`, and optional `seed` for reproducible tests.
- Mapping ergonomics (`len`, `in`, `[]`, `get`, `keys`, `values`, `items`, `clear`).
- Ordered navigation: `min_item()`, `max_item()`, `pop_min()`, `floor(key)`, `ceiling(key)`.
- Half-open or closed `range_scan(start, end, inclusive_end=...)` iteration in sorted key order.

## Usage
```python
from skip_list import SkipList

scores = SkipList(seed=42)
scores[10] = "alice"
scores[25] = "bob"
scores[40] = "carol"

print(scores.floor(30))                 # (25, 'bob')
print(scores.ceiling(26))               # (40, 'carol')
print(list(scores.range_scan(10, 30)))  # [(10, 'alice'), (25, 'bob')]
```

## Running Tests
```bash
python -m unittest discover -v
```
