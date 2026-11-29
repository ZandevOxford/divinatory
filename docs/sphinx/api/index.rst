API reference
=============

Generated from the docstrings in ``src/mcp_divination``. Grouped by layer
rather than alphabetically: each group depends on the ones above it, and
nothing depends on a group below.

Entropy
-------

:mod:`mcp_divination.engine` is the two sources, secure and seeded, and the
draws made from them. :mod:`mcp_divination.draws` is the requests the tools
answer, checked and drawn, with no MCP in it, so that what a tool does can be
tested without a server.

.. toctree::
   :maxdepth: 1

   engine
   draws

Failures
--------

An error carries a code and its facts, never prose. :mod:`mcp_divination.errors`
is the carrier, and :mod:`mcp_divination.messages` holds the sentence for
every code.

.. toctree::
   :maxdepth: 1

   errors
   messages

Front ends
----------

:mod:`mcp_divination.server` serves the tools over stdio.
:mod:`mcp_divination.cli` is the ``mcp-divination`` command, which registers
that server with a project's coding harnesses through
:mod:`mcp_divination.install`.

.. toctree::
   :maxdepth: 1

   server
   cli
   install
