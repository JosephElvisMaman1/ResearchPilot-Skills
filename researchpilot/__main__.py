"""Module entrypoint for `python -m researchpilot`."""
from __future__ import annotations

import sys

from researchpilot.cli import main

if __name__ == "__main__":
    sys.exit(main())
