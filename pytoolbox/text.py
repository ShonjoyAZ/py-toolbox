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


def _require_text(value: object, name: str = "text") -> str:
    """Return *value* when it is a string, raise :class:`TypeError` otherwise."""
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a str, got {type(value).__name__}")
    return value


def slugify(
    text: str,
    separator: str = "-",
    *,
    max_length: int | None = None,
    allow_unicode: bool = False,
) -> str:
    """Turn *text* into a lowercase, separator-joined slug.

    Accented characters are transliterated to ASCII unless ``allow_unicode``
    is true, in which case letters of any script survive.

    >>> slugify("Café del Mar!")
    'cafe-del-mar'
    >>> slugify("Привет мир", allow_unicode=True)
    'привет-мир'
    >>> slugify("  Hello,   World  ", separator="_")
    'hello_world'
    """
    _require_text(text)
    if not separator:
        raise ValueError("separator must not be empty")
    if max_length is not None and max_length < 0:
        raise ValueError(f"max_length must be >= 0, got {max_length}")

    decomposed = unicodedata.normalize("NFKD", text)
    if allow_unicode:
        stripped = "".join(char for char in decomposed if not unicodedata.combining(char))
        allowed = r"[^\w]+"
        slug = re.sub(allowed, separator, stripped.lower(), flags=re.UNICODE)
        slug = re.sub(r"_+", separator, slug)
    else:
        ascii_text = decomposed.encode("ascii", "ignore").decode("ascii").lower()
        slug = re.sub(r"[^a-z0-9]+", lambda _match: separator, ascii_text)

    slug = _collapse(slug, separator)
    if max_length is not None and len(slug) > max_length:
        slug = slug[:max_length]
        while slug.endswith(separator):
            slug = slug[: -len(separator)]
    return slug


def _collapse(slug: str, separator: str) -> str:
    """Collapse repeated separators and trim them from both ends."""
    pattern = re.compile(rf"(?:{re.escape(separator)})+")
    return pattern.sub(separator, slug).strip(separator)


def truncate(text: str, max_length: int, ellipsis: str = "...") -> str:
    """Shorten *text* to at most *max_length* characters, appending *ellipsis*.

    The ellipsis is counted in the budget, so the result never exceeds
    *max_length*. Trailing whitespace left by the cut is dropped.

    >>> truncate("hello world", 8)
    'hello...'
    >>> truncate("short", 10)
    'short'
    >>> truncate("abcdef", 2, "…")
    'a…'
    """
    _require_text(text)
    _require_text(ellipsis, "ellipsis")
    if max_length < 0:
        raise ValueError(f"max_length must be >= 0, got {max_length}")
    if len(text) <= max_length:
        return text
    if max_length <= len(ellipsis):
        return ellipsis[:max_length]
    return text[: max_length - len(ellipsis)].rstrip() + ellipsis


def titlecase_smart(text: str) -> str:
    """Title-case *text* while leaving acronyms and minor words alone.

    Minor words (``of``, ``the``, ``and``, ...) stay lowercase in the middle of
    the string, and tokens that are already upper- or camel-cased keep their
    shape.

    >>> titlecase_smart("the lord of the rings")
    'The Lord of the Rings'
    >>> titlecase_smart("HTTP API guide")
    'HTTP API Guide'
    """
    _require_text(text)
    words = text.split()
    if not words:
        return ""
    last = len(words) - 1
    result: list[str] = []
    for index, word in enumerate(words):
        match = _PUNCTUATION.match(word)
        prefix, core, suffix = match.group(1), match.group(2), match.group(3)
        if not core:
            result.append(word)
            continue
        if _keeps_its_case(core):
            result.append(word)
            continue
        if 0 < index < last and core.lower() in MINOR_WORDS:
            result.append(prefix + core.lower() + suffix)
            continue
        result.append(prefix + core[:1].upper() + core[1:].lower() + suffix)
    return " ".join(result)


def _keeps_its_case(token: str) -> bool:
    """Return True for acronyms (``API``) and camel-cased tokens (``iPhone``)."""
    if len(token) < 2:
        return False
    if token.isupper():
        return any(char.isalpha() for char in token)
    return any(char.isupper() for char in token[1:])


def word_wrap(
    text: str,
    width: int = 79,
    *,
    initial_indent: str = "",
    subsequent_indent: str | None = None,
) -> str:
    """Greedily wrap *text* to *width* columns, keeping existing newlines.

    Blank input lines stay blank, and words longer than *width* are never
    broken apart.

    >>> word_wrap("one two three four", width=7)
    'one two\\nthree\\nfour'
    """
    _require_text(text)
    _require_text(initial_indent, "initial_indent")
    if subsequent_indent is None:
        subsequent_indent = initial_indent
    _require_text(subsequent_indent, "subsequent_indent")
    if width < 1:
        raise ValueError(f"width must be >= 1, got {width}")

    lines: list[str] = []
    first_line = True
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            lines.append("")
            first_line = False
            continue
        indent = initial_indent if first_line else subsequent_indent
        current = indent
        has_word = False
        for word in paragraph.split():
            if not has_word:
                current = indent + word
                has_word = True
            elif len(current) + 1 + len(word) <= width:
                current = f"{current} {word}"
            else:
                lines.append(current)
                current = subsequent_indent + word
        if has_word:
            lines.append(current)
        first_line = False
    return "\n".join(lines)


def is_palindrome(
    text: str,
    *,
    ignore_case: bool = True,
    ignore_non_alnum: bool = True,
) -> bool:
    """Check whether *text* reads the same forwards and backwards.

    Punctuation and whitespace are ignored by default, so
    ``"A man, a plan, a canal: Panama"`` is a palindrome. Input with no
    comparable characters at all (such as ``""``) is not a palindrome.

    >>> is_palindrome("A man, a plan, a canal: Panama")
    True
    >>> is_palindrome("été")
    True
    >>> is_palindrome("")
    False
    """
    _require_text(text)
    kept = text if not ignore_non_alnum else "".join(char for char in text if char.isalnum())
    if ignore_case:
        kept = kept.casefold()
    if not kept:
        return False
    return kept == kept[::-1]


def strip_ansi(text: str) -> str:
    """Remove ANSI escape sequences (colors, cursor moves, hyperlinks).

    >>> strip_ansi("\\x1b[31mred\\x1b[0m")
    'red'
    """
    _require_text(text)
    return ANSI_PATTERN.sub("", text)
