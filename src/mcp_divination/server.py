"""Expose mcp-divination's tools through an MCP server over stdio."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from mcp.server import MCPServer

from . import __version__

INSTRUCTIONS = """\
An entropy source modelled on traditional divination.
"""


def build_server() -> MCPServer:
    """Build the server with its tools registered, ready to run."""
    return MCPServer(name="mcp-divination", version=__version__, instructions=INSTRUCTIONS)


def main(argv: Sequence[str] | None = None) -> int:
    """Parse the command line and serve over stdio until the client disconnects."""
    parser = argparse.ArgumentParser(prog="mcp-divination", description=__doc__)
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.parse_args(argv)
    build_server().run("stdio")
    return 0
