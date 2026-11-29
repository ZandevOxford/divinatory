"""The package imports, and the copy under test is the one the root conftest chose."""

from __future__ import annotations

from pathlib import Path

import mcp_divination
from conftest import SRC, TEST_INSTALLED
from mcp_divination.server import build_server


def test_the_checkout_is_what_is_under_test():
    location = Path(mcp_divination.__file__).resolve()
    assert location.is_relative_to(SRC) != TEST_INSTALLED


def test_the_server_builds():
    assert build_server() is not None
