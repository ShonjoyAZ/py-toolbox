# py-toolbox

Tiny, dependency-free Python helpers for text, dates, files and sequences — as a library and as a `pytoolbox` CLI.

[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue)](https://www.python.org)
[![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)](pyproject.toml)
[![Tests](https://img.shields.io/badge/tests-149%20passing-brightgreen)](tests)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.4.0-informational)](CHANGELOG.md)

Nothing in this package imports outside the standard library. Every helper is a
small pure function with a docstring, a doctest where it helps, and unit tests
covering the awkward edges: accented characters, empty input, the 1023/1024
byte boundary and negative durations.

## Features

- **Text** — `slugify` (with accent transliteration and optional Unicode),
  `truncate` with ellipsis budgeting, `titlecase_smart` that keeps acronyms and
  minor words intact, `word_wrap`, `is_palindrome`, `strip_ansi`.
- **Dates** — `parse_duration("1h30m")` to `timedelta`, `humanize_delta`,
  `date_range`, `is_weekend`, `next_weekday`, `month_bounds`.
- **Files** — `human_size`, atomic `safe_write`, `walk_filtered` with glob
  include/exclude, `read_json` / `write_json`, `unique_path`, `tail`.
- **Sequences** — `chunks`, `unique_preserve_order`, `flatten`, `group_by`,
  `partition`, `sliding_window`, `first_or_none`.
- **CLI** — five subcommands (`slug`, `size`, `duration`, `wrap`,
  `json-pretty`) that read arguments *or* stdin, so they slot into pipelines.
- **Zero dependencies**, fully annotated code that ships a `py.typed` marker,
  no global state and no configuration files.

## Install

```console
$ pip install py-toolbox
```

From a clone, the editable install gives you the `pytoolbox` entry point:

```console
$ git clone https://github.com/ShonjoyAZ/py-toolbox.git
$ cd py-toolbox
$ pip install -e .
```

Without installing anything, the package also runs as a module:

```console
$ python -m pytoolbox --version
```

