"""File helpers: sizes, atomic writes, filtered walking and JSON shortcuts."""

from __future__ import annotations

import fnmatch
import json
import os
import tempfile
from contextlib import suppress
from pathlib import Path
from typing import Any

__all__ = [
    "human_size",
    "read_json",
    "safe_write",
    "tail",
    "unique_path",
    "walk_filtered",
    "write_json",
]

#: Binary (1024 based) unit labels; the default.
BINARY_UNITS: tuple[str, ...] = ("B", "KB", "MB", "GB", "TB", "PB", "EB")

#: IEC unit labels, used when ``binary_units=True``.
IEC_UNITS: tuple[str, ...] = ("B", "KiB", "MiB", "GiB", "TiB", "PiB", "EiB")

BYTES_PER_UNIT = 1024

_MISSING = object()


