"""Date and duration helpers built on :mod:`datetime` only."""

from __future__ import annotations

import calendar
import re
from collections.abc import Iterator
from datetime import date, datetime, timedelta

__all__ = [
    "date_range",
    "humanize_delta",
    "is_weekend",
    "month_bounds",
    "next_weekday",
    "parse_duration",
]

#: Seconds in one unit, as accepted by :func:`parse_duration`.
_UNIT_SECONDS: dict[str, float] = {
    "w": 7 * 24 * 3600,
    "d": 24 * 3600,
    "h": 3600,
    "m": 60,
    "s": 1,
}

_DURATION_TOKEN = re.compile(r"(?P<value>\d+(?:\.\d+)?)\s*(?P<unit>[wdhms])", re.IGNORECASE)
_BARE_NUMBER = re.compile(r"\d+(?:\.\d+)?")

#: Units used by :func:`humanize_delta`, largest first.
_HUMAN_UNITS: tuple[tuple[str, str, str, int], ...] = (
    ("d", "day", "days", 86400),
    ("h", "hour", "hours", 3600),
    ("m", "minute", "minutes", 60),
    ("s", "second", "seconds", 1),
)

_WEEKDAY_NAMES: dict[str, int] = {
    "monday": 0,
    "mon": 0,
    "tuesday": 1,
    "tue": 1,
    "tues": 1,
    "wednesday": 2,
    "wed": 2,
    "thursday": 3,
    "thu": 3,
    "thur": 3,
    "thurs": 3,
    "friday": 4,
    "fri": 4,
    "saturday": 5,
    "sat": 5,
    "sunday": 6,
    "sun": 6,
}


def parse_duration(spec: str) -> timedelta:
    """Parse a compact duration such as ``"1h30m"`` into a :class:`timedelta`.

    Units are ``w`` (weeks), ``d`` (days), ``h`` (hours), ``m`` (minutes) and
    ``s`` (seconds). They may repeat, appear in any order and carry decimals.
    A bare number is interpreted as seconds.

    >>> parse_duration("1h30m")
    datetime.timedelta(seconds=5400)
    >>> parse_duration("90")
    datetime.timedelta(seconds=90)
    >>> parse_duration("1.5h")
    datetime.timedelta(seconds=5400)
    """
    if not isinstance(spec, str):
        raise TypeError(f"spec must be a str, got {type(spec).__name__}")
    text = spec.strip()
    if not text:
        raise ValueError("duration string is empty")
    if text.startswith("-"):
        raise ValueError(f"negative durations are not supported: {spec!r}")
    if text.startswith("+"):
        text = text[1:].lstrip()

    if _BARE_NUMBER.fullmatch(text):
        return timedelta(seconds=float(text))

    tokens = list(_DURATION_TOKEN.finditer(text))
    if not tokens:
        raise ValueError(f"cannot parse duration: {spec!r}")
    leftover = _DURATION_TOKEN.sub("", text).strip()
    if leftover:
        raise ValueError(f"cannot parse duration: {spec!r} (unexpected {leftover!r})")

    total = 0.0
    for token in tokens:
        total += float(token.group("value")) * _UNIT_SECONDS[token.group("unit").lower()]
    return timedelta(seconds=total)


def humanize_delta(delta: timedelta, parts: int = 2, *, long: bool = False) -> str:
    """Format *delta* as a compact, human readable span.

    Only the ``parts`` largest non-zero units are shown, in whole units
    (sub-second remainders are truncated). With ``long=True`` the unit names are
    spelled out.

    >>> humanize_delta(timedelta(hours=1, minutes=30))
    '1h 30m'
    >>> humanize_delta(timedelta(days=2, hours=3), long=True)
    '2 days 3 hours'
    >>> humanize_delta(timedelta(0))
    '0s'
    """
    if not isinstance(delta, timedelta):
        raise TypeError(f"delta must be a timedelta, got {type(delta).__name__}")
    if parts < 1:
        raise ValueError(f"parts must be >= 1, got {parts}")

    sign = "-" if delta.total_seconds() < 0 else ""
    remaining = int(abs(delta.total_seconds()))
    pieces: list[str] = []
    for short, singular, plural, size in _HUMAN_UNITS:
        count, remaining = divmod(remaining, size)
        if not count:
            continue
        if long:
            pieces.append(f"{count} {singular if count == 1 else plural}")
        else:
            pieces.append(f"{count}{short}")
        if len(pieces) == parts:
            break
    if not pieces:
        return sign + ("0 seconds" if long else "0s")
    return sign + " ".join(pieces)


def date_range(
    start: date,
    end: date,
    step_days: int = 1,
    *,
    inclusive: bool = True,
) -> Iterator[date]:
    """Yield dates from *start* towards *end* in ``step_days`` increments.

    The range is empty when *start* is after *end*.

    >>> [d.isoformat() for d in date_range(date(2024, 1, 1), date(2024, 1, 4))]
    ['2024-01-01', '2024-01-02', '2024-01-03', '2024-01-04']
    >>> [d.isoformat() for d in date_range(date(2024, 1, 1), date(2024, 1, 4), inclusive=False)]
    ['2024-01-01', '2024-01-02', '2024-01-03']
    """
    if step_days < 1:
        raise ValueError(f"step_days must be >= 1, got {step_days}")
    step = timedelta(days=step_days)
    current = start
    while current < end or (inclusive and current == end):
        yield current
        current += step


def is_weekend(day: date) -> bool:
    """Return ``True`` for Saturday and Sunday.

    >>> is_weekend(date(2024, 3, 2)), is_weekend(date(2024, 3, 4))
    (True, False)
    """
    _require_date_like(day)
    return day.weekday() >= 5


def next_weekday(day: date, *targets: int | str) -> date:
    """Return the first date *after* *day* falling on one of *targets*.

    Targets are weekday numbers (``0`` is Monday) or names such as
    ``"monday"``/``"mon"``. With no targets the next Monday is returned.

    >>> next_weekday(date(2024, 3, 1))          # Friday -> Monday
    datetime.date(2024, 3, 4)
    >>> next_weekday(date(2024, 3, 1), "saturday")
    datetime.date(2024, 3, 2)
    """
    _require_date_like(day)
    resolved = _resolve_weekdays(targets)
    for offset in range(1, 8):
        candidate = day + timedelta(days=offset)
        if candidate.weekday() in resolved:
            return candidate
    raise AssertionError("unreachable: every weekday repeats within 7 days")


def _resolve_weekdays(targets: tuple[int | str, ...]) -> set[int]:
    """Normalise weekday targets (numbers or names) into a set of ints."""
    if not targets:
        return {0}
    resolved: set[int] = set()
    for target in targets:
        if isinstance(target, bool):
            raise TypeError("weekday targets must be ints (0-6) or names")
        if isinstance(target, int):
            if not 0 <= target <= 6:
                raise ValueError(f"weekday number must be between 0 and 6, got {target}")
            resolved.add(target)
            continue
        if isinstance(target, str):
            key = target.strip().lower()
            if key not in _WEEKDAY_NAMES:
                raise ValueError(f"unknown weekday name: {target!r}")
            resolved.add(_WEEKDAY_NAMES[key])
            continue
        raise TypeError(f"unsupported weekday target: {target!r}")
    return resolved


def month_bounds(day: date) -> tuple[date, date]:
    """Return the first and last day of the month containing *day*.

    >>> month_bounds(date(2024, 2, 14))
    (datetime.date(2024, 2, 1), datetime.date(2024, 2, 29))
    >>> month_bounds(date(2023, 2, 14))
    (datetime.date(2023, 2, 1), datetime.date(2023, 2, 28))
    """
    _require_date_like(day)
    last_day = calendar.monthrange(day.year, day.month)[1]
    return date(day.year, day.month, 1), date(day.year, day.month, last_day)


def _require_date_like(day: object) -> None:
    """Reject anything that is not a :class:`date` or :class:`datetime`."""
    if not isinstance(day, (date, datetime)):
        raise TypeError(f"expected a date, got {type(day).__name__}")
