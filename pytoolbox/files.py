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


def human_size(num_bytes: int | float, precision: int = 1, *, binary_units: bool = False) -> str:
    """Render a byte count with a unit suffix.

    Sizes are scaled by 1024; values below 1024 stay in bytes without decimals
    so the boundary is easy to read.

    >>> human_size(1023)
    '1023 B'
    >>> human_size(1024)
    '1.0 KB'
    >>> human_size(1536)
    '1.5 KB'
    >>> human_size(1024 ** 3, binary_units=True)
    '1.0 GiB'
    """
    if precision < 0:
        raise ValueError(f"precision must be >= 0, got {precision}")
    units = IEC_UNITS if binary_units else BINARY_UNITS
    sign = "-" if num_bytes < 0 else ""
    value = float(abs(num_bytes))
    index = 0
    while value >= BYTES_PER_UNIT and index < len(units) - 1:
        value /= BYTES_PER_UNIT
        index += 1
    if index == 0:
        return f"{sign}{int(value)} {units[0]}"
    return f"{sign}{value:.{precision}f} {units[index]}"


def safe_write(
    path: str | os.PathLike[str],
    data: str,
    *,
    encoding: str = "utf-8",
    newline: str | None = None,
) -> Path:
    """Write *data* to *path* atomically via a temporary file and a rename.

    Missing parent directories are created. If anything goes wrong the target
    keeps its previous contents and the temporary file is removed.

    >>> target = safe_write("/tmp/pytoolbox-demo.txt", "hello\\n")
    >>> target.read_text()
    'hello\\n'
    """
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, temp_name = tempfile.mkstemp(
        dir=str(target.parent),
        prefix=f".{target.name}.",
        suffix=".tmp",
    )
    try:
        with os.fdopen(handle, "w", encoding=encoding, newline=newline) as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, target)
    except BaseException:
        with suppress(FileNotFoundError):
            os.unlink(temp_name)
        raise
    return target


