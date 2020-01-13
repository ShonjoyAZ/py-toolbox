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


class SlugCommandTests(unittest.TestCase):
    def test_from_arguments(self) -> None:
        code, out, err = run_cli(["slug", "Café", "del", "Mar!"])
        self.assertEqual((code, out, err), (0, "cafe-del-mar\n", ""))

    def test_from_stdin(self) -> None:
        code, out, _ = run_cli(["slug"], stdin="Ünïcödé Déjà Vu\n")
        self.assertEqual(code, 0)
        self.assertEqual(out, "unicode-deja-vu\n")

    def test_separator_and_max_length(self) -> None:
        self.assertEqual(run_cli(["slug", "hello world", "-s", "_"])[1], "hello_world\n")
        self.assertEqual(run_cli(["slug", "hello world", "-m", "6"])[1], "hello\n")

    def test_empty_replacement(self) -> None:
        code, out, _ = run_cli(["slug", "!!!"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "\n")

    def test_missing_input_reports_usage_error(self) -> None:
        code, out, err = run_cli_with_tty(["slug"])
        self.assertEqual((code, out), (2, ""))
        self.assertIn("no input given", err)


class SizeCommandTests(unittest.TestCase):
    def test_from_arguments(self) -> None:
        code, out, _ = run_cli(["size", "1023", "1024"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "1023 B\n1.0 KB\n")

    def test_from_stdin(self) -> None:
        code, out, _ = run_cli(["size"], stdin="1024, 2048 512\n")
        self.assertEqual(code, 0)
        self.assertEqual(out, "1.0 KB\n2.0 KB\n512 B\n")

    def test_precision_and_iec_flags(self) -> None:
        self.assertEqual(run_cli(["size", "1536", "-p", "0"])[1], "2 KB\n")
        self.assertEqual(run_cli(["size", "1024", "--iec"])[1], "1.0 KiB\n")

    def test_invalid_value(self) -> None:
        code, out, err = run_cli(["size", "12kb"])
        self.assertEqual((code, out), (2, ""))
        self.assertIn("not a byte count", err)

    def test_empty_stdin(self) -> None:
        code, _, err = run_cli(["size"], stdin="")
        self.assertEqual(code, 2)
        self.assertIn("no byte counts", err)


class DurationCommandTests(unittest.TestCase):
    def test_from_arguments(self) -> None:
        code, out, _ = run_cli(["duration", "1h30m"])
        self.assertEqual((code, out), (0, "5400s (1h 30m)\n"))

    def test_multiple_specs(self) -> None:
        code, out, _ = run_cli(["duration", "1h", "30m", "1.5s"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "3600s (1h)\n1800s (30m)\n1.5s (1s)\n")

    def test_from_stdin(self) -> None:
        code, out, _ = run_cli(["duration"], stdin="2d\n90\n")
        self.assertEqual(code, 0)
        self.assertEqual(out, "172800s (2d)\n90s (1m 30s)\n")

    def test_negative_duration_is_a_usage_error(self) -> None:
        code, out, err = run_cli(["duration", "--", "-1h"])
        self.assertEqual((code, out), (2, ""))
        self.assertIn("negative durations", err)

    def test_unparsable_duration(self) -> None:
        code, _, err = run_cli(["duration", "1x"])
        self.assertEqual(code, 2)
        self.assertIn("cannot parse duration", err)


class WrapCommandTests(unittest.TestCase):
    def test_from_arguments(self) -> None:
        code, out, _ = run_cli(["wrap", "one two three four", "-w", "7"])
        self.assertEqual((code, out), (0, "one two\nthree\nfour\n"))

    def test_from_stdin_with_indent(self) -> None:
        code, out, _ = run_cli(["wrap", "-w", "10", "-i", "> "], stdin="alpha beta\n")
        self.assertEqual((code, out), (0, "> alpha\n> beta\n"))

    def test_invalid_width(self) -> None:
        code, _, err = run_cli(["wrap", "text", "-w", "0"])
        self.assertEqual(code, 2)
        self.assertIn("width must be >= 1", err)


class JsonPrettyCommandTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def test_from_literal(self) -> None:
        code, out, _ = run_cli(["json-pretty", '{"b":2,"a":1}', "--sort-keys"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out), {"a": 1, "b": 2})
        self.assertEqual(out, '{\n  "a": 1,\n  "b": 2\n}\n')

    def test_from_file(self) -> None:
        path = self.root / "data.json"
        path.write_text('{"name": "café"}', encoding="utf-8")
        code, out, _ = run_cli(["json-pretty", str(path)])
        self.assertEqual(code, 0)
        self.assertEqual(out, '{\n  "name": "café"\n}\n')

    def test_from_stdin_with_indent(self) -> None:
        code, out, _ = run_cli(["json-pretty", "--indent", "4"], stdin='{"a": [1]}')
        self.assertEqual(code, 0)
        self.assertEqual(out, '{\n    "a": [\n        1\n    ]\n}\n')

    def test_malformed_json(self) -> None:
        code, out, err = run_cli(["json-pretty", "{bad"])
        self.assertEqual((code, out), (1, ""))
        self.assertIn("invalid JSON", err)

    def test_missing_input(self) -> None:
        code, _, err = run_cli_with_tty(["json-pretty"])
        self.assertEqual(code, 2)
        self.assertIn("no input given", err)


if __name__ == "__main__":
    unittest.main()
