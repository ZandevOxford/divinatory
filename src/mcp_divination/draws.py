"""The requests the tools answer, checked and drawn, with JSON-ready results.

Between the MCP server and :mod:`mcp_divination.engine`, with no MCP in it, so
that what a tool does can be tested without a server. The server's job is only
to declare the arguments and render a :class:`DivinationError` as a sentence.

A request names a *kind* of draw and the arguments that kind takes:

* ``integer``: ``low`` and ``high``, both included.
* ``float``: nothing; a float in ``[0, 1)``.
* ``choice``: ``items``, and optionally integer ``weights``, one per item.
* ``deal``: a deck, either ``items`` or the integers ``low`` to ``high``, dealt
  without repeats. Seeded deals are their own tool, so this kind is only for
  the secure source.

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

from . import engine
from .errors import DivinationError

Kind = Literal["integer", "float", "choice", "deal"]
StreamKind = Literal["integer", "float", "choice"]

#: The kinds a random stream draws; a seeded deal is the ``deal`` tool instead.
STREAM_KINDS: tuple[Kind, ...] = ("integer", "float", "choice")
SECURE_KINDS: tuple[Kind, ...] = (*STREAM_KINDS, "deal")

MAX_COUNT = 1000
"""The most values one call returns: a result lands in a context window."""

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
    "choice": frozenset({"items", "weights"}),
    "deal": frozenset({"items", "low", "high"}),
}


# --- Tools -----------------------------------------------------------------


def secure_seed() -> dict[str, Any]:
    """A new seed for the seeded tools."""
    return {"seed": engine.secure_seed()}


def secure_random(
    kind: Kind,
    *,
    count: int = 1,
    low: int | str | None = None,
    high: int | str | None = None,
    items: Sequence[Any] | None = None,
    weights: Sequence[int] | None = None,
) -> dict[str, Any]:
    """``count`` one-off values of ``kind`` from the secure source."""
    _check_kind(kind, SECURE_KINDS)
    _check_count(count)
    arguments = {"low": low, "high": high, "items": items, "weights": weights}
    _check_arguments(kind, arguments)
    if kind == "deal":
        size, value_at = _deck(items, low, high)
        return {"values": [value_at(index) for index in engine.secure_deal(size, count)]}
    draw = _drawer(kind, low, high, items, weights)
    rng = engine.secure_source()
    return {"values": [draw(rng) for _ in range(count)]}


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
) -> dict[str, Any]:
    """Positions ``offset`` onwards of the random stream of ``seed``, with replacement."""
    _check_kind(kind, STREAM_KINDS)
    _check_count(count)
    arguments = {"low": low, "high": high, "items": items, "weights": weights}
    _check_arguments(kind, arguments)
    offset = _offset(offset)
    draw = _drawer(kind, low, high, items, weights)
    values = engine.random_stream(seed, offset, count, draw)
    return _seeded_result(seed, offset, count, values, _integer_encoder(offset + count))


def deal(
    seed: str,
    *,
    offset: int | str = 0,
    count: int = 1,
    items: Sequence[Any] | None = None,
    low: int | str | None = None,
    high: int | str | None = None,
) -> dict[str, Any]:
    """Positions ``offset`` onwards of the deck shuffled by ``seed``, without repeats."""
    _check_count(count)
    offset = _offset(offset)
    size, value_at = _deck(items, low, high)
    indices = engine.deal(seed, size, offset, count)
    encode = _integer_encoder(size)
    result = _seeded_result(seed, offset, count, [value_at(index) for index in indices], encode)
    result["size"] = encode(size)
    result["remaining"] = encode(size - offset - count)
    return result


# --- Building a draw -------------------------------------------------------


def _drawer(
    kind: Kind,
    low: int | str | None,
    high: int | str | None,
    items: Sequence[Any] | None,
    weights: Sequence[int] | None,
) -> Callable[[Random], Any]:
    """The draw for one position, with every argument checked before any is made."""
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
        raise DivinationError("argument-required", name="items", kind=kind)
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


def _check_count(count: int) -> None:
    if not isinstance(count, int) or isinstance(count, bool):
        raise DivinationError("not-an-integer", name="count", value=count)
    if count < 1:
        raise DivinationError("not-positive", name="count", value=count)
    if count > MAX_COUNT:
        raise DivinationError("count-too-large", count=count, limit=MAX_COUNT)


def _check_arguments(kind: Kind, arguments: dict[str, object]) -> None:
    for name, value in arguments.items():
        if value is not None and name not in _TAKES[kind]:
            raise DivinationError("argument-not-for-kind", name=name, kind=kind)


__all__ = [
    "BOUND_LIMIT",
    "MAX_COUNT",
    "SAFE_INTEGER",
    "SECURE_KINDS",
    "STREAM_KINDS",
    "Kind",
    "StreamKind",
    "deal",
    "secure_random",
    "secure_seed",
    "seeded_random",
]
