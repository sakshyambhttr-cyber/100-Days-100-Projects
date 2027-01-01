import random
import unittest

from skip_list import SkipList


class SkipListTests(unittest.TestCase):
    def test_validation_errors(self) -> None:
        with self.assertRaises(ValueError):
            SkipList(max_level=0)
        with self.assertRaises(ValueError):
            SkipList(p=0.0)
        with self.assertRaises(ValueError):
            SkipList(p=1.0)

    def test_insert_get_overwrite_and_delete(self) -> None:
        sl: SkipList[int, str] = SkipList(seed=7)
        self.assertFalse(bool(sl))
        self.assertEqual(len(sl), 0)

        self.assertTrue(sl.insert(20, "twenty"))
        self.assertTrue(sl.insert(10, "ten"))
        self.assertTrue(sl.insert(30, "thirty"))
        self.assertFalse(sl.insert(20, "twenty-updated"))

        self.assertTrue(bool(sl))
        self.assertEqual(len(sl), 3)
        self.assertEqual(sl[20], "twenty-updated")
        self.assertEqual(sl.get(10), "ten")
        self.assertIsNone(sl.get(99))
        self.assertEqual(sl.get(99, "fallback"), "fallback")
        self.assertIn(30, sl)
        self.assertNotIn(25, sl)

        self.assertFalse(sl.delete(25))
        self.assertTrue(sl.delete(20))
        self.assertEqual(len(sl), 2)
        self.assertNotIn(20, sl)
        self.assertEqual(list(sl.items()), [(10, "ten"), (30, "thirty")])

        del sl[10]
        self.assertEqual(list(sl.keys()), [30])
        self.assertEqual(list(sl.values()), ["thirty"])
        with self.assertRaises(KeyError):
            _ = sl[10]
        with self.assertRaises(KeyError):
            del sl[10]

    def test_min_max_pop_min_and_clear(self) -> None:
        sl: SkipList[int, int] = SkipList(seed=11)
        self.assertIsNone(sl.min_item())
        self.assertIsNone(sl.max_item())
        with self.assertRaises(KeyError):
            sl.pop_min()

        for k in [50, 10, 40, 20, 30]:
            sl[k] = k * 2

        self.assertEqual(sl.min_item(), (10, 20))
        self.assertEqual(sl.max_item(), (50, 100))
        self.assertEqual(sl.pop_min(), (10, 20))
        self.assertEqual(sl.min_item(), (20, 40))
        self.assertEqual(len(sl), 4)

        sl.clear()
        self.assertEqual(len(sl), 0)
        self.assertIsNone(sl.min_item())
        self.assertIsNone(sl.max_item())
        self.assertEqual(list(sl.items()), [])

    def test_floor_ceiling_and_range_scan(self) -> None:
        sl: SkipList[int, str] = SkipList(seed=3)
        for k in [10, 20, 30, 40, 50]:
            sl[k] = f"v{k}"

        self.assertIsNone(sl.floor(5))
        self.assertEqual(sl.floor(10), (10, "v10"))
        self.assertEqual(sl.floor(25), (20, "v20"))
        self.assertEqual(sl.floor(99), (50, "v50"))

        self.assertEqual(sl.ceiling(5), (10, "v10"))
        self.assertEqual(sl.ceiling(20), (20, "v20"))
        self.assertEqual(sl.ceiling(25), (30, "v30"))
        self.assertIsNone(sl.ceiling(55))

        self.assertEqual(
            list(sl.range_scan(20, 40)),
            [(20, "v20"), (30, "v30")],
        )
        self.assertEqual(
            list(sl.range_scan(20, 40, inclusive_end=True)),
            [(20, "v20"), (30, "v30"), (40, "v40")],
        )
        self.assertEqual(list(sl.range_scan(40, 20)), [])
        self.assertEqual(list(sl.range_scan(30, 30)), [])
        self.assertEqual(
            list(sl.range_scan(30, 30, inclusive_end=True)),
            [(30, "v30")],
        )
        self.assertEqual(
            list(sl.range_scan(end=25)),
            [(10, "v10"), (20, "v20")],
        )
        self.assertEqual(
            list(sl.range_scan(start=35)),
            [(40, "v40"), (50, "v50")],
        )

    def test_randomized_differential_against_dict(self) -> None:
        rng = random.Random(2027)
        sl: SkipList[int, int] = SkipList(max_level=8, seed=99)
        ref: dict[int, int] = {}

        for step in range(400):
            key = rng.randint(0, 80)
            op = rng.random()
            if op < 0.55:
                is_new = sl.insert(key, step)
                self.assertEqual(is_new, key not in ref)
                ref[key] = step
            elif op < 0.85:
                deleted = sl.delete(key)
                self.assertEqual(deleted, key in ref)
                ref.pop(key, None)
            else:
                self.assertEqual(sl.get(key), ref.get(key))

            self.assertEqual(len(sl), len(ref))
            if step % 25 == 0:
                sorted_ref = sorted(ref.items())
                self.assertEqual(list(sl.items()), sorted_ref)
                self.assertEqual(sl.min_item(), sorted_ref[0] if sorted_ref else None)
                self.assertEqual(sl.max_item(), sorted_ref[-1] if sorted_ref else None)

                probe = rng.randint(-5, 85)
                le = [kv for kv in sorted_ref if kv[0] <= probe]
                ge = [kv for kv in sorted_ref if kv[0] >= probe]
                self.assertEqual(sl.floor(probe), le[-1] if le else None)
                self.assertEqual(sl.ceiling(probe), ge[0] if ge else None)

                lo = rng.randint(0, 80)
                hi = rng.randint(0, 80)
                expected_range = [kv for kv in sorted_ref if lo <= kv[0] < hi]
                self.assertEqual(list(sl.range_scan(lo, hi)), expected_range)


if __name__ == "__main__":
    unittest.main()
