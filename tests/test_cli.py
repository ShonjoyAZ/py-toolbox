"""Tests for :mod:`pytoolbox.cli`, driven through ``main`` with captured output."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from collections.abc import Iterator, Sequence
from pathlib import Path

from pytoolbox import __version__
from pytoolbox.cli import main


class _Tty(io.StringIO):
    """Stand-in for an interactive terminal: no piped input available."""

    def isatty(self) -> bool:
        return True


@contextlib.contextmanager
def patched_stdin(stream: io.StringIO) -> Iterator[None]:
    original = sys.stdin
    sys.stdin = stream
    try:
        yield
    finally:
        sys.stdin = original


def run_cli(argv: Sequence[str], stdin: str | None = None) -> tuple[int, str, str]:
    """Run ``main`` and return ``(exit_code, stdout, stderr)``."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        if stdin is None:
            code = main(list(argv))
        else:
            with patched_stdin(io.StringIO(stdin)):
                code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


def run_cli_with_tty(argv: Sequence[str]) -> tuple[int, str, str]:
    """Run ``main`` pretending stdin is an interactive terminal."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        with patched_stdin(_Tty()):
            code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class VersionTests(unittest.TestCase):
    def test_version_flag(self) -> None:
        with self.assertRaises(SystemExit) as caught:
            run_cli(["--version"])
        self.assertEqual(caught.exception.code, 0)

    def test_version_matches_package(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            main(["--version"])
        self.assertEqual(out.getvalue().strip(), f"pytoolbox {__version__}")

    def test_subcommand_is_required(self) -> None:
        with self.assertRaises(SystemExit) as caught:
            run_cli([])
        self.assertEqual(caught.exception.code, 2)


class HelpTests(unittest.TestCase):
    def test_help_lists_every_subcommand(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            main(["--help"])
        text = out.getvalue()
        for command in ("slug", "size", "duration", "wrap", "json-pretty"):
            self.assertIn(command, text)


