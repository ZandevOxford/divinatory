"""Casting procedures: I Ching by yarrow stalks or coins, and geomancy.

These are procedures rather than draws: each simulates what a diviner does
by hand, step by step, and reports every step along with the outcome, so a
reader can follow the working as well as the answer. A cast takes one
generator and draws from it in a fixed order, so the same generator state
always gives the same cast, working and all.

**I Ching.** Each method builds six lines, bottom first, each one of:

* 6, old yin: yin, changing to yang;
* 7, young yang;
* 8, young yin;
* 9, old yang: yang, changing to yin.

The lines make the *primary* hexagram. Flipping the changing lines gives the
*relating* hexagram, or none if no line changes. Hexagrams are numbered in the
King Wen sequence. Each is named in Chinese characters, with its pinyin, James
Legge's romanisation from *The Yî King* (1882; his italic letters in markdown
``*...*`` and his black-letter Z as ``ℨ``), and a literal English rendering of
this package's own. Trigrams have the characters, pinyin and English.

* **Yarrow stalks** follows Zhu Xi's procedure. Of 50 stalks, one is set aside
  and 49 used. Each line takes three *changes*, and each change:

  1. divides the stalks into a left and a right heap;
  2. hangs one stalk from the right heap between the fingers;
  3. counts each heap off by fours, keeping the remainder of each (1 to 4,
     where an exact count leaves 4);
  4. sets the hung stalk and both remainders aside.

  The stalks left after the third change number 24, 28, 32 or 36, and a
  quarter of that is the line. Each stalk falls into the left or the right heap
  independently with even odds, which is the even-handed central split a hand
  makes, and gives the classical odds of 1, 5, 7 and 3 in 16 for 6, 7, 8 and 9
  to within 2 parts in 100,000. A uniform choice of split point would not: it
  makes a 6 rarer by a sixth. A split leaving the left heap empty, or the right
  heap fewer than two stalks (one to hang and one to count), is made again.
* **Three coins**: heads count 3 and tails 2, and the three are summed. Exactly
  1, 3, 3 and 1 in 8 for 6, 7, 8 and 9.

**Geomancy.** Sixteen rows of marks are struck, each of :data:`MARKS_LOW` to
:data:`MARKS_HIGH` marks, every count equally likely, so odd and even are even
odds. An odd row is one point and an even row two. Rows 1 to 4 are the First
Mother's head, neck, body and feet, rows 5 to 8 the Second's, and so on. Then
the rest of the shield chart follows by rule:

* each Daughter takes one rank of the Mothers: the First Daughter is the four
  Mothers' heads, the Second their necks, and so on;
* each Niece adds a pair of figures, row by row, an odd total being one point
  and an even total two: First Mothers 1 and 2, Second Mothers 3 and 4, Third
  Daughters 1 and 2, Fourth Daughters 3 and 4;
* the Right Witness adds Nieces 1 and 2, the Left Witness Nieces 3 and 4;
* the Judge adds the Witnesses, and the Reconciler adds the Judge and the
  First Mother.

The data, the hexagrams and the geomantic figures, are package files read
once. Their contents and every count and order here are part of the seeded
contract, pinned by known-output tests.
"""

from __future__ import annotations

import functools
import json
from collections.abc import Callable, Mapping
from importlib import resources
from random import Random
from typing import Any

from . import engine
from .errors import DivinationError

YARROW_STALKS = 49
"""The stalks used: fifty, less the one set aside before the cast begins."""

MARKS_LOW = 10
MARKS_HIGH = 25
"""The range of marks struck in a geomantic row: sixteen counts, half of them odd."""

_HEADS, _TAILS = 3, 2


# --- I Ching ---------------------------------------------------------------


def _remainder(stalks: int) -> int:
    """What is left counting ``stalks`` off by fours, an exact count leaving four."""
    return (stalks - 1) % 4 + 1


def _yarrow_change(rng: Random, stalks: int) -> dict[str, int]:
    """One change: divide, hang one, count both heaps off by fours, set aside."""
    while True:
        left = rng.getrandbits(stalks).bit_count()
        if 1 <= left <= stalks - 2:
            break
    right = stalks - left
    left_remainder = _remainder(left)
    right_remainder = _remainder(right - 1)
    set_aside = 1 + left_remainder + right_remainder
    return {
        "stalks": stalks,
        "left": left,
        "right": right,
        "left_remainder": left_remainder,
        "right_remainder": right_remainder,
        "set_aside": set_aside,
    }


def _yarrow_line(rng: Random) -> tuple[int, dict[str, Any]]:
    stalks = YARROW_STALKS
    changes = []
    for _ in range(3):
        change = _yarrow_change(rng, stalks)
        changes.append(change)
        stalks -= change["set_aside"]
    return stalks // 4, {"changes": changes, "remaining": stalks}


def _coin_line(rng: Random) -> tuple[int, dict[str, Any]]:
    faces = ["heads" if engine.below(rng, 2) == 0 else "tails" for _ in range(3)]
    value = sum(_HEADS if face == "heads" else _TAILS for face in faces)
    return value, {"coins": faces}


def _iching(line: Callable[[Random], tuple[int, dict[str, Any]]], name: str):
    def cast(rng: Random) -> dict[str, Any]:
        lines = []
        for position in range(1, 7):
            value, working = line(rng)
            lines.append(
                {
                    "position": position,
                    "value": value,
                    "yang": value in (7, 9),
                    "changing": value in (6, 9),
                    **working,
                }
            )
        primary = "".join("1" if entry["yang"] else "0" for entry in lines)
        relating = "".join(str(int(entry["yang"]) ^ int(entry["changing"])) for entry in lines)
        changing = [entry["position"] for entry in lines if entry["changing"]]
        return {
            "method": name,
            "lines": lines,
            "changing": changing,
            "primary": _hexagram(primary),
            "relating": _hexagram(relating) if changing else None,
        }

    return cast


@functools.cache
def _iching_data() -> Mapping[str, Any]:
    data = _load("iching.json")
    trigrams = {
        trigram["id"]: {key: trigram[key] for key in ("id", "name", "pinyin", "english", "glyph")}
        for trigram in data["trigrams"]
    }
    return {
        hexagram["lines"]: {
            "number": hexagram["number"],
            "name": hexagram["name"],
            "pinyin": hexagram["pinyin"],
            "legge": hexagram["legge"],
            "english": hexagram["english"],
            "glyph": hexagram["glyph"],
            "lower": trigrams[hexagram["lower"]],
            "upper": trigrams[hexagram["upper"]],
        }
        for hexagram in data["hexagrams"]
    }


def _hexagram(lines: str) -> dict[str, Any]:
    """The hexagram with ``lines``, bottom first, ``1`` for yang."""
    found = _iching_data()[lines]
    return {**found, "lower": dict(found["lower"]), "upper": dict(found["upper"])}


def hexagrams() -> list[dict[str, Any]]:
    """All 64 hexagrams in King Wen order, with their lines bottom first."""
    return sorted(
        ({**_hexagram(lines), "lines": lines} for lines in _iching_data()),
        key=lambda hexagram: hexagram["number"],
    )


# --- Geomancy --------------------------------------------------------------


@functools.cache
def _figures() -> Mapping[tuple[int, ...], Mapping[str, Any]]:
    return {tuple(figure["points"]): figure for figure in _load("geomancy.json")["figures"]}


def _figure(points: tuple[int, ...]) -> dict[str, Any]:
    found = _figures()[points]
    return {**found, "points": list(found["points"])}


def figures() -> list[dict[str, Any]]:
    """The sixteen geomantic figures, with their points head to feet."""
    return [_figure(points) for points in _figures()]


def _add(first: tuple[int, ...], second: tuple[int, ...]) -> tuple[int, ...]:
    """Two figures added row by row: an odd total is one point, an even one two."""
    return tuple(1 if (a + b) % 2 else 2 for a, b in zip(first, second, strict=True))


def _geomancy(rng: Random) -> dict[str, Any]:
    marks = [engine.integer(rng, MARKS_LOW, MARKS_HIGH) for _ in range(16)]
    points = [1 if count % 2 else 2 for count in marks]
    mothers = [tuple(points[4 * n : 4 * n + 4]) for n in range(4)]
    daughters = [tuple(mother[rank] for mother in mothers) for rank in range(4)]
    nieces = [
        _add(mothers[0], mothers[1]),
        _add(mothers[2], mothers[3]),
        _add(daughters[0], daughters[1]),
        _add(daughters[2], daughters[3]),
    ]
    right = _add(nieces[0], nieces[1])
    left = _add(nieces[2], nieces[3])
    judge = _add(right, left)
    return {
        "method": "geomancy",
        "rows": [
            {"row": n + 1, "marks": count, "points": point}
            for n, (count, point) in enumerate(zip(marks, points, strict=True))
        ],
        "mothers": [_figure(figure) for figure in mothers],
        "daughters": [_figure(figure) for figure in daughters],
        "nieces": [_figure(figure) for figure in nieces],
        "right_witness": _figure(right),
        "left_witness": _figure(left),
        "judge": _figure(judge),
        "reconciler": _figure(_add(judge, mothers[0])),
    }


# --- Methods ---------------------------------------------------------------

METHODS: dict[str, Callable[[Random], dict[str, Any]]] = {
    "iching-yarrow": _iching(_yarrow_line, "iching-yarrow"),
    "iching-coins": _iching(_coin_line, "iching-coins"),
    "geomancy": _geomancy,
}
"""Each casting method by name, as a cast from one generator."""

SYSTEM: dict[str, str] = {
    "iching-yarrow": "iching",
    "iching-coins": "iching",
    "geomancy": "geomancy",
}
"""The divination system each method casts in, as interpretations are keyed."""


def method(name: object) -> Callable[[Random], dict[str, Any]]:
    """The casting method called ``name``, or the refusal naming those there are."""
    if not isinstance(name, str) or name not in METHODS:
        raise DivinationError("method-unknown", method=name, methods=", ".join(METHODS))
    return METHODS[name]


def _load(filename: str) -> Any:
    entry = resources.files(__package__).joinpath("data", filename)
    return json.loads(entry.read_text(encoding="utf-8"))


__all__ = [
    "MARKS_HIGH",
    "MARKS_LOW",
    "METHODS",
    "SYSTEM",
    "YARROW_STALKS",
    "figures",
    "hexagrams",
    "method",
]
