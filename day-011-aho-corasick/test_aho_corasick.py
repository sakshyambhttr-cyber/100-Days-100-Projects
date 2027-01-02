"""Unit and randomized differential tests for AhoCorasick."""

from __future__ import annotations

import random
import unittest

from aho_corasick import AhoCorasick, Match


class AhoCorasickTests(unittest.TestCase):
    def test_classic_ushers_overlapping_matches(self) -> None:
        ac = AhoCorasick(["he", "she", "his", "hers"])
        matches = ac.find_all("ushers")
        self.assertEqual(
            [(m.pattern, m.start, m.end) for m in matches],
            [
                ("she", 1, 4),
                ("he", 2, 4),
                ("hers", 2, 6),
            ],
        )

    def test_empty_automaton_and_empty_text(self) -> None:
        ac: AhoCorasick[str] = AhoCorasick()
        self.assertEqual(len(ac), 0)
        self.assertEqual(ac.find_all("anything"), [])
        self.assertFalse(ac.contains_any("anything"))
        self.assertEqual(ac.replace_all("hello", "x"), "hello")

        ac.add("hello")
        self.assertEqual(ac.find_all(""), [])
        self.assertFalse(ac.contains_any(""))
        self.assertEqual(ac.replace_all("", "x"), "")

    def test_rejects_empty_pattern(self) -> None:
        ac: AhoCorasick[str] = AhoCorasick()
        with self.assertRaises(ValueError):
            ac.add("")

    def test_mapping_values_and_overwrite(self) -> None:
        ac = AhoCorasick({"foo": 1, "foobar": 2})
        ac.add("foo", 10)
        self.assertEqual(len(ac), 2)
        self.assertIn("foo", ac)
        self.assertNotIn("baz", ac)

        matches = ac.find_all("foobar")
        self.assertEqual(
            matches,
            [
                Match(start=0, end=3, pattern="foo", value=10),
                Match(start=0, end=6, pattern="foobar", value=2),
            ],
        )

    def test_rebuild_after_incremental_add(self) -> None:
        ac = AhoCorasick(["ab"])
        self.assertTrue(ac.contains_any("cab"))
        self.assertFalse(ac.contains_any("abcde"[:0]))

        ac.add("bc")
        matches = ac.find_all("abcd")
        self.assertEqual([(m.pattern, m.start, m.end) for m in matches], [("ab", 0, 2), ("bc", 1, 3)])

    def test_non_overlapping_leftmost_longest(self) -> None:
        ac = AhoCorasick(["a", "ab", "bc", "abcd"])
        matches = ac.find_all("abcd", allow_overlaps=False)
        self.assertEqual([(m.pattern, m.start, m.end) for m in matches], [("abcd", 0, 4)])

        matches2 = ac.find_all("abcbc", allow_overlaps=False)
        self.assertEqual(
            [(m.pattern, m.start, m.end) for m in matches2],
            [("ab", 0, 2), ("bc", 3, 5)],
        )

    def test_replace_all_static_and_callable(self) -> None:
        ac = AhoCorasick({"TOKEN": "[REDACTED]", "TOK": "[SHORT]"})
        self.assertEqual(
            ac.replace_all("prefix TOKEN and TOK suffix", lambda m: m.value),
            "prefix [REDACTED] and [SHORT] suffix",
        )
        self.assertEqual(ac.replace_all("no hits here", "X"), "no hits here")
        self.assertEqual(ac.replace_all("TOKEN", "***"), "***")

    def test_nested_prefix_suffix_chain(self) -> None:
        ac = AhoCorasick(["a", "aa", "aaa", "aaaa"])
        matches = ac.find_all("aaaa")
        self.assertEqual(len(matches), 10)
        self.assertEqual(
            ac.find_all("aaaa", allow_overlaps=False),
            [Match(start=0, end=4, pattern="aaaa", value="aaaa")],
        )

    def test_differential_against_bruteforce(self) -> None:
        rng = random.Random(20270102)
        alphabet = "abc"
        for _ in range(40):
            patterns = {
                "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 5)))
                for _ in range(rng.randint(1, 15))
            }
            text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 60)))

            ac = AhoCorasick(patterns)
            got = {(m.start, m.end, m.pattern) for m in ac.iter_matches(text)}

            expected: set[tuple[int, int, str]] = set()
            for pat in patterns:
                start = 0
                while True:
                    idx = text.find(pat, start)
                    if idx == -1:
                        break
                    expected.add((idx, idx + len(pat), pat))
                    start = idx + 1

            self.assertEqual(got, expected)


if __name__ == "__main__":
    unittest.main()
