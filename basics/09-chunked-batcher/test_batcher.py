"""Unit tests for batched."""

import unittest

from batcher import batched


class TestBatcher(unittest.TestCase):
    def test_batches_and_empty(self) -> None:
        self.assertEqual(list(batched(range(7), 3)), [[0, 1, 2], [3, 4, 5], [6]])
        self.assertEqual(list(batched([], 3)), [])


if __name__ == "__main__":
    unittest.main()
