"""Unit tests for structures."""

import unittest

from structures import MinStack, TwoStackQueue


class TestStructures(unittest.TestCase):
    def test_min_stack_and_queue(self) -> None:
        ms = MinStack()
        for v in (5, 2, 8, 1):
            ms.push(v)
        self.assertEqual(ms.get_min(), 1)
        self.assertEqual(ms.pop(), 1)
        self.assertEqual(ms.get_min(), 2)

        q: TwoStackQueue[str] = TwoStackQueue()
        q.enqueue("a")
        q.enqueue("b")
        self.assertEqual(q.dequeue(), "a")
        q.enqueue("c")
        self.assertEqual([q.dequeue(), q.dequeue()], ["b", "c"])


if __name__ == "__main__":
    unittest.main()
