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


def walk_filtered(
    root: str | os.PathLike[str],
    *,
    include: tuple[str, ...] | list[str] = (),
    exclude: tuple[str, ...] | list[str] = (),
) -> list[Path]:
    """Walk *root* recursively and return the files passing the glob filters.

    Patterns are matched against the file name and its POSIX path relative to
    *root*. Directory names are matched too, so ``exclude=["__pycache__"]``
    drops everything inside those folders. Results are sorted for stable output.

    >>> names = [path.name for path in walk_filtered("tests", include=["test_*.py"])]
    >>> names[:2]
    ['test_cli.py', 'test_dates.py']
    >>> len(names)
    5
    """
    base = Path(root)
    if not base.is_dir():
        raise NotADirectoryError(f"not a directory: {base}")
    includes = tuple(include)
    excludes = tuple(exclude)
    matches: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames.sort()
        for filename in sorted(filenames):
            full = Path(dirpath) / filename
            relative = full.relative_to(base).as_posix()
            if any(_pattern_matches(pattern, relative, filename) for pattern in excludes):
                continue
            if includes and not any(
                _pattern_matches(pattern, relative, filename) for pattern in includes
            ):
                continue
            matches.append(full)
    return sorted(matches)


def _pattern_matches(pattern: str, relative: str, name: str) -> bool:
    """Return True when *pattern* matches the file name, path or a parent dir."""
    if fnmatch.fnmatchcase(name, pattern) or fnmatch.fnmatchcase(relative, pattern):
        return True
    if any(char in pattern for char in "*?["):
        return False
    parts = relative.split("/")
    if pattern in parts[:-1]:
        return True
    return relative == pattern


def read_json(
    path: str | os.PathLike[str],
    *,
    default: Any = _MISSING,
    encoding: str = "utf-8",
) -> Any:
    """Load JSON from *path*.

    A missing file returns *default* when one is supplied; otherwise the
    underlying :class:`FileNotFoundError` propagates.

    >>> read_json("/tmp/does-not-exist.json", default={})
    {}
    """
    try:
        raw = Path(path).read_text(encoding=encoding)
    except FileNotFoundError:
        if default is _MISSING:
            raise
        return default
    return json.loads(raw)


def write_json(
    path: str | os.PathLike[str],
    data: Any,
    *,
    indent: int | None = 2,
    sort_keys: bool = False,
    encoding: str = "utf-8",
) -> Path:
    """Serialise *data* as JSON into *path* atomically, ending with a newline.

    >>> target = write_json("/tmp/pytoolbox-demo.json", {"b": 2, "a": 1}, sort_keys=True)
    >>> target.read_text()
    '{\\n  "a": 1,\\n  "b": 2\\n}\\n'
    """
    payload = json.dumps(data, indent=indent, sort_keys=sort_keys, ensure_ascii=False) + "\n"
    return safe_write(path, payload, encoding=encoding)


def unique_path(path: str | os.PathLike[str]) -> Path:
    """Return the first free path, adding a ``-N`` suffix before the extension.

    >>> from pathlib import Path
    >>> import tempfile
    >>> folder = Path(tempfile.mkdtemp())
    >>> print((folder / "report.txt").write_text("x"))
    1
    >>> unique_path(folder / "report.txt").name
    'report-1.txt'
    """
    target = Path(path)
    if not target.exists():
        return target
    index = 1
    while True:
        candidate = target.with_name(f"{target.stem}-{index}{target.suffix}")
        if not candidate.exists():
            return candidate
        index += 1


def tail(
    path: str | os.PathLike[str],
    lines: int = 10,
    *,
    encoding: str = "utf-8",
) -> list[str]:
    """Return the last *lines* lines of *path*, without trailing newlines.

    The file is read from the end in blocks, so large logs stay cheap.

    >>> Path("/tmp/pytoolbox-tail.txt").write_text("a\\nb\\nc\\n")
    6
    >>> tail("/tmp/pytoolbox-tail.txt", 2)
    ['b', 'c']
    """
    if lines < 0:
        raise ValueError(f"lines must be >= 0, got {lines}")
    if lines == 0:
        return []
    target = Path(path)
    block_size = 8192
    with target.open("rb") as stream:
        stream.seek(0, os.SEEK_END)
        position = stream.tell()
        buffer = b""
        while position > 0 and buffer.count(b"\n") <= lines:
            read_size = min(block_size, position)
            position -= read_size
            stream.seek(position)
            buffer = stream.read(read_size) + buffer
    text = buffer.decode(encoding, errors="replace").rstrip("\n")
    if not text:
        return []
    return text.split("\n")[-lines:]
