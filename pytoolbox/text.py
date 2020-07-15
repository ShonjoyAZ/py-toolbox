"""Text helpers: slugs, truncation, casing, wrapping and ANSI stripping.

Every function here is pure and only depends on the standard library.
"""

from __future__ import annotations

import re
import unicodedata

__all__ = [
    "is_palindrome",
    "slugify",
    "strip_ansi",
    "titlecase_smart",
    "truncate",
    "word_wrap",
]

#: CSI sequences, OSC sequences and two-character escapes emitted by terminals.
ANSI_PATTERN = re.compile(
    r"""
    \x1b\[[0-?]*[ -/]*[@-~]               # CSI ... final byte, e.g. \x1b[31m
    | \x1b\][^\x07\x1b]*(?:\x07|\x1b\\)   # OSC ... terminated by BEL or ST
    | \x1b[@-Z\\-_]                       # two-character escapes
    """,
    re.VERBOSE,
)

#: Words that stay lowercase inside a title, unless they lead or close it.
MINOR_WORDS = frozenset(
    """
    a an the and but or nor for so yet of at by in on to up via per as from
    into over under with without within
    """.split()
)

_PUNCTUATION = re.compile(r"^(\W*)(.*?)(\W*)$", re.DOTALL)


