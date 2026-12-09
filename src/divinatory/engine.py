"""The entropy engine: secure and seeded sources, and the draws made from them.

Two sources:

* **Secure**: :func:`secure_seed` and :func:`secure_source`, from the operating
  system. Never seeded, never repeatable.
* **Seeded**: :func:`seeded_source` gives a fresh generator for one *position*
  of one stream, derived from ``(seed, purpose, offset)``. Any position costs
  the same and needs nothing from earlier calls, so a stream can be continued
  across separate requests without keeping state anywhere.

Repeatability across Python versions: CPython guarantees only that a generator
seeded from ``str`` or ``bytes`` (seed version 2) produces the same
``getrandbits`` output. ``randrange``, ``choice``, ``shuffle`` and ``sample``
have changed between versions, so every draw here is built on ``getrandbits``
alone: our own rejection sampling, Fisher-Yates shuffle, weighted choice and
float. The output of all of it for a given seed is the :data:`ALGORITHM`
contract, pinned by known-output tests; changing any of it, including
:data:`SHUFFLE_LIMIT` or :data:`FEISTEL_ROUNDS`, means a new version.

Every draw function takes a :class:`random.Random`, and
:class:`random.SystemRandom` is one, so the secure source uses the same code.
"""

from __future__ import annotations

import bisect
import hashlib
import itertools
import json
import random
import secrets
from collections.abc import Callable, Iterator, Sequence

from .errors import DivinationError

ALGORITHM = "v1"
"""The version of every seeded result. Reported with results so that a later
change to any draw is deliberate and visible rather than silent."""

SHUFFLE_LIMIT = 1000
"""Decks of at most this many items are dealt from a full Fisher-Yates shuffle;
larger ones from a keyed permutation, which costs the same at any position."""

FEISTEL_ROUNDS = 8
"""Rounds of the keyed permutation. Four already make a Feistel network with a
pseudo-random round function a pseudo-random permutation; eight is margin."""

MAX_KEYED_DECK = 2**512
"""The largest deck a seeded deal can deal. The keyed permutation's round
function is one SHA-256 digest, so each half of its width can be at most 256
bits; a wider deck would be mixed only in part, or not at all."""

SEED_BITS = 128

# Purposes: separate streams drawn from one seed, which must not share values.
RANDOM = "random"
DECK = "deck"
FEISTEL = "feistel"
CAST = "cast"


def attribute_purpose(stream: str, name: str) -> str:
    """The purpose of attribute ``name`` drawn alongside the ``stream`` stream.

    Its own stream, so that drawing an attribute never moves the items it is
    drawn with, and one per stream, so that a deal and a random stream of one
    seed do not share orientations position for position.
    """
    return f"{stream}/{name}"


# --- Sources ---------------------------------------------------------------


def secure_seed() -> str:
    """A new 128-bit seed from the secure source, as 32 hex digits.

    A string rather than a number because JSON numbers above 2**53 lose
    precision in some clients.
    """
    return secrets.token_hex(SEED_BITS // 8)


def secure_source() -> random.Random:
    """A generator drawing from the operating system's secure source."""
    return random.SystemRandom()


def _position_key(seed: str, purpose: str, index: int) -> bytes:
    """The unambiguous encoding of one position of one stream.

    JSON of a fixed-shape array, so that no two different positions encode
    alike: plain concatenation would give ``"1" + "23" == "12" + "3"``.
    """
    if not isinstance(seed, str):
        raise DivinationError("seed-not-a-string", kind=type(seed).__name__)
    return json.dumps(
        [ALGORITHM, seed, purpose, index], ensure_ascii=True, separators=(",", ":")
    ).encode("ascii")


def seeded_source(seed: str, purpose: str, offset: int) -> random.Random:
    """A fresh generator for position ``offset`` of the ``purpose`` stream of ``seed``.

    Seeded with ``bytes``, which takes seed version 2 (SHA-512 of the value),
    the form CPython keeps stable across versions.
    """
    _check_index("offset", offset)
    return random.Random(_position_key(seed, purpose, offset))


# --- Draws -----------------------------------------------------------------


def below(rng: random.Random, n: int) -> int:
    """A uniform integer in ``[0, n)``, by rejection sampling on ``getrandbits``.

    Takes ``k = bit_length(n - 1)`` bits, the fewest that can hold every value
    below ``n``, which gives a uniform value in ``[0, 2**k)``. If it is below
    ``n`` it is the result; if not, it is thrown away and ``k`` new bits are
    drawn, until one is. Each value below ``n`` is equally likely on every
    attempt, so the accepted value is exactly uniform. Reducing a draw modulo
    ``n`` would not be: unless ``n`` divides ``2**k``, the low values would
    come up more often.

    ``k`` is the fewest bits needed, so ``2**(k - 1) < n``, more than half of
    the ``2**k`` values are accepted, and fewer than two draws are needed on
    average. For a d6, ``n`` is 6 and ``k`` is 3: draws of 6 and 7 are
    rejected, so three in four draws are kept. When ``n`` is a power of two
    nothing is rejected, and when ``n`` is 1 there is nothing to choose, so no
    bits are drawn at all.

    The number of draws a value takes therefore depends on what the generator
    gives, and anything drawn next from the same generator starts after the
    rejected draws. Such a draw is repeatable for a seed, because the
    rejections are too.
    """
    _check_positive("n", n)
    if n == 1:
        return 0
    bits = (n - 1).bit_length()
    while True:
        value = rng.getrandbits(bits)
        if value < n:
            return value


def integer(rng: random.Random, low: int, high: int) -> int:
    """A uniform integer in ``[low, high]``, both ends included."""
    _check_int("low", low)
    _check_int("high", high)
    if low > high:
        raise DivinationError("range-empty", low=low, high=high)
    return low + below(rng, high - low + 1)


def unit_float(rng: random.Random) -> float:
    """A uniform float in ``[0, 1)`` with 53 random bits, every one representable."""
    return rng.getrandbits(53) / (1 << 53)


def weighted_index(rng: random.Random, weights: Sequence[int]) -> int:
    """An index into ``weights``, chosen with probability proportional to its weight.

    Integer weights only, so that the choice is exact and does not drift with
    floating-point rounding. A zero weight is allowed and never chosen.
    """
    return weighted_chooser(weights)(rng)


def weighted_chooser(weights: Sequence[int]) -> Callable[[random.Random], int]:
    """:func:`weighted_index` for ``weights``, checked once and drawn many times.

    The chosen index is the first whose running total of weights exceeds a
    uniform target below the whole total.
    """
    total = check_weights(weights)
    running = list(itertools.accumulate(weights))
    return lambda rng: bisect.bisect_right(running, below(rng, total))


def check_weights(weights: Sequence[int]) -> int:
    """The total of ``weights``, once they are known to be fit to choose by."""
    if not weights:
        raise DivinationError("weights-empty")
    for position, weight in enumerate(weights):
        if not _is_int(weight) or weight < 0:
            raise DivinationError("weight-invalid", position=position, weight=weight)
    total = sum(weights)
    if total == 0:
        raise DivinationError("weights-all-zero")
    return total


def choice[T](rng: random.Random, items: Sequence[T]) -> T:
    """A uniformly chosen element of ``items``."""
    if not items:
        raise DivinationError("items-empty")
    return items[below(rng, len(items))]


def shuffle[T](rng: random.Random, items: Sequence[T]) -> list[T]:
    """A shuffled copy of ``items``: Fisher-Yates, from the last position down."""
    result = list(items)
    for i in range(len(result) - 1, 0, -1):
        j = below(rng, i + 1)
        result[i], result[j] = result[j], result[i]
    return result


# --- Streams ---------------------------------------------------------------


def random_stream[T](
    seed: str, offset: int, count: int, draw: Callable[[random.Random], T]
) -> list[T]:
    """Positions ``offset`` to ``offset + count - 1`` of the random stream of ``seed``.

    With replacement: each position is ``draw`` applied to its own generator,
    so a value depends only on the seed and its position, never on what was
    drawn before it or on how the stream was split between calls.
    """
    _check_index("offset", offset)
    _check_index("count", count)
    return [draw(seeded_source(seed, RANDOM, offset + i)) for i in range(count)]


def deal(seed: str, size: int, offset: int, count: int) -> list[int]:
    """Positions ``offset`` to ``offset + count - 1`` of the deck of ``size`` for ``seed``.

    The deck is a permutation of ``range(size)``: indices into whatever the
    caller's items are, so the same items must be passed on every call. Each
    seed gives one pass through the deck; dealing past the end is an error and
    the caller takes a new seed.

    Up to :data:`SHUFFLE_LIMIT` items the permutation is a full shuffle,
    rebuilt identically on each call; above it, a :class:`KeyedPermutation`.
    """
    _check_positive("size", size)
    _check_index("offset", offset)
    _check_index("count", count)
    if size > MAX_KEYED_DECK:
        raise DivinationError("deck-too-large", size=size)
    if offset + count > size:
        raise DivinationError("deck-exhausted", size=size, offset=offset, count=count)
    # Pass 0. A reshuffle into further passes would use index ``offset // size``.
    if size <= SHUFFLE_LIMIT:
        order = shuffle(seeded_source(seed, DECK, 0), range(size))
        return order[offset : offset + count]
    permutation = KeyedPermutation(seed, size, pass_index=0)
    return [permutation[position] for position in range(offset, offset + count)]


def secure_deal(size: int, count: int) -> list[int]:
    """``count`` distinct indices from ``range(size)``, in a secure random order.

    A partial Fisher-Yates over a sparse table of the swapped positions, so it
    costs ``O(count)`` however large the deck.
    """
    _check_positive("size", size)
    _check_index("count", count)
    if count > size:
        raise DivinationError("deal-exceeds-deck", size=size, count=count)
    rng = secure_source()
    swapped: dict[int, int] = {}
    result = []
    for i in range(count):
        j = i + below(rng, size - i)
        result.append(swapped.get(j, j))
        swapped[j] = swapped.get(i, i)
    return result


class KeyedPermutation:
    """A permutation of ``range(size)``, keyed by a seed, evaluated one position at a time.

    A balanced Feistel network over the smallest even bit width that covers
    ``size``, with SHA-256 as the round function, made a permutation of
    ``range(size)`` itself by cycle-walking: re-encrypting any value that falls
    outside it. The width is at most twice what ``size`` needs, so the walk
    takes fewer than four steps on average.
    """

    def __init__(self, seed: str, size: int, *, pass_index: int = 0) -> None:
        _check_positive("size", size)
        if size > MAX_KEYED_DECK:
            raise DivinationError("deck-too-large", size=size)
        self.size = size
        width = max(2, (size - 1).bit_length())
        width += width % 2
        self._half = width // 2
        self._mask = (1 << self._half) - 1
        self._keys = [
            hashlib.sha256(_position_key(seed, FEISTEL, pass_index) + bytes([r])).digest()
            for r in range(FEISTEL_ROUNDS)
        ]

    def _round(self, key: bytes, value: int) -> int:
        digest = hashlib.sha256(key + value.to_bytes(32, "big")).digest()
        return int.from_bytes(digest, "big") & self._mask

    def _encrypt(self, value: int) -> int:
        left, right = value >> self._half, value & self._mask
        for key in self._keys:
            left, right = right, left ^ self._round(key, right)
        return (left << self._half) | right

    def __getitem__(self, position: int) -> int:
        _check_index("position", position)
        if position >= self.size:
            raise IndexError(position)
        value = self._encrypt(position)
        while value >= self.size:
            value = self._encrypt(value)
        return value

    def __len__(self) -> int:
        return self.size

    def __iter__(self) -> Iterator[int]:
        return (self[position] for position in range(self.size))


# --- Validation ------------------------------------------------------------


def _is_int(value: object) -> bool:
    # bool is an int subclass, and True as a count or weight is a caller's mistake.
    return isinstance(value, int) and not isinstance(value, bool)


def _check_int(name: str, value: object) -> None:
    if not _is_int(value):
        raise DivinationError("not-an-integer", name=name, value=value)


def _check_index(name: str, value: object) -> None:
    _check_int(name, value)
    if value < 0:  # type: ignore[operator]
        raise DivinationError("negative", name=name, value=value)


def _check_positive(name: str, value: object) -> None:
    _check_int(name, value)
    if value < 1:  # type: ignore[operator]
        raise DivinationError("not-positive", name=name, value=value)


__all__ = [
    "ALGORITHM",
    "CAST",
    "DECK",
    "FEISTEL_ROUNDS",
    "MAX_KEYED_DECK",
    "RANDOM",
    "SEED_BITS",
    "SHUFFLE_LIMIT",
    "KeyedPermutation",
    "attribute_purpose",
    "below",
    "check_weights",
    "choice",
    "deal",
    "integer",
    "random_stream",
    "secure_deal",
    "secure_seed",
    "secure_source",
    "seeded_source",
    "shuffle",
    "unit_float",
    "weighted_chooser",
    "weighted_index",
]
