"""The sentence for every error and refusal code.

Kept apart from the code that raises, so that the layers below the command line
carry facts and never compose prose; ``tests/test_messages.py`` checks that
every code raised has a sentence here.
"""

from __future__ import annotations

from .errors import DivinationError, Refusal

MESSAGES: dict[str, str] = {
    "config-not-json": "{path} is not valid JSON ({reason}), so it was left alone",
    "config-not-an-object": "{path} does not hold a JSON object, so it was left alone",
    "config-not-toml": "{path} is not valid TOML ({reason}), so it was left alone",
    "config-field-not-an-object": "{field!r} in {path} is not an object, so it was left alone",
    "config-field-not-a-table": "{field!r} in {path} is not a table, so it was left alone",
    "config-server-not-an-object": (
        "the {server!r} server in {path} is not an object, so it was left alone"
    ),
    "config-server-not-a-table": (
        "the {server!r} server in {path} is not a table, so it was left alone"
    ),
    "entry-unknown-field": (
        "the server entry in {path} has a field {field!r} that divinatory did not write"
    ),
    "entry-unknown-argument": (
        "the server entry in {path} has an argument {argument!r} that divinatory did not write"
    ),
    "entry-args-unreadable": "the server entry in {path} has 'args' that is not a list of strings",
    "codex-table-extra-key": (
        "the {server!r} table in {path} holds {key!r}, which divinatory did not write"
    ),
    "desktop-not-found": (
        "there is no Claude Desktop folder at {folder}, so nothing was written: install "
        "and start the app first, or give the file with --config"
    ),
    "seed-not-a-string": "a seed must be a string, not {kind}",
    "not-an-integer": "{name} must be an integer, not {value!r}",
    "integer-unsafe": (
        "{name} is {value}, beyond 2^53, where a JSON number may already have been "
        "rounded on the way: give it as a string of decimal digits"
    ),
    "negative": "{name} must not be negative, but is {value}",
    "not-positive": "{name} must be at least 1, but is {value}",
    "range-empty": "the range from {low} to {high} is empty: low must not exceed high",
    "items-empty": "there are no items to choose from",
    "weights-empty": "there are no weights to choose by",
    "weight-invalid": "weight {position} must be a non-negative integer, not {weight!r}",
    "weights-all-zero": "every weight is zero, so nothing can be chosen",
    "deck-exhausted": (
        "a deck of {size} cannot deal {count} from position {offset}: each seed deals the "
        "deck once, so take a new seed to deal again"
    ),
    "deal-exceeds-deck": "a deck of {size} cannot deal {count} items without repeating one",
    "deck-too-large": "a seeded deck may hold at most 2^512 items",
    "bound-too-large": "{name} must be no larger than 2^1024 either way",
    "deck-ambiguous": ("give the deck one way: as items, as low and high, or as a built-in deck"),
    "deck-missing": "give the deck as items, as both low and high, or as a built-in deck",
    "deck-unknown": "there is no built-in deck {deck!r}: the decks are {decks}",
    "method-unknown": "there is no casting method {method!r}: the methods are {methods}",
    "items-missing": "kind {kind!r} needs items, or a built-in deck to draw from",
    "weights-mismatch": "there are {weights} weights for {items} items: give one weight per item",
    "argument-required": "{name} is required when kind is {kind!r}",
    "argument-not-for-kind": "{name} does not apply when kind is {kind!r}",
    "kind-unknown": "there is no kind {kind!r} here: the kinds are {kinds}",
    "count-too-large": "count may be at most {limit}, but is {count}",
    "interpretation-needs-deck": (
        "interpret needs a built-in deck: there are no interpretations of a caller's own "
        "items or of numbers"
    ),
    "interpretation-unavailable": (
        "there are no interpretations of {target!r}: the decks and systems with some are {targets}"
    ),
    "dice-invalid": (
        "{notation!r} is not dice notation at character {position}: give terms such as "
        "3d6, d20, d% or 10, joined by + or -"
    ),
    "dice-zero": "{notation!r} has a term with no dice or no sides",
    "dice-none": "{notation!r} has no dice to roll: give at least one term such as d6",
    "dice-too-large": (
        "{what} may be at most {limit} in dice notation, but {notation!r} has {value}"
    ),
    "interpretation-item-unknown": "no interpretation of {target!r} has an item {item!r}",
}


def render(problem: DivinationError | Refusal) -> str:
    """The sentence for ``problem``, with its details filled in."""
    return MESSAGES[problem.code].format(**problem.details)


__all__ = ["MESSAGES", "render"]
