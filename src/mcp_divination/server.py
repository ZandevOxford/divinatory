"""Expose mcp-divination's tools through an MCP server over stdio."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from mcp.server import MCPServer

from . import __version__
from .install import is_server_marker

INSTRUCTIONS = """\
An entropy source modelled on traditional divination.
"""


def build_server() -> MCPServer:
    """Build the server with its tools registered, ready to run."""
    return MCPServer(name="mcp-divination", version=__version__, instructions=INSTRUCTIONS)


def main(argv: Sequence[str] | None = None) -> int:
    """Parse the command line and serve over stdio until the client disconnects.

    The marker ``mcp-divination init`` writes into Codex's entry, so a later run
    can recognise it, is dropped before parsing.
    """
    argv = [arg for arg in (sys.argv[1:] if argv is None else argv) if not is_server_marker(arg)]
    parser = argparse.ArgumentParser(prog="mcp-divination-server", description=__doc__)
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.parse_args(argv)
    build_server().run("stdio")
    return 0
