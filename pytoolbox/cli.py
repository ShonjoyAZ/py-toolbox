"""Command line interface for :mod:`pytoolbox`.

Each subcommand accepts its input either as arguments or on standard input, so
``pytoolbox`` composes inside shell pipelines.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Sequence
from pathlib import Path

from . import __version__
from .dates import humanize_delta, parse_duration
from .files import human_size
from .text import slugify, word_wrap

__all__ = ["build_parser", "main"]

PROG = "pytoolbox"

_NUMBER_SPLIT = re.compile(r"[\s,]+")


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser with every subcommand registered."""
    parser = argparse.ArgumentParser(
        prog=PROG,
        description="Dependency-free helpers for text, sizes, durations and JSON.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND", required=True)

    slug = subparsers.add_parser("slug", help="turn text into a URL slug")
    slug.add_argument("text", nargs="*", help="text to slugify (reads stdin when omitted)")
    slug.add_argument("-s", "--separator", default="-", help="separator between words (default: -)")
    slug.add_argument(
        "-m",
        "--max-length",
        type=int,
        default=None,
        metavar="N",
        help="cut the slug to N characters",
    )
    slug.set_defaults(handler=_cmd_slug)

    size = subparsers.add_parser("size", help="format byte counts as human sizes")
    size.add_argument("values", nargs="*", help="byte counts (reads stdin when omitted)")
    size.add_argument("-p", "--precision", type=int, default=1, help="decimal places (default: 1)")
    size.add_argument("--iec", action="store_true", help="use KiB/MiB labels instead of KB/MB")
    size.set_defaults(handler=_cmd_size)

    duration = subparsers.add_parser("duration", help="parse a duration such as 1h30m")
    duration.add_argument("specs", nargs="*", help="duration strings (reads stdin when omitted)")
    duration.set_defaults(handler=_cmd_duration)

    wrap = subparsers.add_parser("wrap", help="wrap text to a column width")
    wrap.add_argument("text", nargs="*", help="text to wrap (reads stdin when omitted)")
    wrap.add_argument("-w", "--width", type=int, default=79, help="target width (default: 79)")
    wrap.add_argument("-i", "--indent", default="", help="indent applied to every line")
    wrap.set_defaults(handler=_cmd_wrap)

    pretty = subparsers.add_parser(
        "json-pretty", help="pretty-print JSON from a file, string or stdin"
    )
    pretty.add_argument("source", nargs="?", default=None, help="JSON file or JSON literal")
    pretty.add_argument("--indent", type=int, default=2, help="indent width (default: 2)")
    pretty.add_argument("--sort-keys", action="store_true", help="sort object keys")
    pretty.set_defaults(handler=_cmd_json_pretty)

    return parser


def _read_text(words: Sequence[str]) -> str:
    """Join positional words, or read everything from stdin when there are none."""
    if words:
        return " ".join(words)
    if sys.stdin is None or sys.stdin.isatty():
        raise ValueError("no input given: pass text as arguments or pipe it on stdin")
    return sys.stdin.read()


def _stdin_words() -> list[str]:
    """Read whitespace/comma separated tokens from stdin."""
    if sys.stdin is None or sys.stdin.isatty():
        raise ValueError("no input given: pass values as arguments or pipe them on stdin")
    return [token for token in _NUMBER_SPLIT.split(sys.stdin.read()) if token]


def _cmd_slug(args: argparse.Namespace) -> int:
    text = _read_text(args.text)
    print(slugify(text, args.separator, max_length=args.max_length))
    return 0


def _cmd_size(args: argparse.Namespace) -> int:
    tokens = list(args.values) or _stdin_words()
    if not tokens:
        raise ValueError("no byte counts given")
    for token in tokens:
        try:
            value = int(token, 10)
        except ValueError as exc:
            raise ValueError(f"not a byte count: {token!r}") from exc
        print(human_size(value, args.precision, binary_units=args.iec))
    return 0


def _cmd_duration(args: argparse.Namespace) -> int:
    specs = list(args.specs) or _stdin_words()
    if not specs:
        raise ValueError("no durations given")
    for spec in specs:
        delta = parse_duration(spec)
        seconds = delta.total_seconds()
        rendered = f"{int(seconds)}" if seconds == int(seconds) else f"{seconds:g}"
        print(f"{rendered}s ({humanize_delta(delta)})")
    return 0


def _cmd_wrap(args: argparse.Namespace) -> int:
    text = _read_text(args.text).rstrip("\n")
    print(word_wrap(text, args.width, initial_indent=args.indent))
    return 0


def _cmd_json_pretty(args: argparse.Namespace) -> int:
    if args.source is None:
        if sys.stdin is None or sys.stdin.isatty():
            raise ValueError("no input given: pass a JSON file, a JSON string or pipe on stdin")
        raw = sys.stdin.read()
    else:
        candidate = Path(args.source)
        raw = candidate.read_text(encoding="utf-8") if candidate.is_file() else args.source
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"{PROG}: error: invalid JSON: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(data, indent=args.indent, sort_keys=args.sort_keys, ensure_ascii=False))
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code.

    ``0`` means success, ``1`` a data problem such as malformed JSON and ``2``
    a usage or validation error.
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    handler = getattr(args, "handler", None)
    if handler is None:  # pragma: no cover - argparse enforces a subcommand
        parser.print_help(sys.stderr)
        return 2
    try:
        return handler(args)
    except (ValueError, TypeError, OSError) as exc:
        print(f"{PROG}: error: {exc}", file=sys.stderr)
        return 2
