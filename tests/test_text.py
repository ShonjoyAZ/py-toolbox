"""Tests for :mod:`pytoolbox.text`."""

from __future__ import annotations

import unittest

from pytoolbox.text import (
    is_palindrome,
    slugify,
    strip_ansi,
    titlecase_smart,
    truncate,
    word_wrap,
)


class SlugifyTests(unittest.TestCase):
    def test_plain_sentence(self) -> None:
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_strips_accents(self) -> None:
        self.assertEqual(slugify("Café del Mar!"), "cafe-del-mar")
        self.assertEqual(slugify("Ünïcödé Déjà Vu"), "unicode-deja-vu")
        self.assertEqual(slugify("Ångström"), "angstrom")
        self.assertEqual(slugify("Crème Brûlée"), "creme-brulee")

    def test_keeps_unicode_when_allowed(self) -> None:
        self.assertEqual(slugify("Привет мир", allow_unicode=True), "привет-мир")
        self.assertEqual(slugify("日本語 text", allow_unicode=True), "日本語-text")
        self.assertEqual(slugify("Café del Mar", allow_unicode=True), "cafe-del-mar")

    def test_collapses_punctuation_and_whitespace(self) -> None:
        self.assertEqual(slugify("  Hello,   World  "), "hello-world")
        self.assertEqual(slugify("a -- b __ c"), "a-b-c")
        self.assertEqual(slugify("déjà   vu?!"), "deja-vu")

    def test_empty_and_punctuation_only(self) -> None:
        self.assertEqual(slugify(""), "")
        self.assertEqual(slugify("   "), "")
        self.assertEqual(slugify("!@#$%^&*()"), "")
        self.assertEqual(slugify("—"), "")

    def test_custom_separator(self) -> None:
        self.assertEqual(slugify("Hello World", separator="_"), "hello_world")
        self.assertEqual(slugify("Hello World", separator="."), "hello.world")
        self.assertEqual(slugify("Hello World", separator="::"), "hello::world")

    def test_max_length_does_not_leave_trailing_separator(self) -> None:
        self.assertEqual(slugify("hello brave new world", max_length=12), "hello-brave")
        self.assertEqual(slugify("hello world", max_length=6), "hello")
        self.assertEqual(slugify("hello world", max_length=0), "")

    def test_validation(self) -> None:
        with self.assertRaises(ValueError):
            slugify("text", separator="")
        with self.assertRaises(ValueError):
            slugify("text", max_length=-1)
        with self.assertRaises(TypeError):
            slugify(None)  # type: ignore[arg-type]


class TruncateTests(unittest.TestCase):
    def test_short_text_is_untouched(self) -> None:
        self.assertEqual(truncate("short", 10), "short")
        self.assertEqual(truncate("exact", 5), "exact")
        self.assertEqual(truncate("", 5), "")

    def test_ellipsis_counts_towards_budget(self) -> None:
        self.assertEqual(truncate("hello world", 8), "hello...")
        self.assertEqual(len(truncate("hello world", 8)), 8)
        self.assertEqual(truncate("abcdefghij", 5), "ab...")

    def test_custom_and_short_ellipsis(self) -> None:
        self.assertEqual(truncate("abcdefghij", 6, "…"), "abcde…")
        self.assertEqual(truncate("abcdefghij", 2, "…"), "a…")
        self.assertEqual(truncate("abcdefghij", 2), "..")  # budget below ellipsis width
        self.assertEqual(truncate("abcdefghij", 0), "")
        self.assertEqual(truncate("abcdefghij", 3, ""), "abc")

    def test_validation(self) -> None:
        with self.assertRaises(ValueError):
            truncate("abc", -1)
        with self.assertRaises(TypeError):
            truncate(123, 5)  # type: ignore[arg-type]


class TitlecaseSmartTests(unittest.TestCase):
    def test_minor_words_stay_lowercase(self) -> None:
        self.assertEqual(titlecase_smart("the lord of the rings"), "The Lord of the Rings")
        self.assertEqual(titlecase_smart("a tale of two cities"), "A Tale of Two Cities")

    def test_first_and_last_word_are_capitalised(self) -> None:
        self.assertEqual(titlecase_smart("what are you made of"), "What Are You Made Of")

    def test_acronyms_and_camel_case_are_preserved(self) -> None:
        self.assertEqual(titlecase_smart("HTTP API guide"), "HTTP API Guide")
        self.assertEqual(titlecase_smart("using iPhone apps"), "Using iPhone Apps")
        self.assertEqual(titlecase_smart("JSON and YAML"), "JSON and YAML")

    def test_punctuation_is_kept(self) -> None:
        self.assertEqual(titlecase_smart("the end."), "The End.")
        self.assertEqual(titlecase_smart("(the wire)"), "(The Wire)")

    def test_degenerate_input(self) -> None:
        self.assertEqual(titlecase_smart(""), "")
        self.assertEqual(titlecase_smart("   "), "")
        self.assertEqual(titlecase_smart("word"), "Word")
        self.assertEqual(titlecase_smart("!?"), "!?")

    def test_all_caps_tokens_are_left_alone(self) -> None:
        self.assertEqual(titlecase_smart("HELLO  WORLD"), "HELLO WORLD")
        self.assertEqual(titlecase_smart("the NASA story"), "The NASA Story")


class WordWrapTests(unittest.TestCase):
    def test_wraps_at_width(self) -> None:
        self.assertEqual(word_wrap("one two three four", width=7), "one two\nthree\nfour")

    def test_every_line_fits_the_width(self) -> None:
        text = "the quick brown fox jumps over the lazy dog again and again"
        wrapped = word_wrap(text, width=12)
        for line in wrapped.split("\n"):
            self.assertLessEqual(len(line), 12)
        self.assertEqual(wrapped.replace("\n", " "), text)

    def test_long_words_are_not_split(self) -> None:
        wrapped = word_wrap("a supercalifragilisticexpialidocious b", width=5)
        self.assertIn("supercalifragilisticexpialidocious", wrapped.split("\n"))

    def test_existing_paragraph_breaks_survive(self) -> None:
        self.assertEqual(word_wrap("a b\n\nc d", width=10), "a b\n\nc d")
        self.assertEqual(word_wrap("line one\nline two", width=40), "line one\nline two")

    def test_indentation(self) -> None:
        self.assertEqual(word_wrap("a b c", width=20, initial_indent="> "), "> a b c")
        self.assertEqual(
            word_wrap("a b c d", width=6, initial_indent="> ", subsequent_indent="  "),
            "> a b\n  c d",
        )

    def test_degenerate_input(self) -> None:
        self.assertEqual(word_wrap("", width=10), "")
        self.assertEqual(word_wrap("   ", width=10), "")
        with self.assertRaises(ValueError):
            word_wrap("text", width=0)


class PalindromeTests(unittest.TestCase):
    def test_classic_phrases(self) -> None:
        self.assertTrue(is_palindrome("A man, a plan, a canal: Panama"))
        self.assertTrue(is_palindrome("Never odd or even"))
        self.assertFalse(is_palindrome("Not a palindrome"))

    def test_unicode_and_case(self) -> None:
        self.assertTrue(is_palindrome("été"))
        self.assertTrue(is_palindrome("KAYAK"))
        self.assertFalse(is_palindrome("Kayak", ignore_case=False))

    def test_empty_input_is_not_a_palindrome(self) -> None:
        self.assertFalse(is_palindrome(""))
        self.assertFalse(is_palindrome("   "))
        self.assertFalse(is_palindrome("!!!"))

    def test_single_character(self) -> None:
        self.assertTrue(is_palindrome("a"))

    def test_flags(self) -> None:
        self.assertFalse(is_palindrome("ab, ba", ignore_non_alnum=False))
        self.assertTrue(is_palindrome("ab, ba"))
        with self.assertRaises(TypeError):
            is_palindrome(42)  # type: ignore[arg-type]


class StripAnsiTests(unittest.TestCase):
    def test_color_codes(self) -> None:
        self.assertEqual(strip_ansi("\x1b[31mred\x1b[0m text"), "red text")
        self.assertEqual(strip_ansi("\x1b[1;32mbold green\x1b[m"), "bold green")

    def test_osc_hyperlinks(self) -> None:
        self.assertEqual(strip_ansi("\x1b]8;;https://example.com\x07link\x1b]8;;\x07"), "link")

    def test_plain_text_is_untouched(self) -> None:
        self.assertEqual(strip_ansi("plain text"), "plain text")
        self.assertEqual(strip_ansi(""), "")

    def test_multiple_sequences(self) -> None:
        self.assertEqual(strip_ansi("\x1b[2J\x1b[Hclear\x1b[0m"), "clear")


if __name__ == "__main__":
    unittest.main()
