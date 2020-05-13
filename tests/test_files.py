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


class SafeWriteTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def test_writes_and_creates_parents(self) -> None:
        target = safe_write(self.root / "nested" / "file.txt", "hello\n")
        self.assertEqual(target.read_text(encoding="utf-8"), "hello\n")

    def test_overwrites_existing_content(self) -> None:
        path = self.root / "file.txt"
        path.write_text("old content that is longer", encoding="utf-8")
        safe_write(path, "new")
        self.assertEqual(path.read_text(encoding="utf-8"), "new")

    def test_leaves_no_temp_files_behind(self) -> None:
        safe_write(self.root / "file.txt", "data")
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ["file.txt"])

    def test_failed_write_keeps_target_and_cleans_up(self) -> None:
        blocked = self.root / "blocked"
        blocked.mkdir()
        (blocked / "keep.txt").write_text("keep", encoding="utf-8")
        with self.assertRaises(OSError):
            safe_write(blocked, "cannot replace a directory")
        self.assertTrue(blocked.is_dir())
        self.assertEqual((blocked / "keep.txt").read_text(encoding="utf-8"), "keep")
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ["blocked"])

    def test_custom_encoding(self) -> None:
        target = safe_write(self.root / "latin.txt", "café", encoding="latin-1")
        self.assertEqual(target.read_bytes(), b"caf\xe9")


class WalkFilteredTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        for relative in (
            "a.py",
            "b.txt",
            "build/e.js",
            "pkg/c.py",
            "pkg/deep/d.py",
            "pkg/__pycache__/e.pyc",
        ):
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x", encoding="utf-8")

    def names(self, paths: list[Path]) -> list[str]:
        return [path.relative_to(self.root).as_posix() for path in paths]

    def test_walks_everything_by_default(self) -> None:
        self.assertEqual(
            self.names(walk_filtered(self.root)),
            [
                "a.py",
                "b.txt",
                "build/e.js",
                "pkg/__pycache__/e.pyc",
                "pkg/c.py",
                "pkg/deep/d.py",
            ],
        )

    def test_include_globs(self) -> None:
        self.assertEqual(
            self.names(walk_filtered(self.root, include=["*.py"])),
            ["a.py", "pkg/c.py", "pkg/deep/d.py"],
        )
        # fnmatch stars cross directory separators, so pkg/*.py is unbounded.
        self.assertEqual(
            self.names(walk_filtered(self.root, include=["pkg/*.py"])),
            ["pkg/c.py", "pkg/deep/d.py"],
        )
        self.assertEqual(self.names(walk_filtered(self.root, include=["*.md"])), [])

    def test_exclude_globs_and_directories(self) -> None:
        self.assertEqual(
            self.names(walk_filtered(self.root, exclude=["*.pyc", "__pycache__", "build"])),
            ["a.py", "b.txt", "pkg/c.py", "pkg/deep/d.py"],
        )
        self.assertEqual(
            self.names(walk_filtered(self.root, exclude=["pkg/*"])),
            ["a.py", "b.txt", "build/e.js"],
        )

    def test_include_and_exclude_combine(self) -> None:
        self.assertEqual(
            self.names(walk_filtered(self.root, include=["*.py"], exclude=["pkg/deep/*"])),
            ["a.py", "pkg/c.py"],
        )

    def test_results_are_sorted(self) -> None:
        paths = self.names(walk_filtered(self.root))
        self.assertEqual(paths, sorted(paths))

    def test_missing_directory(self) -> None:
        with self.assertRaises(NotADirectoryError):
            walk_filtered(self.root / "nope")


