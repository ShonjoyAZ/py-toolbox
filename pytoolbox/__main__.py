"""Allow ``python -m pytoolbox`` to behave like the ``pytoolbox`` script."""

from __future__ import annotations

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
