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


class ParseDurationTests(unittest.TestCase):
    def test_compound_specs(self) -> None:
        self.assertEqual(parse_duration("1h30m"), timedelta(hours=1, minutes=30))
        self.assertEqual(parse_duration("2h45m30s"), timedelta(hours=2, minutes=45, seconds=30))
        self.assertEqual(parse_duration("1w2d"), timedelta(days=9))

    def test_single_units(self) -> None:
        self.assertEqual(parse_duration("30s"), timedelta(seconds=30))
        self.assertEqual(parse_duration("5m"), timedelta(minutes=5))
        self.assertEqual(parse_duration("3h"), timedelta(hours=3))
        self.assertEqual(parse_duration("2d"), timedelta(days=2))
        self.assertEqual(parse_duration("1w"), timedelta(days=7))

    def test_bare_number_is_seconds(self) -> None:
        self.assertEqual(parse_duration("90"), timedelta(seconds=90))
        self.assertEqual(parse_duration("0"), timedelta(0))

    def test_decimals_and_whitespace(self) -> None:
        self.assertEqual(parse_duration("1.5h"), timedelta(hours=1, minutes=30))
        self.assertEqual(parse_duration("0.5s"), timedelta(milliseconds=500))
        self.assertEqual(parse_duration("  1 h 30 m "), timedelta(minutes=90))
        self.assertEqual(parse_duration("1H30M"), timedelta(minutes=90))

    def test_repeated_units_accumulate(self) -> None:
        self.assertEqual(parse_duration("1d12h"), timedelta(hours=36))
        self.assertEqual(parse_duration("90m60m"), timedelta(hours=2, minutes=30))

    def test_negative_durations_are_rejected(self) -> None:
        for spec in ("-1h", "-30s", "-1h30m", " -5m"):
            with self.subTest(spec=spec):
                with self.assertRaises(ValueError):
                    parse_duration(spec)

    def test_invalid_specs_are_rejected(self) -> None:
        for spec in ("", "   ", "abc", "1x", "1h30", "h", "1hhh", "1 h 3 0 m"):
            with self.subTest(spec=spec):
                with self.assertRaises(ValueError):
                    parse_duration(spec)
        with self.assertRaises(TypeError):
            parse_duration(60)  # type: ignore[arg-type]


