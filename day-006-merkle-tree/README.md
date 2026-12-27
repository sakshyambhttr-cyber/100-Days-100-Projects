# Day 006 — Merkle Tree

A domain-separated SHA-256 `MerkleTree` in Python with compact inclusion proof generation and stateless verification.

## Features
- Domain-separated hashing (`0x00 || data` for leaves, `0x01 || left || right` for internal nodes) to prevent second-preimage collisions between leaf and inner nodes.
- Odd trailing nodes are promoted directly without duplicating the last leaf, avoiding structural ambiguity between odd-sized and padded trees.
- Supports `bytes` and `bytearray` inputs, negative leaf indexing, and deterministic empty-tree root handling (`SHA-256(b"")`).
- `proof(index)` returns an immutable `MerkleProof` containing ordered `ProofStep(sibling_hash, is_left)` entries, verified via `MerkleTree.verify_proof(data, proof)`.
- `to_dict()` and `from_dict()` serialize and validate `MerkleProof` / `ProofStep` payloads as hex-encoded dictionaries for JSON transport.

## Usage
```python
from merkle import MerkleProof, MerkleTree

tree = MerkleTree([b"tx-1", b"tx-2", b"tx-3"])
proof = tree.proof(1)
encoded = proof.to_dict()
assert MerkleTree.verify_proof(b"tx-2", MerkleProof.from_dict(encoded))
```

## Running Tests
```bash
python -m unittest discover -v
```
