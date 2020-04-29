"""Tests for :mod:`pytoolbox.files`."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from pytoolbox.files import (
    human_size,
    read_json,
    safe_write,
    tail,
    unique_path,
    walk_filtered,
    write_json,
)


class HumanSizeTests(unittest.TestCase):
    def test_byte_boundary(self) -> None:
        self.assertEqual(human_size(0), "0 B")
        self.assertEqual(human_size(1), "1 B")
        self.assertEqual(human_size(999), "999 B")
        self.assertEqual(human_size(1023), "1023 B")
        self.assertEqual(human_size(1024), "1.0 KB")

    def test_larger_units(self) -> None:
        self.assertEqual(human_size(1536), "1.5 KB")
        self.assertEqual(human_size(1024 ** 2), "1.0 MB")
        self.assertEqual(human_size(1024 ** 3 * 2), "2.0 GB")
        self.assertEqual(human_size(1024 ** 4), "1.0 TB")

    def test_precision(self) -> None:
        self.assertEqual(human_size(1536, precision=0), "2 KB")
        self.assertEqual(human_size(1536, precision=3), "1.500 KB")
        self.assertEqual(human_size(1023, precision=3), "1023 B")

    def test_negative_and_iec_labels(self) -> None:
        self.assertEqual(human_size(-2048), "-2.0 KB")
        self.assertEqual(human_size(1024, binary_units=True), "1.0 KiB")
        self.assertEqual(human_size(1024 ** 2, binary_units=True), "1.0 MiB")
        self.assertEqual(human_size(1023, binary_units=True), "1023 B")

    def test_validation(self) -> None:
        with self.assertRaises(ValueError):
            human_size(1024, precision=-1)


