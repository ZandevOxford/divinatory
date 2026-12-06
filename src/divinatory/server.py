"""Expose divinatory's tools through an MCP server over stdio."""

from __future__ import annotations

import argparse
import functools
import sys
from collections.abc import Callable, Sequence
from typing import Annotated, Any, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.mcpserver.utilities.func_metadata import ArgModelBase
from mcp.types import ToolAnnotations
from pydantic import BaseModel, ConfigDict, Field, StrictInt, WithJsonSchema, model_serializer

from . import __version__, casting, decks, draws, interpretations, messages
from .dice import MAX_DICE, MAX_SIDES
from .draws import MAX_CASTS, MAX_COUNT, Kind, StreamKind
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

Built-in decks (list_decks) are named with deck: tarot, runes, playing cards,
dice and a coin. Each value is then an object with the item's fields, plus any
attributes drawn with it, such as a tarot card's orientation; these repeat
with the seed like the items, and can be ignored when not wanted.

To roll dice by notation, use kind="dice" with dice such as "3d6+10" or
"2d6 + 1d8 - 1" (d% is a d100): each value lists every die and its total, and
the result totals all the rolls.

cast performs a whole divination by a traditional procedure: the I Ching by
yarrow stalks or three coins, or a geomantic chart. Each cast reports every
step of its working along with the outcome, and is seeded like random.

Interpretations are off by default. With interpret=true, values drawn from
tarot or playing cards, and the hexagrams or figures of a cast, carry the
text of public-domain books on their meaning (Waite, Foli, Legge, Hartmann),
and the result credits each book. interpret looks up any item's texts.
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
_UNSIGNED_DIGITS = {"type": "string", "pattern": "^[0-9]+$"}
Offset = Annotated[
    StrictInt | str,
    WithJsonSchema(_UNSIGNED_DIGITS),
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
DeckName = Literal[*decks.builtin()]  # type: ignore[valid-type]
MethodName = Literal[*casting.METHODS]  # type: ignore[valid-type]
Deck = Annotated[
    DeckName | None,
    Field(
        description=(
            "A built-in deck to draw from instead of items; values are then objects. "
            "list_decks describes them"
        )
    ),
]


Dice = Annotated[
    str | None,
    WithJsonSchema({"anyOf": [{"type": "string", "pattern": "^[0-9d%+\\- ]+$"}, {"type": "null"}]}),
    Field(
        description=(
            "Dice notation for kind 'dice': NdM terms and whole numbers joined by + or -, "
            f"such as '3d6+10' or '2d6 + 1d8 - 1'; d% is a d100. At most {MAX_DICE} dice "
            f"a roll, and sides and numbers up to {MAX_SIDES}"
        )
    ),
]


def _kind(kinds: Sequence[Kind]) -> Any:
    described = {
        "integer": "'integer' (needs low and high)",
        "float": "'float' (in [0, 1))",
        "choice": "'choice' (needs items or deck, optional weights)",
        "dice": "'dice' (needs dice, such as '3d6+10')",
        "deal": "'deal' (items, low and high, or deck, with no repeats)",
    }
    return Field(description="What to draw: " + ", ".join(described[kind] for kind in kinds))


Interpret = Annotated[
    bool,
    Field(
        description=(
            "Add each value's traditional interpretation, from public-domain books, and "
            "credit the books. Only for built-in decks that have some: tarot, cards"
        )
    ),
]
InterpretTarget = Literal[*interpretations.targets()]  # type: ignore[valid-type]


# --- Results ---------------------------------------------------------------


class _Result(BaseModel):
    model_config = ConfigDict(extra="forbid")

    @model_serializer(mode="wrap")
    def _omit_absent(self, handler: Any) -> dict[str, Any]:
        """Leave ``sources`` and ``total`` out, rather than null, when they do not apply."""
        data = handler(self)
        for name in ("sources", "total"):
            if name in data and data[name] is None:
                del data[name]
        return data


class SeedResult(_Result):
    seed: Annotated[str, Field(description="A new 128-bit seed, as 32 hex digits")]


class DeckSummary(_Result):
    id: Annotated[str, Field(description="The name to pass as deck")]
    name: str
    description: str
    size: Annotated[int, Field(description="Items in the deck")]
    attributes: Annotated[
        list[dict[str, Any]],
        Field(
            description=(
                "Drawn with each item: name, possible values, and any item ids it skips "
                "(given as null for those)"
            )
        ),
    ]
    interpretations: Annotated[
        list[str],
        Field(description="The books whose interpretations interpret=true adds, if any"),
    ]
    items: Annotated[
        list[dict[str, Any]] | None,
        Field(description="Every item in deck order, when one deck was asked for"),
    ] = None


class DecksResult(_Result):
    decks: list[DeckSummary]


Sources = Annotated[
    dict[str, Any] | None,
    Field(
        description=(
            "With interpret: each book interpreted from, by the key used in each value's "
            "interpretation, with its credit, provenance and what its fields hold"
        )
    ),
]


Total = Annotated[
    int | None,
    Field(description="With kind 'dice': the sum of every roll's total"),
]


class SecureResult(_Result):
    values: Annotated[list[Any], Field(description="The values drawn")]
    total: Total = None
    sources: Sources = None


class SeededResult(_Result):
    values: Annotated[list[Any], Field(description="The values drawn")]
    seed: Annotated[str, Field(description="The seed drawn from")]
    offset: Annotated[int | str, Field(description="Position of the first value")]
    next_offset: Annotated[int | str, Field(description="The offset that continues this stream")]
    algorithm: Annotated[
        str, Field(description="Version of the algorithm; results repeat only within one")
    ]
    total: Total = None
    sources: Sources = None


class InterpretResult(_Result):
    of: Annotated[str, Field(description="The deck or system interpreted")]
    sources: Annotated[
        dict[str, Any],
        Field(description="Each book that interprets it: credit, provenance and fields"),
    ]
    item: Annotated[str | None, Field(description="The item looked up")] = None
    interpretations: Annotated[
        dict[str, Any] | None,
        Field(description="Each book's text for the item, by source; null where it has none"),
    ] = None


class DealResult(SeededResult):
    size: Annotated[int | str, Field(description="Items in the deck")]
    remaining: Annotated[int | str, Field(description="Items still to deal for this seed")]


# --- Server ----------------------------------------------------------------


def build_server() -> MCPServer:
    """Build the server with its tools registered, ready to run."""
    server = MCPServer(name="divinatory", version=__version__, instructions=INSTRUCTIONS)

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
            "floats, choices from a list, dice rolled by notation such as '3d6+10', "
            "or a deal without repeats. Not repeatable; "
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
        deck: Deck = None,
        dice: Dice = None,
        interpret: Interpret = False,
    ) -> SecureResult:
        return SecureResult(
            **draws.secure_random(
                kind,
                count=count,
                low=low,
                high=high,
                items=items,
                weights=weights,
                deck=deck,
                dice=dice,
                interpret=interpret,
            )
        )

    @server.tool(
        name="random",
        annotations=ToolAnnotations(read_only_hint=True, idempotent_hint=True),
        description=(
            "Values from the seeded random stream, with replacement: integers, "
            "floats, choices from a list or a built-in deck (coin, tarot), or dice "
            "rolled by notation such as '3d6+10', each die listed and totalled. The "
            "value at each position depends only on the seed, the position and the "
            "arguments, so a stream continues across calls from next_offset."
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
        deck: Deck = None,
        dice: Dice = None,
        interpret: Interpret = False,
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
                deck=deck,
                dice=dice,
                interpret=interpret,
            )
        )

    @server.tool(
        annotations=ToolAnnotations(read_only_hint=True, idempotent_hint=True),
        description=(
            "Deal from a deck without repeats: the deck is items, the integers "
            "low to high, or a built-in deck such as tarot, shuffled by the seed. "
            "Continue from next_offset, passing the same deck each call. Each seed "
            "deals the deck once; past the end, take a new seed."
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
        deck: Deck = None,
        interpret: Interpret = False,
    ) -> DealResult:
        return DealResult(
            **draws.deal(
                seed,
                offset=offset,
                count=count,
                items=items,
                low=low,
                high=high,
                deck=deck,
                interpret=interpret,
            )
        )

    @server.tool(
        annotations=ToolAnnotations(read_only_hint=True, idempotent_hint=True),
        description=(
            "Cast a divination by a traditional procedure, simulated step by step: "
            "'iching-yarrow' (Zhu Xi's yarrow-stalk method) or 'iching-coins' (three "
            "coins) give six lines, the changing lines and the primary and relating "
            "hexagrams in King Wen order; 'geomancy' gives the sixteen rows of marks "
            "and the whole shield chart, Mothers to Judge and Reconciler. Every step "
            "of the working is reported. Seeded: the same seed, method and offset "
            "always give the same cast, and casts continue from next_offset."
        ),
    )
    @_reported
    def cast(
        seed: Seed,
        method: Annotated[MethodName, Field(description="The procedure to follow")],
        offset: Offset = "0",
        count: Annotated[
            StrictInt,
            Field(description=f"How many casts to make, at most {MAX_CASTS}", ge=1, le=MAX_CASTS),
        ] = 1,
        interpret: Annotated[
            bool,
            Field(
                description=(
                    "Add Legge's I Ching text (the judgement, and each changing line) or "
                    "Hartmann's geomantic significations, crediting the books"
                )
            ),
        ] = False,
    ) -> SeededResult:
        return SeededResult(
            **draws.cast(seed, method, offset=offset, count=count, interpret=interpret)
        )

    @server.tool(
        annotations=ToolAnnotations(read_only_hint=True, idempotent_hint=True),
        description=(
            "The built-in decks that deal, random and secure_random take as deck, with "
            "the attributes drawn with each item. Name one deck to list its items too."
        ),
    )
    @_reported
    def list_decks(
        deck: Annotated[
            DeckName | None, Field(description="A deck to list in full, with its items")
        ] = None,
    ) -> DecksResult:
        return DecksResult(**draws.list_decks(deck))

    @server.tool(
        annotations=ToolAnnotations(read_only_hint=True, idempotent_hint=True),
        description=(
            "The traditional interpretations of a deck's items or a casting system's "
            "results, from public-domain books, each credited: tarot (Waite), cards "
            "(Foli), iching (Legge; items are hexagram numbers) and geomancy (Hartmann; "
            "items are figure ids). Without item, describes the books."
        ),
    )
    @_reported
    def interpret(
        of: Annotated[InterpretTarget, Field(description="The deck or system")],
        item: Annotated[
            str | None,
            Field(description='An item id, a hexagram number such as "1", or a figure id'),
        ] = None,
    ) -> InterpretResult:
        return InterpretResult(**interpretations.interpret(of, item))

    return server


def main(argv: Sequence[str] | None = None) -> int:
    """Parse the command line and serve over stdio until the client disconnects.

    The marker ``divinatory init`` writes into Codex's entry, so a later run
    can recognise it, is dropped before parsing.
    """
    argv = [arg for arg in (sys.argv[1:] if argv is None else argv) if not is_server_marker(arg)]
    parser = argparse.ArgumentParser(prog="divinatory-server", description=__doc__)
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.parse_args(argv)
    build_server().run("stdio")
    return 0
