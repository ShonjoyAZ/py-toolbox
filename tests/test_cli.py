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


