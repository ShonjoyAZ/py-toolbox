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


