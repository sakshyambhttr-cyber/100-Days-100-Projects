"""Domain-separated SHA-256 Merkle tree with inclusion proof generation and verification."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any, Iterable, Mapping

_LEAF_PREFIX = b"\x00"
_NODE_PREFIX = b"\x01"
_EMPTY_ROOT = hashlib.sha256(b"").digest()


def _parse_digest_hex(value: Any, field_name: str) -> bytes:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a hex string")
    try:
        digest = bytes.fromhex(value)
    except ValueError as exc:
        raise ValueError(f"{field_name} must be valid hex") from exc
    if len(digest) != 32:
        raise ValueError(f"{field_name} must decode to 32 bytes")
    return digest


def hash_leaf(data: bytes) -> bytes:
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("leaf data must be bytes or bytearray")
    return hashlib.sha256(_LEAF_PREFIX + bytes(data)).digest()


def hash_nodes(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(_NODE_PREFIX + left + right).digest()


@dataclass(frozen=True)
class ProofStep:
    sibling_hash: bytes
    is_left: bool

    def to_dict(self) -> dict[str, Any]:
        return {"sibling_hash": self.sibling_hash.hex(), "is_left": self.is_left}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ProofStep:
        if not isinstance(data, Mapping):
            raise ValueError("proof step must be a mapping")
        is_left = data.get("is_left")
        if not isinstance(is_left, bool):
            raise ValueError("is_left must be a bool")
        return cls(
            sibling_hash=_parse_digest_hex(data.get("sibling_hash"), "sibling_hash"),
            is_left=is_left,
        )


@dataclass(frozen=True)
class MerkleProof:
    leaf_index: int
    leaf_hash: bytes
    root_hash: bytes
    steps: tuple[ProofStep, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "leaf_index": self.leaf_index,
            "leaf_hash": self.leaf_hash.hex(),
            "root_hash": self.root_hash.hex(),
            "steps": [step.to_dict() for step in self.steps],
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MerkleProof:
        if not isinstance(data, Mapping):
            raise ValueError("proof must be a mapping")
        leaf_index = data.get("leaf_index")
        if isinstance(leaf_index, bool) or not isinstance(leaf_index, int) or leaf_index < 0:
            raise ValueError("leaf_index must be a non-negative integer")
        raw_steps = data.get("steps")
        if not isinstance(raw_steps, list):
            raise ValueError("steps must be a list")
        return cls(
            leaf_index=leaf_index,
            leaf_hash=_parse_digest_hex(data.get("leaf_hash"), "leaf_hash"),
            root_hash=_parse_digest_hex(data.get("root_hash"), "root_hash"),
            steps=tuple(ProofStep.from_dict(step) for step in raw_steps),
        )


class MerkleTree:
    def __init__(self, items: Iterable[bytes] = ()) -> None:
        raw_items = [bytes(item) if isinstance(item, bytearray) else item for item in items]
        for item in raw_items:
            if not isinstance(item, bytes):
                raise TypeError("all items must be bytes or bytearray")

        self._items = tuple(raw_items)
        self._levels: list[list[bytes]] = []
        self._build()

    def _build(self) -> None:
        if not self._items:
            return

        current = [hash_leaf(item) for item in self._items]
        self._levels.append(current)

        while len(current) > 1:
            next_level: list[bytes] = []
            for i in range(0, len(current), 2):
                if i + 1 < len(current):
                    next_level.append(hash_nodes(current[i], current[i + 1]))
                else:
                    # Promote odd trailing node without duplicating to avoid second-preimage ambiguity.
                    next_level.append(current[i])
            self._levels.append(next_level)
            current = next_level

    def __len__(self) -> int:
        return len(self._items)

    @property
    def root_hash(self) -> bytes:
        if not self._levels:
            return _EMPTY_ROOT
        return self._levels[-1][0]

    @property
    def root_hex(self) -> str:
        return self.root_hash.hex()

    @property
    def leaf_hashes(self) -> tuple[bytes, ...]:
        if not self._levels:
            return ()
        return tuple(self._levels[0])

    def proof(self, index: int) -> MerkleProof:
        count = len(self._items)
        if count == 0:
            raise IndexError("cannot generate proof for an empty MerkleTree")
        if index < 0:
            index += count
        if index < 0 or index >= count:
            raise IndexError(f"leaf index {index} out of range for {count} leaves")

        steps: list[ProofStep] = []
        idx = index
        for level in self._levels[:-1]:
            if idx % 2 == 0:
                if idx + 1 < len(level):
                    steps.append(ProofStep(sibling_hash=level[idx + 1], is_left=False))
            else:
                steps.append(ProofStep(sibling_hash=level[idx - 1], is_left=True))
            idx //= 2

        return MerkleProof(
            leaf_index=index,
            leaf_hash=self._levels[0][index],
            root_hash=self.root_hash,
            steps=tuple(steps),
        )

    @staticmethod
    def verify_proof(data: bytes, proof: MerkleProof) -> bool:
        current = hash_leaf(data)
        if current != proof.leaf_hash:
            return False

        for step in proof.steps:
            if step.is_left:
                current = hash_nodes(step.sibling_hash, current)
            else:
                current = hash_nodes(current, step.sibling_hash)

        return current == proof.root_hash
