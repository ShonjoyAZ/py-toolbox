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


