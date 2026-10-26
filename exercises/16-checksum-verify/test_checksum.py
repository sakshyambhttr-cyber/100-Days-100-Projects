"""Unit tests for checksum."""

import hashlib
import io
import unittest

from checksum import sha256_stream, verify_sha256


class TestChecksum(unittest.TestCase):
    def test_matches_direct_hash(self) -> None:
        payload = b"hello world" * 1000
        expected = hashlib.sha256(payload).hexdigest()
        self.assertEqual(sha256_stream(io.BytesIO(payload), chunk_size=64), expected)
        self.assertTrue(verify_sha256(io.BytesIO(payload), expected.upper()))


if __name__ == "__main__":
    unittest.main()
