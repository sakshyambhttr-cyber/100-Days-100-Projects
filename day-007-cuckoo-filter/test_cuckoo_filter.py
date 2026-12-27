"""Unit tests for CuckooFilter."""

from __future__ import annotations

import unittest

from cuckoo_filter import CuckooFilter


class CuckooFilterTests(unittest.TestCase):
    def test_invalid_configuration_raises(self) -> None:
        with self.assertRaises(ValueError):
            CuckooFilter(0)
        with self.assertRaises(ValueError):
            CuckooFilter(16, bucket_size=0)
        with self.assertRaises(ValueError):
            CuckooFilter(16, fingerprint_bits=3)
        with self.assertRaises(ValueError):
            CuckooFilter(16, fingerprint_bits=33)
        with self.assertRaises(ValueError):
            CuckooFilter(16, max_kicks=0)

    def test_capacity_rounds_up_to_power_of_two_buckets(self) -> None:
        cf = CuckooFilter(10, bucket_size=4)
        self.assertEqual(cf.num_buckets, 4)
        self.assertEqual(cf.capacity, 16)

        single = CuckooFilter(2, bucket_size=4)
        self.assertEqual(single.num_buckets, 1)
        self.assertEqual(single.capacity, 4)

    def test_add_contains_and_delete(self) -> None:
        cf = CuckooFilter(128, seed=42)
        items = [f"user:{i}" for i in range(60)]
        for item in items:
            self.assertTrue(cf.add(item))

        self.assertEqual(len(cf), 60)
        for item in items:
            self.assertIn(item, cf)

        for item in items[:30]:
            self.assertTrue(cf.delete(item))

        self.assertEqual(len(cf), 30)
        for item in items[30:]:
            self.assertIn(item, cf)
        self.assertFalse(cf.delete("never-added"))

    def test_bytes_bytearray_and_str_are_distinct_and_supported(self) -> None:
        cf = CuckooFilter(64, fingerprint_bits=32, seed=1)
        self.assertTrue(cf.add("alpha"))
        self.assertTrue(cf.add(b"alpha"))
        self.assertIn("alpha", cf)
        self.assertIn(b"alpha", cf)
        self.assertIn(bytearray(b"alpha"), cf)
        self.assertNotIn(12345, cf)

        with self.assertRaises(TypeError):
            cf.add(12345)  # type: ignore[arg-type]

        self.assertTrue(cf.delete("alpha"))
        self.assertIn(b"alpha", cf)

    def test_duplicate_insertions_survive_single_delete(self) -> None:
        cf = CuckooFilter(32, seed=7)
        self.assertTrue(cf.add("dup"))
        self.assertTrue(cf.add("dup"))
        self.assertEqual(len(cf), 2)

        self.assertTrue(cf.delete("dup"))
        self.assertEqual(len(cf), 1)
        self.assertIn("dup", cf)
        self.assertTrue(cf.delete("dup"))
        self.assertEqual(len(cf), 0)
        self.assertNotIn("dup", cf)

    def test_high_load_relocates_and_rolls_back_cleanly_when_full(self) -> None:
        cf = CuckooFilter(16, bucket_size=2, fingerprint_bits=16, max_kicks=200, seed=99)
        inserted: list[str] = []
        failed_item: str | None = None

        for i in range(64):
            key = f"item-{i}"
            if cf.add(key):
                inserted.append(key)
            else:
                failed_item = key
                break

        self.assertIsNotNone(failed_item)
        self.assertGreater(len(inserted), 0)
        self.assertEqual(len(cf), len(inserted))
        self.assertGreater(cf.load_factor, 0.5)

        for key in inserted:
            self.assertIn(key, cf)

        snapshot = [list(b) for b in cf._buckets]
        self.assertFalse(cf.add("extra-overflow-item"))
        self.assertEqual(cf._buckets, snapshot)
        self.assertEqual(len(cf), len(inserted))

    def test_false_positive_rate_within_expected_bounds(self) -> None:
        cf = CuckooFilter(2048, bucket_size=4, fingerprint_bits=16, seed=123)
        for i in range(1000):
            self.assertTrue(cf.add(f"present-{i}"))

        false_positives = sum(
            1 for i in range(2000) if f"absent-{i}" in cf
        )
        self.assertLess(false_positives, 5)

    def test_clear_resets_state(self) -> None:
        cf = CuckooFilter(32, seed=5)
        for i in range(10):
            cf.add(f"k-{i}")
        cf.clear()
        self.assertEqual(len(cf), 0)
        self.assertEqual(cf.load_factor, 0.0)
        self.assertNotIn("k-0", cf)


if __name__ == "__main__":
    unittest.main()
