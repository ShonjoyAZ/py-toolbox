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

## Usage

### Command line

```console
$ pytoolbox slug "Café del Mar — Live at 10:30pm!"
cafe-del-mar-live-at-10-30pm

$ pytoolbox slug "Café del Mar — Live at 10:30pm!" --max-length 12
cafe-del-mar

$ echo "1h30m" | pytoolbox duration
5400s (1h 30m)

$ pytoolbox duration 2w 90s
1209600s (14d)
90s (1m 30s)

$ pytoolbox size 1023 1024 1048576 5368709120
1023 B
1.0 KB
1.0 MB
5.0 GB

$ pytoolbox size 1024 --iec
1.0 KiB

$ pytoolbox wrap "The toolbox keeps every helper pure, typed and covered by tests, so you can copy a function out and drop it into a script." -w 46
The toolbox keeps every helper pure, typed and
covered by tests, so you can copy a function
out and drop it into a script.

$ echo '{"z":1,"a":{"deep":[1,2,3]},"name":"café"}' | pytoolbox json-pretty --sort-keys
{
  "a": {
    "deep": [
      1,
      2,
      3
    ]
  },
  "name": "café",
  "z": 1
}
```

`pytoolbox --help` lists the subcommands; each one supports `-h`:

```console
$ pytoolbox --help
usage: pytoolbox [-h] [--version] COMMAND ...

Dependency-free helpers for text, sizes, durations and JSON.

positional arguments:
  COMMAND
    slug         turn text into a URL slug
    size         format byte counts as human sizes
    duration     parse a duration such as 1h30m
    wrap         wrap text to a column width
    json-pretty  pretty-print JSON from a file, string or stdin

options:
  -h, --help     show this help message and exit
  --version      show program's version number and exit
```

Exit codes are `0` on success, `1` for malformed data (invalid JSON) and `2`
for usage or validation errors (a negative duration, a non-numeric byte count).

### As a library

```python
from datetime import date

from pytoolbox import (
    chunks,
    group_by,
    human_size,
    humanize_delta,
    next_weekday,
    parse_duration,
    slugify,
    truncate,
    word_wrap,
)

print(slugify("Ünïcödé Déjà Vu"))
print(truncate("a very long headline that keeps going", 24))
print(human_size(1536), "|", human_size(1024 ** 3), "|", human_size(1023))
print(parse_duration("1h30m"), "->", humanize_delta(parse_duration("1h30m")))
print(list(chunks(range(5), 2)))
print(group_by(["ant", "bee", "ape"], key=lambda word: word[0]))
print(next_weekday(date(2026, 5, 8), "monday"))
print(word_wrap("small tools, sharp edges, no dependencies", 22))
```

```console
$ python demo.py
unicode-deja-vu
a very long headline...
1.5 KB | 1.0 GB | 1023 B
1:30:00 -> 1h 30m
[[0, 1], [2, 3], [4]]
{'a': ['ant', 'ape'], 'b': ['bee']}
2026-05-11
small tools, sharp
edges, no dependencies
```

Atomic writes and JSON round-trips:

```python
from pytoolbox import read_json, safe_write, tail, unique_path, write_json

write_json("build/report.json", {"status": "ok", "files": 12})   # temp file + os.replace
print(read_json("build/report.json")["files"])                   # 12
print(read_json("build/missing.json", default={}))               # {}
safe_write("build/notes.txt", "written atomically\n")
print(tail("build/notes.txt", 1))                                # ['written atomically']
print(unique_path("build/notes.txt").name)                       # notes-1.txt
```

## API at a glance

| Module | Public helpers |
| --- | --- |
| `pytoolbox.text` | `slugify`, `truncate`, `titlecase_smart`, `word_wrap`, `is_palindrome`, `strip_ansi` |
| `pytoolbox.dates` | `parse_duration`, `humanize_delta`, `date_range`, `is_weekend`, `next_weekday`, `month_bounds` |
| `pytoolbox.files` | `human_size`, `safe_write`, `walk_filtered`, `read_json`, `write_json`, `unique_path`, `tail` |
| `pytoolbox.seqs` | `chunks`, `unique_preserve_order`, `flatten`, `group_by`, `partition`, `sliding_window`, `first_or_none` |
| `pytoolbox.cli` | `main`, `build_parser` |

Everything above is re-exported from the package root.

Digit separators and precision are explicit:

- `human_size` scales by 1024 and keeps values under one kibibyte in bytes, so
  `1023` prints `1023 B` and `1024` prints `1.0 KB`.
- `parse_duration` accepts `w`, `d`, `h`, `m`, `s`, decimals and repeated units
  (`"1d12h"`), and rejects negatives with `ValueError`.
- `truncate` counts the ellipsis inside the budget, so the result never exceeds
  `max_length`.

## Project structure

```text
py-toolbox/
├── pyproject.toml
├── README.md
├── CHANGELOG.md
├── LICENSE
├── .gitignore
├── pytoolbox/
│   ├── __init__.py      # __version__ and re-exported helpers
│   ├── __main__.py      # python -m pytoolbox
│   ├── cli.py           # argparse subcommands
│   ├── text.py
│   ├── dates.py
│   ├── files.py
│   ├── seqs.py
│   └── py.typed
└── tests/
    ├── __init__.py
    ├── test_text.py
    ├── test_dates.py
    ├── test_files.py
    ├── test_seqs.py
    └── test_cli.py
```

## Development

The suite uses `unittest` only, so no extra tooling is required:

```console
$ python3 -m unittest discover -s tests -t .
.....................................................................................
----------------------------------------------------------------------
Ran 149 tests in 0.040s

OK
```

Docstrings double as executable examples:

```console
$ python3 -c "import doctest, pytoolbox.text as t, pytoolbox.files as f, pytoolbox.dates as d, pytoolbox.seqs as s; print(sum(doctest.testmod(m).failed for m in (t, f, d, s)))"
0
```

## License

Released under the [MIT License](LICENSE) — Copyright (c) 2025 Shonjoy.
