# Day 009 — Compact Radix Tree

A compressed prefix tree (Patricia trie) in Python supporting exact lookups, longest-prefix matching, sorted prefix scans, and node-compacting deletion.

## Features
- Path-compressed edges keyed by first character for O(1) per-level child dispatch.
- Automatic edge splitting on insert and upward single-child merging on delete.
- `longest_prefix(key)` for routing tables, CIDR/path matching, and rule dispatch.
- `prefix_items(prefix)` for sorted lexicographical range scans without external dependencies.
- Standard mapping ergonomics (`len`, `in`, `[]`, `keys()`, `items()`).

## Usage
```python
from radix_tree import RadixTree

routes = RadixTree()
routes["/"] = "root"
routes["/api"] = "api_root"
routes["/api/v1/users"] = "users_v1"

print(routes.longest_prefix("/api/v1/users/42"))  # ('/api/v1/users', 'users_v1')
print(routes.prefix_items("/api"))
```

## Running Tests
```bash
python -m unittest discover -v
```
