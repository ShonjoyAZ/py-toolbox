"""Command line interface for :mod:`pytoolbox`.

Each subcommand accepts its input either as arguments or on standard input, so
``pytoolbox`` composes inside shell pipelines.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Sequence
from pathlib import Path

from . import __version__
from .dates import humanize_delta, parse_duration
from .files import human_size
from .text import slugify, word_wrap

__all__ = ["build_parser", "main"]

PROG = "pytoolbox"

_NUMBER_SPLIT = re.compile(r"[\s,]+")


