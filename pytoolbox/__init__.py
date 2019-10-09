"""py-toolbox: dependency-free helpers for text, dates, files and sequences.

The public helpers are re-exported here so callers can write
``from pytoolbox import slugify`` instead of reaching into submodules.
"""

from __future__ import annotations

from .dates import (
    date_range,
    humanize_delta,
    is_weekend,
    month_bounds,
    next_weekday,
    parse_duration,
)
from .files import (
    human_size,
    read_json,
    safe_write,
    tail,
    unique_path,
    walk_filtered,
    write_json,
)
from .seqs import (
    chunks,
    first_or_none,
    flatten,
    group_by,
    partition,
    sliding_window,
    unique_preserve_order,
)
from .text import (
    is_palindrome,
    slugify,
    strip_ansi,
    titlecase_smart,
    truncate,
    word_wrap,
)

__version__ = "1.4.0"

__all__ = [
    "__version__",
    # text
    "is_palindrome",
    "slugify",
    "strip_ansi",
    "titlecase_smart",
    "truncate",
    "word_wrap",
    # dates
    "date_range",
    "humanize_delta",
    "is_weekend",
    "month_bounds",
    "next_weekday",
    "parse_duration",
    # files
    "human_size",
    "read_json",
    "safe_write",
    "tail",
    "unique_path",
    "walk_filtered",
    "write_json",
    # sequences
    "chunks",
    "first_or_none",
    "flatten",
    "group_by",
    "partition",
    "sliding_window",
    "unique_preserve_order",
]
