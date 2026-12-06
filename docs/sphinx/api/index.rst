API reference
=============

Generated from the docstrings in ``src/divinatory``. Grouped by layer
rather than alphabetically: each group depends on the ones above it, and
nothing depends on a group below.

Entropy
-------

:mod:`divinatory.engine` is the two sources, secure and seeded, and the
draws made from them. :mod:`divinatory.decks` is the built-in decks, loaded
from data files in the package, and :mod:`divinatory.casting` the casting
procedures, the I Ching and geomancy. :mod:`divinatory.dice` reads dice
notation such as ``3d6+10`` and rolls it. :mod:`divinatory.interpretations` is the
public-domain texts on what the decks' items and the casts' results mean, with
where each came from. :mod:`divinatory.draws` is the requests the
tools answer, checked and drawn, with no MCP in it, so that what a tool does
can be tested without a server.

.. toctree::
   :maxdepth: 1

   engine
   decks
   casting
   dice
   interpretations
   draws

Failures
--------

An error carries a code and its facts, never prose. :mod:`divinatory.errors`
is the carrier, and :mod:`divinatory.messages` holds the sentence for
every code.

.. toctree::
   :maxdepth: 1

   errors
   messages

Front ends
----------

:mod:`divinatory.server` serves the tools over stdio.
:mod:`divinatory.cli` is the ``divinatory`` command, which registers
that server with a project's coding harnesses through
:mod:`divinatory.install`.

.. toctree::
   :maxdepth: 1

   server
   cli
   install
