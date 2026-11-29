"""The generated MCP tool documentation and its renderer."""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import render_tools  # noqa: E402


def test_the_tool_document_is_not_stale():
    """To fix a failure, do not edit the page: run ``make -C docs documents``."""
    assert (REPO / "docs" / "tools.md").read_text() == render_tools.render(
        render_tools.registered_tools()
    )


def test_every_registered_tool_documents_its_schema():
    tools = render_tools.registered_tools()
    rendered = render_tools.render(tools)

    for name in ("secure_seed", "secure_random", "random", "deal"):
        assert f"## `{name}`" in rendered
    assert rendered.count("### Returns") == len(tools)
    assert "- `seed` (string; required)" in rendered
    assert '- `offset` (string; default "0")' in rendered
    assert "- `count` (integer; default 1; minimum 1; maximum 1000)" in rendered
    assert "- `low` (string or null; default null)" in rendered
    assert "- `next_offset` (integer or string; required)" in rendered
    assert "An entropy source modelled on traditional divination." in rendered
