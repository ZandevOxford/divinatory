"""Sphinx configuration for the mcp-divination API documentation.

The docstrings in ``src/mcp_divination`` are already written as
reStructuredText, with ``:func:`` and ``:mod:`` roles and ``#:`` comments on
module constants, so autodoc renders them without a translation layer.

The build that matters is the **markdown** one: ``make -C docs documents``
renders these pages as markdown into ``docs/reference``, which is committed so
that GitHub serves it as it stands. The HTML build is for checking the pages
under ``-W`` and for reading locally.
"""

from __future__ import annotations

import sys
from pathlib import Path

# The package is normally installed editable into the project's environment,
# but keep a working build in a bare checkout too.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from mcp_divination import __version__  # noqa: E402

project = "mcp-divination"
author = "John Reynolds"
copyright = "2026, John Reynolds"
version = __version__
release = __version__

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.intersphinx",
    # Adds the `markdown` builder and nothing else; the HTML build is unaffected
    # by its presence. See "The markdown build" at the foot of this file.
    "sphinx_markdown_builder",
]

# Read the modules in the order they are written, so a page follows the file
# rather than the alphabet.
autodoc_member_order = "bysource"
autodoc_typehints = "signature"
autodoc_typehints_format = "short"
autodoc_default_options = {
    "members": True,
    "show-inheritance": True,
    # Dataclass fields and the few methods with no docstring of their own. This
    # does not reach module constants: autodoc needs a `#:` comment for those.
    "undoc-members": True,
}

# `from __future__ import annotations` makes every annotation a string; this
# keeps signatures rendering as the names in the source.
autodoc_preserve_defaults = True

# **The inventory is committed**, as `python_objects.inv` beside this file, and
# read straight off disk: no fetch and no cache. The generated markdown is
# committed, so the links it holds must depend on the tree and not on when the
# build last fetched an inventory, and no build here needs the network.
# `make -C docs inventory` refetches it, as its own reviewable change.
intersphinx_mapping = {"python": ("https://docs.python.org/3", "python_objects.inv")}
intersphinx_timeout = 5

nitpicky = False

exclude_patterns = ["_build"]

html_theme = "furo"
html_title = f"mcp-divination {version}"


# ---------------------------------------------------------------------------
# The markdown build
#
# Both settings below are repairs: without either, the build is wrong in a way
# that does not fail.
# ---------------------------------------------------------------------------

# Smartquotes rewrite every `--` in a docstring as an en dash: right for HTML,
# wrong for a file that is committed and read as source. Switched off for this
# builder alone. The first two entries are Sphinx's own default, which naming
# this setting at all would otherwise drop.
smartquotes_excludes = {"languages": ["ja"], "builders": ["man", "text", "markdown"]}

# The pages link to `#module-mcp_divination.engine` and
# `#mcp_divination.engine.secure_seed`, Sphinx's own target names, but GitHub
# makes a heading's anchor from its text, so none of those would resolve. These
# put an explicit `<a id="...">` before each section and each signature, which
# GitHub keeps.
markdown_anchor_sections = True
markdown_anchor_signatures = True


def setup(app):
    """Teach the markdown builder the one node it drops silently.

    Sphinx wraps the PEP 3102 keyword-only ``*`` separator in a docutils
    ``abbreviation`` node. The markdown builder has no handler for that node, so
    it warns and emits nothing, and a signature comes out as
    ``f(a, b, , log=None)``: a doubled comma, and no longer the truth about
    which parameters are keyword-only.

    The node's child is an ordinary text node, so doing nothing in both
    directions is the whole fix. Written as visitors on the translator, so that
    it stops applying if the builder grows a handler of its own.
    """
    from sphinx_markdown_builder.translator import MarkdownTranslator

    def visit_abbreviation(self, node):
        pass

    def depart_abbreviation(self, node):
        pass

    MarkdownTranslator.visit_abbreviation = visit_abbreviation
    MarkdownTranslator.depart_abbreviation = depart_abbreviation
