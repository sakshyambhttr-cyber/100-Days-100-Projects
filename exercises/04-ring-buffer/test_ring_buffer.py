"""Unit tests for RingBuffer."""

import unittest

from ring_buffer import BufferFullError, RingBuffer


class TestRingBuffer(unittest.TestCase):
    def test_overwrite_drops_oldest(self) -> None:
        rb: RingBuffer[int] = RingBuffer(3, overwrite=True)
        for v in (1, 2, 3, 4):
            rb.push(v)
        self.assertEqual([rb.pop(), rb.pop(), rb.pop()], [2, 3, 4])

    def test_strict_mode_raises(self) -> None:
        rb: RingBuffer[int] = RingBuffer(2, overwrite=False)
        rb.push(1)
        rb.push(2)
        with self.assertRaises(BufferFullError):
            rb.push(3)


if __name__ == "__main__":
    unittest.main()
