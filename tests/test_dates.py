"""Tests for :mod:`pytoolbox.dates`."""

from __future__ import annotations

import unittest
from datetime import date, datetime, timedelta

from pytoolbox.dates import (
    date_range,
    humanize_delta,
    is_weekend,
    month_bounds,
    next_weekday,
    parse_duration,
)


