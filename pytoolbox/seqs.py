"""Sequence helpers: chunking, de-duplication, grouping and windows."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Sequence
from typing import Any, Callable, TypeVar

T = TypeVar("T")
K = TypeVar("K")

__all__ = [
    "chunks",
    "first_or_none",
    "flatten",
    "group_by",
    "partition",
    "sliding_window",
    "unique_preserve_order",
]


def chunks(items: Iterable[T], size: int) -> Iterator[list[T]]:
    """Split *items* into lists of at most *size* elements.

    The final chunk holds the remainder and may be shorter.

    >>> list(chunks([1, 2, 3, 4, 5], 2))
    [[1, 2], [3, 4], [5]]
    """
    if size < 1:
        raise ValueError(f"size must be >= 1, got {size}")
    buffer: list[T] = []
    for item in items:
        buffer.append(item)
        if len(buffer) == size:
            yield buffer
            buffer = []
    if buffer:
        yield buffer


