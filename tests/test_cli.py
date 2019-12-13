"""Tests for :mod:`pytoolbox.cli`, driven through ``main`` with captured output."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from collections.abc import Iterator, Sequence
from pathlib import Path

from pytoolbox import __version__
from pytoolbox.cli import main


