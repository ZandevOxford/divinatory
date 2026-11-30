"""Traditional interpretations of built-in items, from public-domain books.

Each source is a JSON file in ``data/interpretations``, holding one book's
text for one kind of item, keyed as the item is: a built-in deck's item ids,
the hexagram numbers of the I Ching as strings, or the geomantic figure ids.
Beside the text it records where the text came from (``source``: author,
title, publisher, year, pages, the scan it was read from, why it is free to
use, and how it was transcribed) and what each field of an entry holds
(``fields``). The texts are as printed, misprints included; a source's
``transcription`` note says where anything was changed.

A source names what it ``applies_to``: deck ids, ``iching`` or ``geomancy``.
It need not cover every item; an item it leaves out gets ``None``. Foli gives no
reading of the jokers, so his source carries a ``note`` for them instead, which
its ``fields`` and ``transcription`` mark as the package's words, not the book's.

A malformed file is a bug in the package rather than a request to refuse, so
loading raises :class:`ValueError` and the suite loads every source.
"""

from __future__ import annotations

import functools
import json
from collections.abc import Mapping
from dataclasses import dataclass
from importlib import resources
from typing import Any

from .errors import DivinationError

#: What a source can apply to besides a built-in deck: the casting systems.
SYSTEMS = ("iching", "geomancy")

_SOURCE_FIELDS = {"author", "title", "publisher", "first_published", "pages", "scan",
                  "copyright", "transcription", "edition", "series"}  # fmt: skip


@dataclass(frozen=True)
class Source:
    """One book's interpretations of the items of one or more decks or systems."""

    id: str
    applies_to: tuple[str, ...]
    source: Mapping[str, str]
    fields: Mapping[str, str]
    general: str | None
    items: Mapping[str, Mapping[str, Any]]

    def credit(self) -> str:
        """The book, as a reader would cite it."""
        source = self.source
        edition = f", {source['edition']}" if "edition" in source else ""
        return (
            f"{source['author']}, {source['title']} "
            f"({source['publisher']}, {source['first_published']}{edition})"
        )

    def summary(self) -> dict[str, Any]:
        """What a result says about the source: its credit, provenance and fields."""
        summary: dict[str, Any] = {
            "credit": self.credit(),
            "source": dict(self.source),
            "fields": dict(self.fields),
        }
        if self.general is not None:
            summary["general"] = self.general
        return summary

    def entry(self, item: str) -> dict[str, Any] | None:
        """The text for ``item``, or ``None`` where the book gives none."""
        found = self.items.get(item)
        return None if found is None else _copy(found)


def _copy(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {key: _copy(inner) for key, inner in value.items()}
    if isinstance(value, list):
        return [_copy(inner) for inner in value]
    return value


@functools.cache
def builtin() -> Mapping[str, Source]:
    """Every source by id, in id order."""
    folder = resources.files(__package__).joinpath("data", "interpretations")
    loaded = [
        _parse(json.loads(entry.read_text(encoding="utf-8")), entry.name)
        for entry in folder.iterdir()
        if entry.name.endswith(".json")
    ]
    return {source.id: source for source in sorted(loaded, key=lambda source: source.id)}


def sources_for(target: str) -> list[Source]:
    """The sources that interpret ``target``, a deck id or a casting system."""
    return [source for source in builtin().values() if target in source.applies_to]


def targets() -> list[str]:
    """Everything some source interprets, in name order."""
    return sorted({target for source in builtin().values() for target in source.applies_to})


def require(target: str) -> list[Source]:
    """The sources for ``target``, or the refusal saying which things have some."""
    found = sources_for(target)
    if not found:
        raise DivinationError(
            "interpretation-unavailable", target=target, targets=", ".join(targets())
        )
    return found


def interpret(of: object, item: object = None) -> dict[str, Any]:
    """The sources for ``of`` and, given an ``item``, each one's text for it."""
    if not isinstance(of, str) or of not in targets():
        raise DivinationError("interpretation-unavailable", target=of, targets=", ".join(targets()))
    found = sources_for(of)
    result: dict[str, Any] = {
        "of": of,
        "sources": {source.id: source.summary() for source in found},
    }
    if item is not None:
        key = str(item)
        texts = {source.id: source.entry(key) for source in found}
        if all(text is None for text in texts.values()):
            raise DivinationError("interpretation-item-unknown", target=of, item=item)
        result["item"] = key
        result["interpretations"] = texts
    return result


def _parse(data: Any, filename: str) -> Source:
    def fail(problem: str) -> ValueError:
        return ValueError(f"interpretation file {filename}: {problem}")

    if not isinstance(data, dict):
        raise fail("not an object")
    unknown = set(data) - {"id", "applies_to", "source", "fields", "general", "items"}
    if unknown:
        raise fail(f"unknown fields {sorted(unknown)}")
    if f"{data.get('id')}.json" != filename:
        raise fail("id does not match the file name")
    applies_to = data.get("applies_to")
    if isinstance(applies_to, str):
        applies_to = [applies_to]
    if not isinstance(applies_to, list) or not applies_to:
        raise fail("applies_to names nothing")
    source = data.get("source")
    if not isinstance(source, dict) or set(source) - _SOURCE_FIELDS:
        raise fail("malformed source")
    for required in ("author", "title", "publisher", "first_published", "scan", "copyright",
                     "transcription"):  # fmt: skip
        if not isinstance(source.get(required), str) or not source[required]:
            raise fail(f"source has no {required}")
    fields = data.get("fields")
    items = data.get("items")
    if not isinstance(fields, dict) or not isinstance(items, dict) or not items:
        raise fail("no fields or no items")
    for key, entry in items.items():
        if not isinstance(entry, dict) or not entry or set(entry) - set(fields):
            raise fail(f"item {key!r} has fields the file does not describe")
    general = data.get("general")
    if general is not None and not isinstance(general, str):
        raise fail("general is not text")
    return Source(
        id=data["id"],
        applies_to=tuple(applies_to),
        source=source,
        fields=fields,
        general=general,
        items=items,
    )


__all__ = ["SYSTEMS", "Source", "builtin", "interpret", "require", "sources_for", "targets"]
