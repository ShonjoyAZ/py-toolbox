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

