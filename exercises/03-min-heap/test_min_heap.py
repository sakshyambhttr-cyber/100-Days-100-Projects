"""Unit tests for MinHeap."""

import unittest

from min_heap import MinHeap


class TestMinHeap(unittest.TestCase):
    def test_push_pop_sorted_order(self) -> None:
        heap: MinHeap[int] = MinHeap()
        for val in (7, 2, 9, 1, 5, 3):
            heap.push(val)
        out = [heap.pop() for _ in range(len(heap))]
        self.assertEqual(out, [1, 2, 3, 5, 7, 9])

    def test_empty_raises(self) -> None:
        heap: MinHeap[int] = MinHeap()
        with self.assertRaises(IndexError):
            heap.pop()


if __name__ == "__main__":
    unittest.main()
