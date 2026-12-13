#!/usr/bin/env python3
"""PR Reviewer main."""

from __future__ import annotations

import sys

from reviewer.review import run
from reviewer.utils import ReviewerError


if __name__ == "__main__":
    try:
        sys.exit(run())
    except ReviewerError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)