"""Streaming SHA-256 digest helper."""

from __future__ import annotations

import hashlib
from typing import BinaryIO


def sha256_stream(stream: BinaryIO, chunk_size: int = 8192) -> str:
    """Compute hex SHA-256 digest from a binary stream without loading all into RAM."""
    digest = hashlib.sha256()
    while True:
        chunk = stream.read(chunk_size)
        if not chunk:
            break
        digest.update(chunk)
    return digest.hexdigest()


def verify_sha256(stream: BinaryIO, expected_hex: str) -> bool:
    return sha256_stream(stream) == expected_hex.lower().strip()
