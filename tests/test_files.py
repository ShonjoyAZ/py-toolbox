"""Tests for :mod:`pytoolbox.files`."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from pytoolbox.files import (
    human_size,
    read_json,
    safe_write,
    tail,
    unique_path,
    walk_filtered,
    write_json,
)


