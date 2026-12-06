<a id="api-reference"></a>

# API reference

Generated from the docstrings in `src/divinatory`. Grouped by layer
rather than alphabetically: each group depends on the ones above it, and
nothing depends on a group below.

<a id="entropy"></a>

## Entropy

[`divinatory.engine`](reference/engine.md#module-divinatory.engine) is the two sources, secure and seeded, and the
draws made from them. [`divinatory.decks`](reference/decks.md#module-divinatory.decks) is the built-in decks, loaded
from data files in the package, and [`divinatory.casting`](reference/casting.md#module-divinatory.casting) the casting
procedures, the I Ching and geomancy. [`divinatory.dice`](reference/dice.md#module-divinatory.dice) reads dice
notation such as `3d6+10` and rolls it. [`divinatory.interpretations`](reference/interpretations.md#module-divinatory.interpretations) is the
public-domain texts on what the decks' items and the casts' results mean, with
where each came from. [`divinatory.draws`](reference/draws.md#module-divinatory.draws) is the requests the
tools answer, checked and drawn, with no MCP in it, so that what a tool does
can be tested without a server.

* [divinatory.engine](reference/engine.md)
* [divinatory.decks](reference/decks.md)
* [divinatory.casting](reference/casting.md)
* [divinatory.dice](reference/dice.md)
* [divinatory.interpretations](reference/interpretations.md)
* [divinatory.draws](reference/draws.md)

<a id="failures"></a>

## Failures

An error carries a code and its facts, never prose. [`divinatory.errors`](reference/errors.md#module-divinatory.errors)
is the carrier, and [`divinatory.messages`](reference/messages.md#module-divinatory.messages) holds the sentence for
every code.

* [divinatory.errors](reference/errors.md)
* [divinatory.messages](reference/messages.md)

<a id="front-ends"></a>

## Front ends

[`divinatory.server`](reference/server.md#module-divinatory.server) serves the tools over stdio.
[`divinatory.cli`](reference/cli.md#module-divinatory.cli) is the `divinatory` command, which registers
that server with a project's coding harnesses through
[`divinatory.install`](reference/install.md#module-divinatory.install).

* [divinatory.server](reference/server.md)
* [divinatory.cli](reference/cli.md)
* [divinatory.install](reference/install.md)
