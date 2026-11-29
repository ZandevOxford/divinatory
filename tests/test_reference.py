"""The generated API reference in ``docs/reference``, and whether it is still true.

The reference is rendered from the docstrings and committed, so that GitHub
serves it. Committed build output can go stale without anything about reading
it saying so, which is what these check.

The invariants run on the committed tree with no Sphinx: each is a defect a
render produced while building cleanly. ``test_the_reference_is_not_stale``
re-renders into a temporary tree and compares, which needs the ``docs`` extra
and is skipped without it. It rebuilds elsewhere on purpose: a test that
regenerated in place would repair what it checks and pass for ever.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
DOCS = REPO / "docs"
sys.path.insert(0, str(REPO / "tools"))

import render_reference  # noqa: E402

SECTION = render_reference.SECTION
MODULES = sorted(
    path.stem
    for path in (REPO / "src" / "mcp_divination").glob("*.py")
    if not path.stem.startswith("_")
)


def section_files(root: Path) -> dict[str, str]:
    """Every file of the section under ``root``, keyed by relative path.

    A mapping so that a failure names the page that differs.
    """
    found = [root / f"{SECTION}.md", *(root / SECTION).rglob("*")]
    return {str(p.relative_to(root)): p.read_text() for p in sorted(found) if p.is_file()}


def pages(root: Path = DOCS) -> list[Path]:
    return [root / f"{SECTION}.md", *sorted((root / SECTION).glob("*.md"))]


def test_every_module_has_a_page():
    """A new module is documented, and a removed one leaves no page behind."""
    assert sorted(p.stem for p in (DOCS / SECTION).glob("*.md")) == MODULES
    rst = sorted(p.stem for p in (DOCS / "sphinx" / "api").glob("*.rst"))
    assert rst == sorted([*MODULES, "index"])


def test_no_signature_lost_its_keyword_only_marker():
    """The markdown builder drops the node holding a keyword-only ``*``.

    A signature then reads ``f(a, b, , log=None)``. ``docs/sphinx/conf.py``
    carries the fix.
    """
    offenders = {p.name: len(re.findall(r", ,", p.read_text())) for p in pages()}
    assert not {name: n for name, n in offenders.items() if n}


def test_no_smartquote_reached_the_markdown():
    """``--`` stays ``--``: these files are committed source, not typeset pages."""
    offenders = {p.name: p.read_text().count("–") + p.read_text().count("—") for p in pages()}
    assert not {name: n for name, n in offenders.items() if n}


def test_every_link_and_anchor_resolves():
    """Page links resolve, and so does every anchor, as GitHub reads one.

    GitHub derives a heading's anchor from its text, never Sphinx's target
    name, so a link to ``#mcp_divination.engine.secure_seed`` works only
    because the builder writes an explicit ``<a id>``. Absolute links are left
    alone.
    """
    broken = []
    for page in pages():
        for match in re.finditer(r"\]\((?!\w+:)([^)#]*)(?:#([^)]*))?\)", page.read_text()):
            target = (page.parent / match.group(1)).resolve() if match.group(1) else page
            if not target.exists():
                broken.append(f"{page.name} -> {match.group(0)}")
            elif match.group(2) and f'<a id="{match.group(2)}"></a>' not in target.read_text():
                broken.append(f"{page.name} -> {match.group(0)}")
    assert broken == []


def test_no_page_names_the_machine_it_was_built_on():
    """A module constant is rendered by its ``repr``, so a path would leak in."""
    named = {name for name, text in section_files(DOCS).items() if str(REPO) in text}
    assert not named


@pytest.fixture(scope="module")
def regenerated(tmp_path_factory) -> Path:
    """Render the reference again, from the current docstrings, into a temp tree."""
    for module in ("sphinx", "sphinx_markdown_builder"):
        pytest.importorskip(module, reason=f"{module} is needed; install the docs extra")

    build = tmp_path_factory.mktemp("markdown")
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-b", "markdown", str(DOCS / "sphinx"), str(build)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr

    dest = tmp_path_factory.mktemp("documents")
    assert render_reference.rearrange(build, dest) == 0
    return dest


def test_the_reference_is_not_stale(regenerated):
    """To fix a failure, do not edit the page: run ``make -C docs documents``."""
    fresh = section_files(regenerated)
    committed = section_files(DOCS)

    # A page added or removed reads differently from a page whose content moved.
    assert sorted(fresh) == sorted(committed)
    assert fresh == committed
