"""The generated command-line documentation and its renderer."""

from __future__ import annotations

import sys
from pathlib import Path

from divinatory.cli import build_parser

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import render_cli  # noqa: E402


def test_the_cli_document_is_not_stale():
    """To fix a failure, do not edit the page: run ``make -C docs documents``."""
    assert (REPO / "docs" / "cli.md").read_text() == render_cli.render(build_parser())


def test_usage_has_a_heading_instead_of_argparses_label():
    rendered = render_cli.render(build_parser())

    assert "## Usage\n\n```text\ndivinatory " in rendered
    assert "### Usage\n\n```text\ndivinatory init " in rendered
    assert "### Usage\n\n```text\ndivinatory uninit " in rendered
    assert "### Usage\n\n```text\ndivinatory desktop " in rendered
    assert "usage: " not in rendered
