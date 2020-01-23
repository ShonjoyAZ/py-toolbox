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


