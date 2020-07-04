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


def unique_preserve_order(items: Iterable[T]) -> list[T]:
    """Drop duplicates while keeping the first occurrence order.

    Works for unhashable items too, at the cost of a linear scan.

    >>> unique_preserve_order([3, 1, 3, 2, 1])
    [3, 1, 2]
    """
    seen_hashable: set[Any] = set()
    seen_other: list[Any] = []
    result: list[T] = []
    for item in items:
        try:
            if item in seen_hashable:
                continue
            seen_hashable.add(item)
        except TypeError:
            if item in seen_other:
                continue
            seen_other.append(item)
        result.append(item)
    return result


def flatten(items: Iterable[Any], depth: int | None = None) -> list[Any]:
    """Flatten nested iterables (lists, tuples, generators) into a single list.

    Strings, bytes and mappings are treated as leaves. ``depth`` limits how
    many levels are unwrapped; ``None`` means "all of them".

    >>> flatten([1, [2, [3, [4]]]])
    [1, 2, 3, 4]
    >>> flatten([1, [2, [3, [4]]]], depth=1)
    [1, 2, [3, [4]]]
    """
    if depth is not None and depth < 0:
        raise ValueError(f"depth must be >= 0, got {depth}")
    result: list[Any] = []
    for item in items:
        if _is_nested(item) and depth != 0:
            result.extend(flatten(item, None if depth is None else depth - 1))
        else:
            result.append(item)
    return result


def _is_nested(item: Any) -> bool:
    """Return True for iterables that should be descended into."""
    if isinstance(item, (str, bytes, bytearray, dict)):
        return False
    return isinstance(item, Iterable)


def group_by(items: Iterable[T], key: Callable[[T], K] | str) -> dict[Any, list[T]]:
    """Group *items* by ``key``, a callable or an attribute/mapping name.

    Group order follows first appearance; members keep their input order.

    >>> group_by(["ant", "bee", "ape"], key=lambda word: word[0])
    {'a': ['ant', 'ape'], 'b': ['bee']}
    """
    resolver = _resolver(key)
    grouped: dict[Any, list[T]] = {}
    for item in items:
        grouped.setdefault(resolver(item), []).append(item)
    return grouped


def _resolver(key: Callable[[T], Any] | str) -> Callable[[T], Any]:
    """Build a key function from a callable or a field name."""
    if callable(key):
        return key
    if not isinstance(key, str):
        raise TypeError("key must be a callable or a string field name")

    def resolve(item: T) -> Any:
        if hasattr(item, key):
            return getattr(item, key)
        try:
            return item[key]  # type: ignore[index]
        except TypeError as exc:
            raise KeyError(f"cannot resolve field {key!r} on {item!r}") from exc

    return resolve


def partition(items: Iterable[T], predicate: Callable[[T], bool]) -> tuple[list[T], list[T]]:
    """Split *items* into ``(matching, rest)``, keeping order on both sides.

    >>> partition(range(6), lambda n: n % 2 == 0)
    ([0, 2, 4], [1, 3, 5])
    """
    matched: list[T] = []
    rest: list[T] = []
    for item in items:
        (matched if predicate(item) else rest).append(item)
    return matched, rest


def sliding_window(
    items: Sequence[T] | Iterable[T],
    size: int,
    step: int = 1,
) -> Iterator[tuple[T, ...]]:
    """Yield overlapping windows of *size* elements, advancing by *step*.

    >>> list(sliding_window([1, 2, 3, 4], 2))
    [(1, 2), (2, 3), (3, 4)]
    >>> list(sliding_window([1, 2, 3, 4], 2, step=2))
    [(1, 2), (3, 4)]
    """
    if size < 1:
        raise ValueError(f"size must be >= 1, got {size}")
    if step < 1:
        raise ValueError(f"step must be >= 1, got {step}")
    data = list(items)
    for start in range(0, len(data) - size + 1, step):
        yield tuple(data[start : start + size])


def first_or_none(items: Iterable[T], predicate: Callable[[T], bool] | None = None) -> T | None:
    """Return the first item matching *predicate*, or ``None`` when absent.

    Without a predicate the first item of the iterable is returned.

    >>> first_or_none([1, 2, 3], lambda n: n > 1)
    2
    >>> first_or_none([], lambda n: n > 1) is None
    True
    """
    for item in items:
        if predicate is None or predicate(item):
            return item
    return None
