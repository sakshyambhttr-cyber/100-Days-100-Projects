# 100-Days-100-Projects

A collection of focused, tested software engineering mini-projects and utilities.

## Daily Projects
| Day | Project | Stack | Summary |
| --- | --- | --- | --- |
| 001 | [Token-Bucket Rate Limiter](./day-001-rate-limiter) | Python | Configurable token-bucket rate limiter with injectable clock and unit tests |
| 002 | [Idempotency Key Store](./day-002-idempotency-store) | Python | Thread-safe idempotency store with request fingerprinting, in-flight locks, and TTL |
| 003 | [Singleflight Request Coalescing](./day-003-singleflight) | Python | Thread-safe request coalescing group for deduplicating concurrent work by key |
| 004 | [Smooth Weighted Round-Robin Balancer](./day-004-weighted-balancer) | Python | Smooth weighted round-robin load balancer with passive health tracking and cooldown recovery |
| 005 | [Write-Ahead Log](./day-005-write-ahead-log) | Python | Append-only CRC32-framed write-ahead log with torn-tail recovery and compaction |
| 006 | [Merkle Tree](./day-006-merkle-tree) | Python | Domain-separated SHA-256 Merkle tree with inclusion proof generation and verification |
| 007 | [Cuckoo Filter](./day-007-cuckoo-filter) | Python | Probabilistic Cuckoo filter with deletion, alternate-bucket XOR indexing, and kick rollback |
| 008 | [HyperLogLog](./day-008-hyperloglog) | Python | 64-bit HyperLogLog cardinality estimator with linear counting, sketch merging, and binary serialization |
| 009 | [Compact Radix Tree](./day-009-radix-tree) | Python | Path-compressed radix tree with longest-prefix matching, sorted prefix scans, and node compaction |

## Archives
- **Foundations Archive (Nov–Dec 2026)**: Core backend and CS building blocks — [Browse Foundations (01–15)](./foundations/README.md)
- **Core Exercises Archive (Sep–Nov 2026)**: Algorithms, data structures, and utility snippets — [Browse Exercises (01–18)](./exercises/README.md)
- **Core Basics Archive (Jul–Sep 2026)**: Foundational data structures, graph helpers, and utilities — [Browse Basics (01–15)](./basics/README.md)
