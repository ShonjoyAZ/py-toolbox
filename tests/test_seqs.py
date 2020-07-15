"""Tests for :mod:`pytoolbox.seqs`."""

from __future__ import annotations

import unittest
from dataclasses import dataclass

from pytoolbox.seqs import (
    chunks,
    first_or_none,
    flatten,
    group_by,
    partition,
    sliding_window,
    unique_preserve_order,
)


@dataclass
class Item:
    name: str
    category: str


class ChunksTests(unittest.TestCase):
    def test_even_split(self) -> None:
        self.assertEqual(list(chunks([1, 2, 3, 4], 2)), [[1, 2], [3, 4]])

    def test_remainder_stays_in_last_chunk(self) -> None:
        self.assertEqual(list(chunks([1, 2, 3, 4, 5], 2)), [[1, 2], [3, 4], [5]])

    def test_size_one_and_oversized(self) -> None:
        self.assertEqual(list(chunks([1, 2, 3], 1)), [[1], [2], [3]])
        self.assertEqual(list(chunks([1, 2], 5)), [[1, 2]])

    def test_empty_input(self) -> None:
        self.assertEqual(list(chunks([], 3)), [])

    def test_accepts_any_iterable(self) -> None:
        self.assertEqual(list(chunks(iter("abcde"), 2)), [["a", "b"], ["c", "d"], ["e"]])
        self.assertEqual(list(chunks((x * 2 for x in range(3)), 2)), [[0, 2], [4]])

    def test_invalid_size(self) -> None:
        for size in (0, -1):
            with self.subTest(size=size):
                with self.assertRaises(ValueError):
                    list(chunks([1, 2], size))


class UniquePreserveOrderTests(unittest.TestCase):
    def test_removes_duplicates(self) -> None:
        self.assertEqual(unique_preserve_order([3, 1, 3, 2, 1]), [3, 1, 2])

    def test_empty(self) -> None:
        self.assertEqual(unique_preserve_order([]), [])

    def test_unhashable_items(self) -> None:
        self.assertEqual(unique_preserve_order([[1], [1], [2], [1]]), [[1], [2]])

    def test_mixed_types(self) -> None:
        self.assertEqual(unique_preserve_order([1, "1", 1.0, "1"]), [1, "1"])


class FlattenTests(unittest.TestCase):
    def test_recursive_flatten(self) -> None:
        self.assertEqual(flatten([1, [2, [3, [4]]]]), [1, 2, 3, 4])

    def test_depth_limit(self) -> None:
        nested = [1, [2, [3, [4]]]]
        self.assertEqual(flatten(nested, depth=0), nested)
        self.assertEqual(flatten(nested, depth=1), [1, 2, [3, [4]]])
        self.assertEqual(flatten(nested, depth=2), [1, 2, 3, [4]])

    def test_strings_and_mappings_are_leaves(self) -> None:
        self.assertEqual(flatten(["ab", "cd"]), ["ab", "cd"])
        self.assertEqual(flatten([{"a": 1}, [{"b": 2}]]), [{"a": 1}, {"b": 2}])

    def test_generators_and_tuples(self) -> None:
        self.assertEqual(flatten([(1, 2), (x for x in (3, 4))]), [1, 2, 3, 4])

    def test_empty_and_invalid_depth(self) -> None:
        self.assertEqual(flatten([]), [])
        with self.assertRaises(ValueError):
            flatten([1], depth=-1)


class GroupByTests(unittest.TestCase):
    def test_callable_key(self) -> None:
        self.assertEqual(
            group_by(["ant", "bee", "ape"], key=lambda word: word[0]),
            {"a": ["ant", "ape"], "b": ["bee"]},
        )

    def test_attribute_key(self) -> None:
        items = [Item("a", "x"), Item("b", "y"), Item("c", "x")]
        grouped = group_by(items, key="category")
        self.assertEqual(list(grouped), ["x", "y"])
        self.assertEqual([item.name for item in grouped["x"]], ["a", "c"])

    def test_mapping_key(self) -> None:
        rows = [{"kind": "a", "v": 1}, {"kind": "b", "v": 2}, {"kind": "a", "v": 3}]
        self.assertEqual(group_by(rows, key="kind"), {"a": [rows[0], rows[2]], "b": [rows[1]]})

    def test_empty(self) -> None:
        self.assertEqual(group_by([], key=lambda item: item), {})

    def test_invalid_key(self) -> None:
        with self.assertRaises(TypeError):
            group_by([1], key=1)  # type: ignore[arg-type]
        with self.assertRaises(KeyError):
            group_by([1], key="missing")


class PartitionTests(unittest.TestCase):
    def test_splits_preserving_order(self) -> None:
        self.assertEqual(partition(range(6), lambda n: n % 2 == 0), ([0, 2, 4], [1, 3, 5]))

    def test_all_on_one_side(self) -> None:
        self.assertEqual(partition([1, 2], lambda n: n > 0), ([1, 2], []))
        self.assertEqual(partition([], lambda n: True), ([], []))

    def test_works_on_strings(self) -> None:
        vowels, consonants = partition("hello", lambda char: char in "aeiou")
        self.assertEqual(vowels, ["e", "o"])
        self.assertEqual(consonants, ["h", "l", "l"])


class SlidingWindowTests(unittest.TestCase):
    def test_overlapping_windows(self) -> None:
        self.assertEqual(list(sliding_window([1, 2, 3, 4], 2)), [(1, 2), (2, 3), (3, 4)])

    def test_step(self) -> None:
        self.assertEqual(list(sliding_window([1, 2, 3, 4], 2, step=2)), [(1, 2), (3, 4)])
        self.assertEqual(list(sliding_window([1, 2, 3, 4, 5], 3, step=2)), [(1, 2, 3), (3, 4, 5)])

    def test_window_larger_than_input(self) -> None:
        self.assertEqual(list(sliding_window([1, 2], 3)), [])
        self.assertEqual(list(sliding_window([], 1)), [])

    def test_full_window(self) -> None:
        self.assertEqual(list(sliding_window([1, 2, 3], 3)), [(1, 2, 3)])

    def test_accepts_iterables(self) -> None:
        self.assertEqual(list(sliding_window(iter("abc"), 2)), [("a", "b"), ("b", "c")])

    def test_invalid_arguments(self) -> None:
        with self.assertRaises(ValueError):
            list(sliding_window([1], 0))
        with self.assertRaises(ValueError):
            list(sliding_window([1], 1, step=0))


class FirstOrNoneTests(unittest.TestCase):
    def test_with_predicate(self) -> None:
        self.assertEqual(first_or_none([1, 2, 3], lambda n: n > 1), 2)
        self.assertIsNone(first_or_none([1, 2, 3], lambda n: n > 5))

    def test_without_predicate(self) -> None:
        self.assertEqual(first_or_none([1, 2, 3]), 1)
        self.assertIsNone(first_or_none([]))

    def test_short_circuits(self) -> None:
        def explode(value: int) -> bool:
            if value > 1:
                raise AssertionError("iterated too far")
            return True

        self.assertEqual(first_or_none([1, 2, 3], explode), 1)


if __name__ == "__main__":
    unittest.main()
