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


class HumanizeDeltaTests(unittest.TestCase):
    def test_two_units_by_default(self) -> None:
        self.assertEqual(humanize_delta(timedelta(hours=1, minutes=30)), "1h 30m")
        self.assertEqual(humanize_delta(timedelta(days=2, hours=3, seconds=9)), "2d 3h")

    def test_zero(self) -> None:
        self.assertEqual(humanize_delta(timedelta(0)), "0s")
        self.assertEqual(humanize_delta(timedelta(microseconds=100_000)), "0s")
        self.assertEqual(humanize_delta(timedelta(0), long=True), "0 seconds")

    def test_negative_deltas(self) -> None:
        self.assertEqual(humanize_delta(timedelta(minutes=-90)), "-1h 30m")

    def test_parts_limit(self) -> None:
        delta = timedelta(days=1, hours=2, minutes=3, seconds=4)
        self.assertEqual(humanize_delta(delta, parts=1), "1d")
        self.assertEqual(humanize_delta(delta, parts=3), "1d 2h 3m")
        self.assertEqual(humanize_delta(delta, parts=10), "1d 2h 3m 4s")

    def test_long_form(self) -> None:
        self.assertEqual(humanize_delta(timedelta(days=1, hours=1), long=True), "1 day 1 hour")
        self.assertEqual(humanize_delta(timedelta(days=2, hours=3), long=True), "2 days 3 hours")

    def test_validation(self) -> None:
        with self.assertRaises(ValueError):
            humanize_delta(timedelta(seconds=1), parts=0)
        with self.assertRaises(TypeError):
            humanize_delta(60)  # type: ignore[arg-type]


class DateRangeTests(unittest.TestCase):
    def test_inclusive_by_default(self) -> None:
        days = list(date_range(date(2024, 1, 1), date(2024, 1, 4)))
        self.assertEqual(
            [day.isoformat() for day in days],
            ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"],
        )

    def test_exclusive_end(self) -> None:
        days = list(date_range(date(2024, 1, 1), date(2024, 1, 4), inclusive=False))
        self.assertEqual(len(days), 3)
        self.assertEqual(days[-1], date(2024, 1, 3))

    def test_step(self) -> None:
        days = list(date_range(date(2024, 1, 1), date(2024, 1, 31), step_days=10))
        self.assertEqual(
            [day.isoformat() for day in days],
            ["2024-01-01", "2024-01-11", "2024-01-21", "2024-01-31"],
        )

    def test_single_day_and_reverse(self) -> None:
        self.assertEqual(list(date_range(date(2024, 5, 5), date(2024, 5, 5))), [date(2024, 5, 5)])
        self.assertEqual(list(date_range(date(2024, 5, 5), date(2024, 5, 5), inclusive=False)), [])
        self.assertEqual(list(date_range(date(2024, 5, 5), date(2024, 5, 4))), [])

    def test_invalid_step(self) -> None:
        with self.assertRaises(ValueError):
            list(date_range(date(2024, 1, 1), date(2024, 1, 2), step_days=0))


class WeekendTests(unittest.TestCase):
    def test_weekend_detection(self) -> None:
        self.assertTrue(is_weekend(date(2024, 3, 2)))  # Saturday
        self.assertTrue(is_weekend(date(2024, 3, 3)))  # Sunday
        self.assertFalse(is_weekend(date(2024, 3, 4)))  # Monday
        self.assertFalse(is_weekend(date(2024, 3, 1)))  # Friday

    def test_accepts_datetime(self) -> None:
        self.assertTrue(is_weekend(datetime(2024, 3, 2, 12, 0)))
        with self.assertRaises(TypeError):
            is_weekend("2024-03-02")  # type: ignore[arg-type]


class NextWeekdayTests(unittest.TestCase):
    def test_defaults_to_monday(self) -> None:
        self.assertEqual(next_weekday(date(2024, 3, 1)), date(2024, 3, 4))
        self.assertEqual(next_weekday(date(2024, 3, 4)), date(2024, 3, 11))

    def test_names_and_numbers(self) -> None:
        self.assertEqual(next_weekday(date(2024, 3, 1), "saturday"), date(2024, 3, 2))
        self.assertEqual(next_weekday(date(2024, 3, 1), 5), date(2024, 3, 2))
        self.assertEqual(next_weekday(date(2024, 3, 1), "SAT"), date(2024, 3, 2))
        self.assertEqual(next_weekday(date(2024, 3, 1), "sat", "sun"), date(2024, 3, 2))
        self.assertEqual(next_weekday(date(2024, 3, 1), 6, 5), date(2024, 3, 2))

    def test_result_is_strictly_after_input(self) -> None:
        thursday = date(2024, 3, 7)
        self.assertEqual(next_weekday(thursday, "thursday"), date(2024, 3, 14))

    def test_validation(self) -> None:
        with self.assertRaises(ValueError):
            next_weekday(date(2024, 3, 1), 7)
        with self.assertRaises(ValueError):
            next_weekday(date(2024, 3, 1), "funday")
        with self.assertRaises(TypeError):
            next_weekday(date(2024, 3, 1), None)  # type: ignore[arg-type]


class MonthBoundsTests(unittest.TestCase):
    def test_regular_month(self) -> None:
        self.assertEqual(month_bounds(date(2024, 4, 17)), (date(2024, 4, 1), date(2024, 4, 30)))

    def test_february_leap_and_common_years(self) -> None:
        self.assertEqual(month_bounds(date(2024, 2, 14)), (date(2024, 2, 1), date(2024, 2, 29)))
        self.assertEqual(month_bounds(date(2023, 2, 14)), (date(2023, 2, 1), date(2023, 2, 28)))

    def test_december(self) -> None:
        self.assertEqual(month_bounds(date(2024, 12, 31)), (date(2024, 12, 1), date(2024, 12, 31)))

    def test_validation(self) -> None:
        with self.assertRaises(TypeError):
            month_bounds("2024-12-31")  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
