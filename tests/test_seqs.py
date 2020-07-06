"""Tests for :mod:`pytoolbox.seqs`."""

from __future__ import annotations

import unittest
from dataclasses import dataclass

from pytoolbox.seqs import (
    chunks,
    first_or_none,
    flatten,
    group_by,
    partition,
    sliding_window,
    unique_preserve_order,
)


@dataclass
class Item:
    name: str
    category: str


