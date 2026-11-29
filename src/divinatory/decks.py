"""The built-in decks: data files in the package, loaded and checked once.

Each deck is a JSON file in ``data/decks``: an ``id``, a ``name``, a
``description``, its ``items`` and optionally ``attributes``. An item is an
object with at least a unique ``id`` and a ``name``; a draw returns it with its
fields as given, so the order of ``items`` is part of the seeded contract: a
deal of a deck is a permutation of item positions, as for a caller's own list.

An *attribute* is something drawn alongside each item, such as a tarot card's
orientation. It has ``values`` and integer ``weights``, and may list item ids
in ``except`` that it does not apply to, whose value is then ``null``: a rune
that looks the same turned over cannot come out reversed. Each attribute is
drawn from a generator of its own, given by the caller per position, so adding
or reading one never moves the items drawn.

A malformed file is a bug in the package rather than a request to refuse, so
loading raises :class:`ValueError` and the suite loads every deck.
"""

from __future__ import annotations

import functools
import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from importlib import resources
from random import Random
from typing import Any

from . import engine
from .errors import DivinationError

_NAME = re.compile(r"[a-z][a-z0-9_]*")


@dataclass(frozen=True)
class Attribute:
    """A value drawn with each item: ``values`` chosen by ``weights``."""

    name: str
    values: tuple[str, ...]
    weights: tuple[int, ...]
    excluded: frozenset[str]

    def draw(self, rng: Random) -> str:
        return self.values[engine.weighted_index(rng, self.weights)]

    def summary(self) -> dict[str, Any]:
        summary: dict[str, Any] = {"name": self.name, "values": list(self.values)}
        if self.excluded:
            summary["except"] = sorted(self.excluded)
        return summary


@dataclass(frozen=True)
class Deck:
    """A built-in deck: its items in order, and the attributes drawn with each."""

    id: str
    name: str
    description: str
    items: tuple[Mapping[str, Any], ...]
    attributes: tuple[Attribute, ...]

    def __len__(self) -> int:
        return len(self.items)

    def value(self, index: int, source: Callable[[str], Random]) -> dict[str, Any]:
        """The item at ``index`` with its attributes, each drawn from ``source(name)``.

        ``source`` is called only for the attributes that apply, and each call
        must give a generator of its own for this position.
        """
        item = self.items[index]
        value = dict(item)
        for attribute in self.attributes:
            if item["id"] in attribute.excluded:
                value[attribute.name] = None
            else:
                value[attribute.name] = attribute.draw(source(attribute.name))
        return value

    def summary(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "size": len(self.items),
            "attributes": [attribute.summary() for attribute in self.attributes],
        }


@functools.cache
def builtin() -> Mapping[str, Deck]:
    """Every built-in deck by id, in id order."""
    folder = resources.files(__package__).joinpath("data", "decks")
    loaded = [
        _parse(json.loads(entry.read_text(encoding="utf-8")), entry.name)
        for entry in folder.iterdir()
        if entry.name.endswith(".json")
    ]
    decks = {deck.id: deck for deck in sorted(loaded, key=lambda deck: deck.id)}
    if len(decks) != len(loaded):
        raise ValueError("two deck files share an id")
    return decks


def get(name: object) -> Deck:
    """The built-in deck called ``name``, or the refusal naming those there are."""
    decks = builtin()
    if not isinstance(name, str) or name not in decks:
        raise DivinationError("deck-unknown", deck=name, decks=", ".join(decks))
    return decks[name]


def _parse(data: Any, filename: str) -> Deck:
    def fail(problem: str) -> ValueError:
        return ValueError(f"deck file {filename}: {problem}")

    if not isinstance(data, dict):
        raise fail("not an object")
    unknown = set(data) - {"id", "name", "description", "items", "attributes"}
    if unknown:
        raise fail(f"unknown fields {sorted(unknown)}")
    if f"{data.get('id')}.json" != filename:
        raise fail("id does not match the file name")
    items = data.get("items")
    if not isinstance(items, list) or not items:
        raise fail("no items")
    ids = []
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            raise fail(f"item without a string id: {item!r}")
        if not isinstance(item.get("name"), str):
            raise fail(f"item {item['id']!r} has no name")
        ids.append(item["id"])
    if len(set(ids)) != len(ids):
        raise fail("item ids repeat")
    attributes = tuple(_attribute(entry, items, fail) for entry in data.get("attributes", []))
    if len({attribute.name for attribute in attributes}) != len(attributes):
        raise fail("attribute names repeat")
    return Deck(
        id=data["id"],
        name=data["name"],
        description=data["description"],
        items=tuple(items),
        attributes=attributes,
    )


def _attribute(entry: Any, items: list[dict[str, Any]], fail) -> Attribute:
    if not isinstance(entry, dict) or set(entry) - {"name", "values", "weights", "except"}:
        raise fail(f"malformed attribute {entry!r}")
    name = entry.get("name")
    if not isinstance(name, str) or not _NAME.fullmatch(name):
        raise fail(f"attribute name {name!r} is not a lower-case identifier")
    if any(name in item for item in items):
        raise fail(f"attribute {name!r} is also an item field")
    values, weights = entry.get("values"), entry.get("weights")
    if not isinstance(values, list) or not isinstance(weights, list) or len(values) != len(weights):
        raise fail(f"attribute {name!r} needs one weight per value")
    try:
        engine.check_weights(weights)
    except DivinationError as exc:
        raise fail(f"attribute {name!r} has unusable weights") from exc
    excluded = frozenset(entry.get("except", []))
    if excluded - {item["id"] for item in items}:
        raise fail(f"attribute {name!r} excepts items not in the deck")
    return Attribute(name, tuple(values), tuple(weights), excluded)


__all__ = ["Attribute", "Deck", "builtin", "get"]
