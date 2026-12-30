import random
import unittest

from radix_tree import RadixTree


class RadixTreeTests(unittest.TestCase):
    def test_insert_get_and_overwrite(self) -> None:
        tree: RadixTree[int] = RadixTree()
        self.assertEqual(len(tree), 0)

        self.assertTrue(tree.insert("apple", 1))
        self.assertTrue(tree.insert("app", 2))
        self.assertTrue(tree.insert("apricot", 3))
        self.assertFalse(tree.insert("app", 20))

        self.assertEqual(len(tree), 3)
        self.assertEqual(tree["apple"], 1)
        self.assertEqual(tree.get("app"), 20)
        self.assertEqual(tree.get("apricot"), 3)
        self.assertIsNone(tree.get("ap"))
        self.assertEqual(tree.get("ap", -1), -1)
        self.assertIn("apple", tree)
        self.assertNotIn("ap", tree)

    def test_empty_key_handling(self) -> None:
        tree: RadixTree[str] = RadixTree()
        self.assertTrue(tree.insert("", "root"))
        self.assertFalse(tree.insert("", "root2"))
        self.assertIn("", tree)
        self.assertEqual(tree[""], "root2")
        self.assertEqual(len(tree), 1)

        self.assertEqual(tree.longest_prefix("anything"), ("", "root2"))
        self.assertTrue(tree.delete(""))
        self.assertFalse(tree.delete(""))
        self.assertNotIn("", tree)
        self.assertIsNone(tree.longest_prefix("anything"))

    def test_longest_prefix_routing(self) -> None:
        routes: RadixTree[str] = RadixTree()
        routes["/"] = "root"
        routes["/api"] = "api_root"
        routes["/api/v1/users"] = "users_v1"
        routes["/api/v2"] = "api_v2"

        self.assertEqual(routes.longest_prefix("/"), ("/", "root"))
        self.assertEqual(routes.longest_prefix("/health"), ("/", "root"))
        self.assertEqual(routes.longest_prefix("/api/v1"), ("/api", "api_root"))
        self.assertEqual(routes.longest_prefix("/api/v1/users/42"), ("/api/v1/users", "users_v1"))
        self.assertEqual(routes.longest_prefix("/api/v2/items"), ("/api/v2", "api_v2"))

    def test_prefix_items_sorted_and_mid_edge(self) -> None:
        tree: RadixTree[int] = RadixTree()
        for idx, word in enumerate(["romane", "romanus", "romulus", "rubens", "ruber", "rubicon"]):
            tree[word] = idx

        self.assertEqual(
            tree.prefix_items("rom"),
            [("romane", 0), ("romanus", 1), ("romulus", 2)],
        )
        self.assertEqual(
            tree.prefix_items("ro"),
            [("romane", 0), ("romanus", 1), ("romulus", 2)],
        )
        self.assertEqual(
            tree.prefix_items("rub"),
            [("rubens", 3), ("ruber", 4), ("rubicon", 5)],
        )
        self.assertEqual(tree.prefix_items("z"), [])
        self.assertEqual(list(tree.keys()), ["romane", "romanus", "romulus", "rubens", "ruber", "rubicon"])

    def test_delete_compacts_nodes(self) -> None:
        tree: RadixTree[int] = RadixTree()
        tree["romane"] = 1
        tree["romanus"] = 2
        tree["romulus"] = 3
        self.assertGreater(tree.node_count(), 2)

        self.assertFalse(tree.delete("rom"))
        self.assertFalse(tree.delete("roman"))
        self.assertTrue(tree.delete("romane"))
        self.assertTrue(tree.delete("romanus"))

        self.assertEqual(list(tree.items()), [("romulus", 3)])
        self.assertEqual(tree.node_count(), 2)

        del tree["romulus"]
        self.assertEqual(len(tree), 0)
        self.assertEqual(tree.node_count(), 1)

        with self.assertRaises(KeyError):
            del tree["romulus"]

    def test_type_errors_and_missing_getitem(self) -> None:
        tree: RadixTree[int] = RadixTree()
        self.assertNotIn(123, tree)
        with self.assertRaises(KeyError):
            _ = tree["missing"]
        with self.assertRaises(TypeError):
            tree.insert(123, 1)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            tree.get(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            tree.delete(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            tree.longest_prefix(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            tree.prefix_items(123)  # type: ignore[arg-type]

    def test_randomized_differential_against_dict(self) -> None:
        rng = random.Random(42)
        alphabet = "abc"
        tree: RadixTree[int] = RadixTree()
        ref: dict[str, int] = {}

        for step in range(250):
            key = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 6)))
            op = rng.random()
            if op < 0.55:
                is_new = tree.insert(key, step)
                self.assertEqual(is_new, key not in ref)
                ref[key] = step
            elif op < 0.8:
                deleted = tree.delete(key)
                self.assertEqual(deleted, key in ref)
                ref.pop(key, None)
            else:
                self.assertEqual(tree.get(key), ref.get(key))

            self.assertEqual(len(tree), len(ref))
            if step % 25 == 0:
                self.assertEqual(list(tree.items()), sorted(ref.items()))
                probe = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 7)))
                candidates = [(k, v) for k, v in ref.items() if probe.startswith(k)]
                expected_longest = max(candidates, key=lambda kv: len(kv[0])) if candidates else None
                self.assertEqual(tree.longest_prefix(probe), expected_longest)

                pref = probe[:2]
                expected_pref = sorted((k, v) for k, v in ref.items() if k.startswith(pref))
                self.assertEqual(tree.prefix_items(pref), expected_pref)


if __name__ == "__main__":
    unittest.main()
