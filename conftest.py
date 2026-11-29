"""Decide which copy of ``mcp_divination`` the suite tests, before anything imports it.

By default the suite tests **this checkout**: ``src`` goes to the front of the
path, ahead of any installed copy, so a run in an environment holding a
released build cannot report that build's result as the checkout's. Set
``MCP_DIVINATION_TEST_INSTALLED=1`` to test the installed copy instead, which
is worth doing against a release candidate.

This has to be at the repository root: pytest loads a ``conftest.py`` from the
rootdir before any test module, and anywhere else it would run too late or not
at all. It cannot be ``pythonpath = ["src"]`` in ``pyproject.toml``, which is
static and so has no switch.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"

TEST_INSTALLED = bool(os.environ.get("MCP_DIVINATION_TEST_INSTALLED"))

if not TEST_INSTALLED:
    sys.path.insert(0, str(SRC))
