"""The requests the tools answer, checked and drawn, with JSON-ready results.

Between the MCP server and :mod:`divinatory.engine`, with no MCP in it, so
that what a tool does can be tested without a server. The server's job is only
to declare the arguments and render a :class:`DivinationError` as a sentence.

A request names a *kind* of draw and the arguments that kind takes:

* ``integer``: ``low`` and ``high``, both included.
* ``float``: nothing; a float in ``[0, 1)``.
* ``choice``: ``items`` or a built-in ``deck``, and optionally integer
  ``weights``, one per item.
* ``dice``: ``dice``, notation such as ``3d6+10`` (:mod:`divinatory.dice`).
  Each value is one roll: every die, each term's subtotal and the total; the
  result also gives ``total``, the sum of every roll's total. A roll is one
  position of the stream, however many dice it throws.
* ``deal``: a deck, either ``items``, the integers ``low`` to ``high`` or a
  built-in ``deck``, dealt without repeats. Seeded deals are their own tool, so
  this kind is only for the secure source.

A built-in deck (:mod:`divinatory.decks`) gives each value as an object: the
item's fields and any attributes drawn with it, such as a tarot card's
orientation. In a seeded result an attribute comes from a stream of its own at
the item's position, so it repeats with the seed, continues across calls like
the items, and never changes which items are drawn.

With ``interpret``, each value from a built-in deck, and each hexagram or
figure of a cast, also carries an ``interpretation``: every source's text for
it (:mod:`divinatory.interpretations`), keyed by source. The result then names
the ``sources``, crediting each book and saying what its fields hold. Asking
for one where no source has anything to say, for a caller's own items, dice or
runes, is refused rather than answered with nothing.

An argument that does not belong to the kind is refused rather than ignored: a
caller who sent one meant something by it, and silently dropping it would
answer a different question from the one asked.

Integers in JSON lose precision above 2**53 in some clients, so a bound or an
offset may be given as a string of decimal digits, and one given as a JSON
integer beyond 2**53 - 1 is refused: it may already have been rounded on the
way, and nothing here could tell. When a range reaches
beyond that a result gives *every* value in it as a string, along with a
deck's size, remaining count and offsets: the type of a result depends on the
request, never on the luck of the draw. Bounds are limited to
:data:`BOUND_LIMIT`, which keeps every value writable as a string.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from random import Random
from typing import Any, Literal

from . import casting, decks, dice, engine, interpretations
from .errors import DivinationError

Kind = Literal["integer", "float", "choice", "dice", "deal"]
StreamKind = Literal["integer", "float", "choice", "dice"]

#: The kinds a random stream draws; a seeded deal is the ``deal`` tool instead.
STREAM_KINDS: tuple[Kind, ...] = ("integer", "float", "choice", "dice")
SECURE_KINDS: tuple[Kind, ...] = (*STREAM_KINDS, "deal")

MAX_COUNT = 1000
"""The most values one call returns: a result lands in a context window."""

MAX_CASTS = 20
"""The most casts one call returns. A cast reports all its working, and a
geomantic chart is a few kilobytes of JSON."""

SAFE_INTEGER = 2**53 - 1
"""The largest integer every JSON client reads exactly."""

BOUND_LIMIT = 2**1024
"""The largest magnitude of a bound. Far beyond any real use, and well inside
the digits Python will convert to and from a string."""

_DECIMAL = re.compile(r"-?[0-9]+")

#: Which arguments each kind takes, for refusing the rest.
_TAKES: dict[Kind, frozenset[str]] = {
    "integer": frozenset({"low", "high"}),
    "float": frozenset(),
    "choice": frozenset({"items", "weights", "deck"}),
    "dice": frozenset({"dice"}),
    "deal": frozenset({"items", "low", "high", "deck"}),
}


# --- Tools -----------------------------------------------------------------


def secure_seed() -> dict[str, Any]:
    """A new seed for the seeded tools."""
    return {"seed": engine.secure_seed()}


def list_decks(deck: str | None = None) -> dict[str, Any]:
    """The built-in decks, or the one named by ``deck`` with all its items."""
    if deck is None:
        return {"decks": [_deck_summary(chosen) for chosen in decks.builtin().values()]}
    chosen = decks.get(deck)
    return {"decks": [{**_deck_summary(chosen), "items": [dict(item) for item in chosen.items]}]}


def _deck_summary(deck: decks.Deck) -> dict[str, Any]:
    sources = interpretations.sources_for(deck.id)
    return {**deck.summary(), "interpretations": [source.credit() for source in sources]}


def secure_random(
    kind: Kind,
    *,
    count: int = 1,
    low: int | str | None = None,
    high: int | str | None = None,
    items: Sequence[Any] | None = None,
    weights: Sequence[int] | None = None,
    deck: str | None = None,
    dice: str | None = None,
    interpret: bool = False,
) -> dict[str, Any]:
    """``count`` one-off values of ``kind`` from the secure source."""
    _check_kind(kind, SECURE_KINDS)
    _check_count(count)
    arguments = {
        "low": low,
        "high": high,
        "items": items,
        "weights": weights,
        "deck": deck,
        "dice": dice,
    }
    _check_arguments(kind, arguments)
    sources = _sources(deck, interpret)
    if deck is not None:
        chosen = _builtin(deck, items, low, high)
        rng = engine.secure_source()
        if kind == "deal":
            indices = engine.secure_deal(len(chosen), count)
        else:
            pick = _index_drawer(len(chosen), weights)
            indices = [pick(rng) for _ in range(count)]
        values = [chosen.value(index, lambda _name: rng) for index in indices]
        return _interpreted({"values": values}, sources)
    if kind == "deal":
        size, value_at = _deck(items, low, high)
        return {"values": [value_at(index) for index in engine.secure_deal(size, count)]}
    draw = _drawer(kind, low, high, items, weights, dice)
    rng = engine.secure_source()
    return _totalled(kind, {"values": [draw(rng) for _ in range(count)]})


def seeded_random(
    seed: str,
    kind: Kind,
    *,
    offset: int | str = 0,
    count: int = 1,
    low: int | str | None = None,
    high: int | str | None = None,
    items: Sequence[Any] | None = None,
    weights: Sequence[int] | None = None,
    deck: str | None = None,
    dice: str | None = None,
    interpret: bool = False,
) -> dict[str, Any]:
    """Positions ``offset`` onwards of the random stream of ``seed``, with replacement."""
    _check_kind(kind, STREAM_KINDS)
    _check_count(count)
    arguments = {
        "low": low,
        "high": high,
        "items": items,
        "weights": weights,
        "deck": deck,
        "dice": dice,
    }
    _check_arguments(kind, arguments)
    sources = _sources(deck, interpret)
    offset = _offset(offset)
    if deck is not None:
        chosen = _builtin(deck, items, low, high)
        pick = _index_drawer(len(chosen), weights)
        indices = engine.random_stream(seed, offset, count, pick)
        values = [
            chosen.value(index, _attributes(seed, engine.RANDOM, offset + n))
            for n, index in enumerate(indices)
        ]
    else:
        draw = _drawer(kind, low, high, items, weights, dice)
        values = engine.random_stream(seed, offset, count, draw)
    encode = _integer_encoder(offset + count)
    result = _seeded_result(seed, offset, count, values, encode)
    return _interpreted(_totalled(kind, result), sources)


def deal(
    seed: str,
    *,
    offset: int | str = 0,
    count: int = 1,
    items: Sequence[Any] | None = None,
    low: int | str | None = None,
    high: int | str | None = None,
    deck: str | None = None,
    interpret: bool = False,
) -> dict[str, Any]:
    """Positions ``offset`` onwards of the deck shuffled by ``seed``, without repeats."""
    _check_count(count)
    sources = _sources(deck, interpret)
    offset = _offset(offset)
    if deck is not None:
        chosen = _builtin(deck, items, low, high)
        size = len(chosen)
        indices = engine.deal(seed, size, offset, count)
        values = [
            chosen.value(index, _attributes(seed, engine.DECK, offset + n))
            for n, index in enumerate(indices)
        ]
    else:
        size, value_at = _deck(items, low, high)
        indices = engine.deal(seed, size, offset, count)
        values = [value_at(index) for index in indices]
    encode = _integer_encoder(size)
    result = _seeded_result(seed, offset, count, values, encode)
    result["size"] = encode(size)
    result["remaining"] = encode(size - offset - count)
    return _interpreted(result, sources)


def cast(
    seed: str, method: str, *, offset: int | str = 0, count: int = 1, interpret: bool = False
) -> dict[str, Any]:
    """Positions ``offset`` onwards of the ``method`` casts of ``seed``.

    Each position is one whole cast from its own generator, so a cast depends
    only on the seed, the method and its position, like a value of a random
    stream. The methods' streams are separate: one seed's third yarrow cast and
    third coin cast share nothing.

    With ``interpret``, the primary hexagram carries each source's judgement and
    its text for every changing line (and, when all six change in a hexagram
    whose book has a text for that, the text on all the lines together); the
    relating hexagram carries its judgement. In a geomantic chart every figure
    carries its signification.
    """
    procedure = casting.method(method)
    sources = interpretations.require(casting.SYSTEM[method]) if interpret else []
    _check_count(count, MAX_CASTS)
    offset = _offset(offset)
    purpose = f"{engine.CAST}/{method}"
    engine.seeded_source(seed, purpose, offset)  # checks the seed and offset
    values = [procedure(engine.seeded_source(seed, purpose, offset + n)) for n in range(count)]
    result = _seeded_result(seed, offset, count, values, _integer_encoder(offset + count))
    if sources:
        for value in values:
            _interpret_cast(value, sources)
        result["sources"] = {source.id: source.summary() for source in sources}
    return result


# --- Interpretations -------------------------------------------------------


def _sources(deck: str | None, interpret: bool) -> list[interpretations.Source]:
    """The sources to interpret ``deck`` by, when asked: refused for anything else."""
    if not interpret:
        return []
    if deck is None:
        raise DivinationError("interpretation-needs-deck")
    decks.get(deck)  # an unknown deck is refused as such, not as uninterpreted
    return interpretations.require(deck)


def _interpreted(
    result: dict[str, Any], sources: Sequence[interpretations.Source]
) -> dict[str, Any]:
    """``result`` with each deck value's interpretation and the sources named."""
    if sources:
        for value in result["values"]:
            value["interpretation"] = {source.id: source.entry(value["id"]) for source in sources}
        result["sources"] = {source.id: source.summary() for source in sources}
    return result


def _interpret_cast(cast: dict[str, Any], sources: Sequence[interpretations.Source]) -> None:
    if "primary" in cast:
        changing = cast["changing"]
        primary, relating = cast["primary"], cast["relating"]
        primary["interpretation"] = {}
        for source in sources:
            entry = source.entry(str(primary["number"]))
            if entry is None:
                primary["interpretation"][source.id] = None
                continue
            lines = entry["lines"]
            reading = {
                "judgement": entry["judgement"],
                "changing_lines": {str(position): lines[position - 1] for position in changing},
            }
            if len(changing) == 6 and len(lines) > 6:
                reading["all_lines"] = lines[6]
            primary["interpretation"][source.id] = reading
        if relating is not None:
            relating["interpretation"] = {
                source.id: _judgement(source.entry(str(relating["number"]))) for source in sources
            }
        return
    for key, figure in cast.items():
        for one in figure if isinstance(figure, list) else [figure]:
            if isinstance(one, dict) and "id" in one and key != "rows":
                one["interpretation"] = {source.id: source.entry(one["id"]) for source in sources}


def _judgement(entry: dict[str, Any] | None) -> dict[str, Any] | None:
    return None if entry is None else {"judgement": entry["judgement"]}


# --- Building a draw -------------------------------------------------------


def _drawer(
    kind: Kind,
    low: int | str | None,
    high: int | str | None,
    items: Sequence[Any] | None,
    weights: Sequence[int] | None,
    notation: str | None = None,
) -> Callable[[Random], Any]:
    """The draw for one position, with every argument checked before any is made."""
    if kind == "dice":
        if notation is None:
            raise DivinationError("argument-required", name="dice", kind=kind)
        return dice.parse(notation).roll
    if kind == "integer":
        lowest, highest = _range(kind, low, high)
        encode = _integer_encoder(lowest, highest)
        return lambda rng: encode(engine.integer(rng, lowest, highest))
    if kind == "float":
        return engine.unit_float
    items = _items(kind, items)
    if weights is None:
        return lambda rng: engine.choice(rng, items)
    weights = list(weights)
    if len(weights) != len(items):
        raise DivinationError("weights-mismatch", weights=len(weights), items=len(items))
    chooser = engine.weighted_chooser(weights)
    return lambda rng: items[chooser(rng)]


def _totalled(kind: Kind, result: dict[str, Any]) -> dict[str, Any]:
    """``result`` with the sum of every roll's total, when the values are rolls of dice."""
    if kind == "dice":
        result["total"] = sum(value["total"] for value in result["values"])
    return result


def _builtin(
    deck: str, items: Sequence[Any] | None, low: int | str | None, high: int | str | None
) -> decks.Deck:
    """The built-in deck named, once no other way of giving one was also used."""
    if items is not None or low is not None or high is not None:
        raise DivinationError("deck-ambiguous")
    return decks.get(deck)


def _index_drawer(size: int, weights: Sequence[int] | None) -> Callable[[Random], int]:
    """A choice of position in a deck of ``size``, with optional weights."""
    return _drawer("choice", None, None, range(size), weights)


def _attributes(seed: str, stream: str, position: int) -> Callable[[str], Random]:
    """The generator for each attribute drawn at ``position`` of ``stream``."""
    return lambda name: engine.seeded_source(seed, engine.attribute_purpose(stream, name), position)


def _deck(
    items: Sequence[Any] | None, low: int | str | None, high: int | str | None
) -> tuple[int, Callable[[int], Any]]:
    """A deck's size and the value at each index: the items, or the integers low to high."""
    if items is not None:
        if low is not None or high is not None:
            raise DivinationError("deck-ambiguous")
        items = _items("deal", items)
        return len(items), items.__getitem__
    if low is None or high is None:
        raise DivinationError("deck-missing")
    lowest, highest = _range("deal", low, high)
    encode = _integer_encoder(lowest, highest)
    return highest - lowest + 1, lambda index: encode(lowest + index)


def _range(kind: Kind, low: int | str | None, high: int | str | None) -> tuple[int, int]:
    lowest = _bound("low", low, kind)
    highest = _bound("high", high, kind)
    if lowest > highest:
        raise DivinationError("range-empty", low=lowest, high=highest)
    return lowest, highest


def _bound(name: str, value: int | str | None, kind: Kind) -> int:
    """An integer bound, given as a JSON integer or as a string of decimal digits."""
    if value is None:
        raise DivinationError("argument-required", name=name, kind=kind)
    bound = _integer(name, value)
    if abs(bound) > BOUND_LIMIT:
        raise DivinationError("bound-too-large", name=name)
    return bound


def _offset(value: int | str) -> int:
    """An offset, which the engine checks once it is an integer."""
    if isinstance(value, str):
        return _integer("offset", value)
    if isinstance(value, int) and not isinstance(value, bool):
        _refuse_unsafe("offset", value)
    return value


def _integer(name: str, value: object) -> int:
    """A JSON integer, or one written as a string of decimal digits."""
    if isinstance(value, str):
        if _DECIMAL.fullmatch(value):
            try:
                return int(value)
            except ValueError:  # past Python's limit on digits converted
                pass
        raise DivinationError("not-an-integer", name=name, value=value)
    if not isinstance(value, int) or isinstance(value, bool):
        raise DivinationError("not-an-integer", name=name, value=value)
    _refuse_unsafe(name, value)
    return value


def _refuse_unsafe(name: str, value: int) -> None:
    """Refuse a JSON integer that a client may have rounded before sending it."""
    if abs(value) > SAFE_INTEGER:
        raise DivinationError("integer-unsafe", name=name, value=value)


def _integer_encoder(*bounds: int) -> Callable[[int], int | str]:
    """How integers drawn within ``bounds`` are written: all as numbers, or all as strings."""
    if max(abs(bound) for bound in bounds) > SAFE_INTEGER:
        return str
    return int


def _items(kind: Kind, items: Sequence[Any] | None) -> list[Any]:
    if items is None:
        raise DivinationError("items-missing", kind=kind)
    if not items:
        raise DivinationError("items-empty")
    return list(items)


def _seeded_result(
    seed: str, offset: int, count: int, values: list[Any], encode: Callable[[int], int | str]
) -> dict[str, Any]:
    return {
        "values": values,
        "seed": seed,
        "offset": encode(offset),
        "next_offset": encode(offset + count),
        "algorithm": engine.ALGORITHM,
    }


# --- Checks ----------------------------------------------------------------


def _check_kind(kind: str, allowed: tuple[Kind, ...]) -> None:
    if kind not in allowed:
        raise DivinationError("kind-unknown", kind=kind, kinds=", ".join(allowed))


def _check_count(count: int, limit: int = MAX_COUNT) -> None:
    if not isinstance(count, int) or isinstance(count, bool):
        raise DivinationError("not-an-integer", name="count", value=count)
    if count < 1:
        raise DivinationError("not-positive", name="count", value=count)
    if count > limit:
        raise DivinationError("count-too-large", count=count, limit=limit)


def _check_arguments(kind: Kind, arguments: dict[str, object]) -> None:
    for name, value in arguments.items():
        if value is not None and name not in _TAKES[kind]:
            raise DivinationError("argument-not-for-kind", name=name, kind=kind)


__all__ = [
    "BOUND_LIMIT",
    "MAX_CASTS",
    "MAX_COUNT",
    "SAFE_INTEGER",
    "SECURE_KINDS",
    "STREAM_KINDS",
    "Kind",
    "StreamKind",
    "cast",
    "deal",
    "list_decks",
    "secure_random",
    "secure_seed",
    "seeded_random",
]
