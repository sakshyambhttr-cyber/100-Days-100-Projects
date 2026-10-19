"""Unit tests for matrix."""

import unittest

from matrix import rotate_clockwise, spiral_order


class TestMatrix(unittest.TestCase):
    def test_rotate_and_spiral(self) -> None:
        m = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
        self.assertEqual(rotate_clockwise(m), [[7, 4, 1], [8, 5, 2], [9, 6, 3]])
        self.assertEqual(spiral_order(m), [1, 2, 3, 6, 9, 8, 7, 4, 5])


if __name__ == "__main__":
    unittest.main()
