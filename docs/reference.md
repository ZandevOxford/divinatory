<a id="api-reference"></a>

# API reference

Generated from the docstrings in `src/mcp_divination`. Grouped by layer
rather than alphabetically: each group depends on the ones above it, and
nothing depends on a group below.

<a id="entropy"></a>

## Entropy

[`mcp_divination.engine`](reference/engine.md#module-mcp_divination.engine) is the two sources, secure and seeded, and the
draws made from them. [`mcp_divination.draws`](reference/draws.md#module-mcp_divination.draws) is the requests the tools
answer, checked and drawn, with no MCP in it, so that what a tool does can be
tested without a server.

* [mcp_divination.engine](reference/engine.md)
* [mcp_divination.draws](reference/draws.md)

<a id="failures"></a>

## Failures

An error carries a code and its facts, never prose. [`mcp_divination.errors`](reference/errors.md#module-mcp_divination.errors)
is the carrier, and [`mcp_divination.messages`](reference/messages.md#module-mcp_divination.messages) holds the sentence for
every code.

* [mcp_divination.errors](reference/errors.md)
* [mcp_divination.messages](reference/messages.md)

<a id="front-ends"></a>

## Front ends

[`mcp_divination.server`](reference/server.md#module-mcp_divination.server) serves the tools over stdio.
[`mcp_divination.cli`](reference/cli.md#module-mcp_divination.cli) is the `mcp-divination` command, which registers
that server with a project's coding harnesses through
[`mcp_divination.install`](reference/install.md#module-mcp_divination.install).

* [mcp_divination.server](reference/server.md)
* [mcp_divination.cli](reference/cli.md)
* [mcp_divination.install](reference/install.md)
