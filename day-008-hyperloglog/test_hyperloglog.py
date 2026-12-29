"""Unit tests for HyperLogLog."""

from __future__ import annotations

import unittest

from hyperloglog import HyperLogLog


class HyperLogLogTests(unittest.TestCase):
    def test_invalid_precision_raises(self) -> None:
        with self.assertRaises(ValueError):
            HyperLogLog(3)
        with self.assertRaises(ValueError):
            HyperLogLog(17)
        with self.assertRaises(TypeError):
            HyperLogLog(True)  # type: ignore[arg-type]

    def test_empty_count_and_properties(self) -> None:
        hll = HyperLogLog(10)
        self.assertEqual(hll.precision, 10)
        self.assertEqual(hll.num_registers, 1024)
        self.assertAlmostEqual(hll.standard_error, 1.04 / 32.0)
        self.assertEqual(hll.count(), 0)
        self.assertEqual(len(hll), 0)

    def test_duplicates_and_distinct_types(self) -> None:
        hll = HyperLogLog(10)
        self.assertTrue(hll.add("42"))
        self.assertFalse(hll.add("42"))
        hll.add(b"42")
        hll.add(bytearray(b"42"))
        hll.add(42)
        hll.add(-42)
        self.assertEqual(hll.count(), 4)

        with self.assertRaises(TypeError):
            hll.add(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            hll.add(3.14)  # type: ignore[arg-type]

    def test_small_range_linear_counting_accuracy(self) -> None:
        hll = HyperLogLog(12)
        hll.add_many(f"session:{i}" for i in range(500))
        est = hll.count()
        self.assertGreater(est, 450)
        self.assertLess(est, 550)

    def test_large_cardinality_within_error_bounds(self) -> None:
        hll = HyperLogLog(12)
        true_n = 25000
        hll.add_many(f"user:{i}" for i in range(true_n))
        for i in range(5000):
            hll.add(f"user:{i}")
        est = hll.count()
        rel_err = abs(est - true_n) / true_n
        self.assertLess(rel_err, 4 * hll.standard_error)

    def test_merge_and_union_match_full_stream(self) -> None:
        left = HyperLogLog(10)
        right = HyperLogLog(10)
        full = HyperLogLog(10)

        for i in range(0, 1500):
            item = f"k:{i}"
            left.add(item)
            full.add(item)
        for i in range(750, 2250):
            item = f"k:{i}"
            right.add(item)
            full.add(item)

        unioned = left | right
        self.assertEqual(unioned.count(), full.count())

        left.merge(right)
        self.assertEqual(left.count(), full.count())

        with self.assertRaises(ValueError):
            left.merge(HyperLogLog(8))
        with self.assertRaises(TypeError):
            left.merge("not-an-hll")  # type: ignore[arg-type]

    def test_binary_serialization_round_trip_and_validation(self) -> None:
        hll = HyperLogLog(8)
        hll.add_many(range(1000))
        payload = hll.to_bytes()
        restored = HyperLogLog.from_bytes(payload)

        self.assertEqual(restored.precision, hll.precision)
        self.assertEqual(restored.count(), hll.count())

        with self.assertRaises(ValueError):
            HyperLogLog.from_bytes(b"BAD1" + payload[4:])
        with self.assertRaises(ValueError):
            HyperLogLog.from_bytes(payload[:-1])
        with self.assertRaises(ValueError):
            corrupted = bytearray(payload)
            corrupted[5] = 250
            HyperLogLog.from_bytes(bytes(corrupted))

    def test_clear_resets_registers(self) -> None:
        hll = HyperLogLog(8)
        hll.add_many(f"item:{i}" for i in range(200))
        self.assertGreater(hll.count(), 0)
        hll.clear()
        self.assertEqual(hll.count(), 0)


if __name__ == "__main__":
    unittest.main()
