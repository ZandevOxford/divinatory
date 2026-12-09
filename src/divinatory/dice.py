"""Dice notation, such as ``3d6+10``: read once, then rolled from any generator.

Notation is a sum of *terms*, each ``NdM`` (``N`` dice of ``M`` sides, ``N``
defaulting to 1) or a whole number, joined by ``+`` or ``-``; the first may
carry a sign too. ``d%`` is a die of 100 sides, as in ``3d%``. A term is
written without spaces inside it, but spaces may surround the signs, so
``2d6 + 1d8 - 1`` reads, while ``3 d6`` and ``1 0`` do not. ``D`` is refused:
it is not standard.

Limits keep every total exact as a JSON number: at most :data:`MAX_DICE` dice
in one roll, and sides and numbers of at most :data:`MAX_SIDES`. Notation with
no dice at all is refused, since it would roll nothing.

A roll draws each die with :func:`divinatory.engine.integer` in the order the
terms are written, all from the one generator given, so ``1d6`` rolled at a
stream position gives what ``integer`` from 1 to 6 would there. That order is
part of the seeded contract.

How the dice of one roll are drawn: a seeded roll is one position of the
stream, and :func:`divinatory.engine.seeded_source` gives that position a
generator of its own. The first die is the first draw from it, and each die
after takes the next draws from the same generator, so the dice of one roll
never use the stream's later positions. Rolling ``5d6`` at offset 3 therefore
leaves offsets 4 onwards exactly as they were, and its second die has nothing
to do with the first die at offset 4: the two come from generators seeded
from different hashes. Two things follow from sharing one generator:

* At one seed and offset, rolls share their opening dice: ``2d6`` is the first
  two dice of ``3d6``, and dice of different sides are made from the same
  bits. Give each roll meant to be independent its own position or seed.
* How many draws a die uses varies, since
  :func:`divinatory.engine.below` rejects some draws and retries, and a
  one-sided die uses none. Each die starts where the one before it stopped, so
  changing an earlier term changes every die after it.

The secure source has no positions: every die is a fresh draw from the
operating system.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from random import Random
from typing import Any

from . import engine
from .errors import DivinationError

MAX_DICE = 1000
"""The most dice one roll may throw; each is listed in the result."""

MAX_SIDES = 10**6
"""The most sides a die may have, and the largest number a term may be."""

_TERM = re.compile(r"\s*([+-]?)\s*(?:([0-9]*)d([0-9]+|%)|([0-9]+))\s*")


@dataclass(frozen=True)
class Term:
    """``count`` dice of ``sides`` each, added (``sign`` 1) or taken away (-1)."""

    sign: int
    count: int
    sides: int
    percentile: bool

    @property
    def text(self) -> str:
        return f"{self.count}d{'%' if self.percentile else self.sides}"

    def roll(self, rng: Random) -> dict[str, Any]:
        rolls = [engine.integer(rng, 1, self.sides) for _ in range(self.count)]
        return {
            "term": self.text,
            "sign": self.sign,
            "sides": self.sides,
            "rolls": rolls,
            "subtotal": self.sign * sum(rolls),
        }


@dataclass(frozen=True)
class Dice:
    """Notation once read: its dice terms in order, and the sum of its numbers."""

    notation: str
    terms: tuple[Term, ...]
    modifier: int

    def roll(self, rng: Random) -> dict[str, Any]:
        """One roll: every die, each term's subtotal, the modifier and the total."""
        terms = [term.roll(rng) for term in self.terms]
        return {
            "notation": self.notation,
            "terms": terms,
            "modifier": self.modifier,
            "total": sum(term["subtotal"] for term in terms) + self.modifier,
        }


def parse(notation: object) -> Dice:
    """Read ``notation``, refusing anything that is not dice notation within the limits."""
    if not isinstance(notation, str):
        raise DivinationError("dice-invalid", notation=notation, position=1)
    terms: list[Term] = []
    modifier = 0
    written: list[str] = []
    position = 0
    while position < len(notation) or not written:
        match = _TERM.match(notation, position)
        signed = match is not None and (match.group(1) or not written)
        if not signed:
            raise DivinationError("dice-invalid", notation=notation, position=position + 1)
        sign_text, count_text, sides_text, number_text = match.groups()
        sign = -1 if sign_text == "-" else 1
        if number_text is not None:
            number = _number(notation, "a number", number_text)
            modifier += sign * number
            written.append(f"{sign_text}{number}")
        else:
            count = _number(notation, "dice in one roll", count_text or "1", MAX_DICE)
            sides = 100 if sides_text == "%" else _number(notation, "a die's sides", sides_text)
            if count == 0 or sides == 0:
                raise DivinationError("dice-zero", notation=notation)
            term = Term(sign, count, sides, sides_text == "%")
            terms.append(term)
            written.append(f"{sign_text}{term.text}")
        position = match.end()
    if not terms:
        raise DivinationError("dice-none", notation=notation)
    dice = sum(term.count for term in terms)
    if dice > MAX_DICE:
        raise DivinationError(
            "dice-too-large",
            what="dice in one roll",
            limit=MAX_DICE,
            notation=notation,
            value=str(dice),
        )
    canonical = "".join(written)
    return Dice(canonical[1:] if canonical.startswith("+") else canonical, tuple(terms), modifier)


def _number(notation: str, what: str, digits: str, limit: int = MAX_SIDES) -> int:
    """``digits`` as an integer of at most ``limit``.

    The length is checked before converting, so a run of thousands of digits
    is refused as too large rather than reaching Python's limit on conversion.
    """
    significant = digits.lstrip("0") or "0"
    if len(significant) > len(str(limit)) or int(significant) > limit:
        shown = (
            significant if len(significant) <= 20 else f"a number {len(significant)} digits long"
        )
        raise DivinationError(
            "dice-too-large", what=what, limit=limit, notation=notation, value=shown
        )
    return int(significant)


__all__ = ["MAX_DICE", "MAX_SIDES", "Dice", "Term", "parse"]
