"""Expose mcp-divination's tools through an MCP server over stdio."""

from __future__ import annotations

import argparse
import functools
import sys
from collections.abc import Callable, Sequence
from typing import Annotated, Any

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.mcpserver.utilities.func_metadata import ArgModelBase
from mcp.types import ToolAnnotations
from pydantic import BaseModel, ConfigDict, Field, StrictInt, WithJsonSchema

from . import __version__, draws, messages
from .draws import MAX_COUNT, Kind, StreamKind
from .errors import DivinationError
from .install import is_server_marker

INSTRUCTIONS = """\
An entropy source modelled on traditional divination.

Two sources. The secure source (secure_seed, secure_random) is the operating
system's and never repeats. The seeded tools (random, deal) are repeatable:
the same seed, offset and arguments always give the same values, and nothing
is kept between calls, so a stream continues across calls by passing the
next_offset a result returns. Take a seed from secure_seed, or use any string.

random draws with replacement; deal draws from a deck without repeats, and
each seed deals a deck once.
"""


def _forbid_unknown_arguments() -> None:
    """Make an unrecognised tool argument an error rather than a silent no-op.

    The SDK builds each tool's argument model on ``ArgModelBase``, which leaves
    pydantic's default ``extra="ignore"``, so a misspelled argument would be
    dropped before the tool is entered and the caller would get an answer to a
    question it did not ask. Set before any tool is registered, this also puts
    ``additionalProperties: false`` into the published schemas.

    It reaches into the SDK, which offers no supported way to ask for strict
    arguments, and so it is process-wide: importing this module makes every
    tool registered afterwards on *any* ``MCPServer`` in the process strict,
    not only these. ``test_unknown_arguments_are_rejected`` fails if a later
    SDK stops honouring it.
    """
    ArgModelBase.model_config["extra"] = "forbid"


_forbid_unknown_arguments()


def _reported[**P, T](function: Callable[P, T]) -> Callable[P, T]:
    """Render a :class:`DivinationError` from a tool as the sentence a caller reads."""

    @functools.wraps(function)
    def reported(*args: P.args, **kwargs: P.kwargs) -> T:
        try:
            return function(*args, **kwargs)
        except DivinationError as exc:
            raise ToolError(messages.render(exc)) from exc

    return reported


# --- Arguments -------------------------------------------------------------

Seed = Annotated[
    str,
    Field(description="Any string; secure_seed gives a fresh one. The same seed repeats results"),
]
# Strict, so that JSON true is refused rather than read as 1: a boolean where a
# number belongs is the caller's mistake, and the engine refuses one too.
#
# Published as strings although small JSON integers are accepted. A client that
# sees an integer allowed may turn a digit string into a JSON number before
# sending it, rounding anything beyond 2^53; Claude Code does. Told the value
# is a string, it sends the digits as given.
_DIGITS = {"type": "string", "pattern": "^-?[0-9]+$"}
Offset = Annotated[
    StrictInt | str,
    WithJsonSchema(_DIGITS),
    Field(
        description=(
            'Position in the stream to start at, from 0, as decimal digits such as "0"; '
            "pass the last next_offset back as given"
        )
    ),
]
Count = Annotated[
    StrictInt,
    Field(description=f"How many values to return, at most {MAX_COUNT}", ge=1, le=MAX_COUNT),
]
Bound = Annotated[
    StrictInt | str | None,
    WithJsonSchema({"anyOf": [_DIGITS, {"type": "null"}]}),
    Field(
        description=(
            'Integer bound, included in the range, as decimal digits such as "6". '
            "Ranges beyond 2^53 give their values as strings"
        )
    ),
]
Items = Annotated[
    list[Any] | None,
    Field(description="The items to draw from: any JSON values, returned as given"),
]
Weights = Annotated[
    list[StrictInt] | None,
    Field(description="Non-negative integer weights, one per item; omitted means equal"),
]


def _kind(kinds: Sequence[Kind]) -> Any:
    described = {
        "integer": "'integer' (needs low and high)",
        "float": "'float' (in [0, 1))",
        "choice": "'choice' (needs items, optional weights)",
        "deal": "'deal' (items, or low and high, with no repeats)",
    }
    return Field(description="What to draw: " + ", ".join(described[kind] for kind in kinds))


# --- Results ---------------------------------------------------------------


class _Result(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SeedResult(_Result):
    seed: Annotated[str, Field(description="A new 128-bit seed, as 32 hex digits")]


class SecureResult(_Result):
    values: Annotated[list[Any], Field(description="The values drawn")]


class SeededResult(_Result):
    values: Annotated[list[Any], Field(description="The values drawn")]
    seed: Annotated[str, Field(description="The seed drawn from")]
    offset: Annotated[int | str, Field(description="Position of the first value")]
    next_offset: Annotated[int | str, Field(description="The offset that continues this stream")]
    algorithm: Annotated[
        str, Field(description="Version of the algorithm; results repeat only within one")
    ]


class DealResult(SeededResult):
    size: Annotated[int | str, Field(description="Items in the deck")]
    remaining: Annotated[int | str, Field(description="Items still to deal for this seed")]


# --- Server ----------------------------------------------------------------


def build_server() -> MCPServer:
    """Build the server with its tools registered, ready to run."""
    server = MCPServer(name="mcp-divination", version=__version__, instructions=INSTRUCTIONS)

    @server.tool(
        annotations=ToolAnnotations(read_only_hint=True, idempotent_hint=False),
        description=(
            "A new seed from the secure source, to pass to random and deal. Take a "
            "new one whenever a fresh, unpredictable stream or deck is wanted."
        ),
    )
    @_reported
    def secure_seed() -> SeedResult:
        return SeedResult(**draws.secure_seed())

    @server.tool(
        annotations=ToolAnnotations(read_only_hint=True, idempotent_hint=False),
        description=(
            "One-off values from the operating system's secure source: integers, "
            "floats, choices from a list, or a deal without repeats. Not repeatable; "
            "use random or deal with a seed for results that can be reproduced."
        ),
    )
    @_reported
    def secure_random(
        kind: Annotated[Kind, _kind(draws.SECURE_KINDS)],
        count: Count = 1,
        low: Bound = None,
        high: Bound = None,
        items: Items = None,
        weights: Weights = None,
    ) -> SecureResult:
        return SecureResult(
            **draws.secure_random(
                kind, count=count, low=low, high=high, items=items, weights=weights
            )
        )

    @server.tool(
        name="random",
        annotations=ToolAnnotations(read_only_hint=True, idempotent_hint=True),
        description=(
            "Values from the seeded random stream, with replacement: integers, "
            "floats or choices from a list. The value at each position depends only "
            "on the seed, the position and the arguments, so a stream continues "
            "across calls from next_offset."
        ),
    )
    @_reported
    def random_(
        seed: Seed,
        kind: Annotated[StreamKind, _kind(draws.STREAM_KINDS)],
        offset: Offset = "0",
        count: Count = 1,
        low: Bound = None,
        high: Bound = None,
        items: Items = None,
        weights: Weights = None,
    ) -> SeededResult:
        return SeededResult(
            **draws.seeded_random(
                seed,
                kind,
                offset=offset,
                count=count,
                low=low,
                high=high,
                items=items,
                weights=weights,
            )
        )

    @server.tool(
        annotations=ToolAnnotations(read_only_hint=True, idempotent_hint=True),
        description=(
            "Deal from a deck without repeats: the deck is items, or the integers "
            "low to high, shuffled by the seed. Continue from next_offset, passing "
            "the same deck each call. Each seed deals the deck once; past the end, "
            "take a new seed."
        ),
    )
    @_reported
    def deal(
        seed: Seed,
        offset: Offset = "0",
        count: Count = 1,
        items: Items = None,
        low: Bound = None,
        high: Bound = None,
    ) -> DealResult:
        return DealResult(
            **draws.deal(seed, offset=offset, count=count, items=items, low=low, high=high)
        )

    return server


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
