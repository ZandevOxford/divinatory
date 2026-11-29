"""The entropy engine: known outputs, and the properties every draw must have."""

from __future__ import annotations

import random
from collections import Counter

import pytest

from mcp_divination import engine
from mcp_divination.engine import (
    KeyedPermutation,
    below,
    choice,
    deal,
    integer,
    random_stream,
    secure_deal,
    secure_seed,
    seeded_source,
    shuffle,
    unit_float,
    weighted_index,
)
from mcp_divination.errors import DivinationError

SEED = "d1v1nat10n"

# --- Known outputs ---------------------------------------------------------
#
# These are the v1 contract, generated once from the engine and committed. A
# seed must give these results on every Python version and every release
# reporting ALGORITHM == "v1". A failure here is not fixed by updating the
# table: it means the algorithm changed, which is a new ALGORITHM version.


def test_algorithm_version():
    assert engine.ALGORITHM == "v1"
    assert engine.SHUFFLE_LIMIT == 1000
    assert engine.FEISTEL_ROUNDS == 8


def test_known_below():
    values = [below(seeded_source(SEED, "random", i), 10**6) for i in range(5)]
    assert values == [426658, 952646, 773599, 451801, 119872]
    assert below(seeded_source(SEED, "random", 0), 10**30) == 889097219249362762035526704479


def test_known_integers():
    assert random_stream(SEED, 0, 6, lambda r: integer(r, 1, 6)) == [4, 2, 6, 4, 1, 2]


def test_known_floats():
    assert random_stream("", 0, 3, unit_float) == [
        0.5439081315181212,
        0.8622461350738969,
        0.8850592339817298,
    ]


def test_known_weighted():
    draws = random_stream(SEED, 0, 8, lambda r: weighted_index(r, [1, 5, 7, 3]))
    assert draws == [2, 3, 2, 2, 1, 1, 2, 3]


def test_known_choice():
    assert random_stream("x", 10, 4, lambda r: choice(r, "abcdefg")) == ["b", "c", "c", "c"]


def test_known_shuffled_deals():
    assert deal(SEED, 52, 0, 10) == [8, 14, 3, 0, 15, 22, 40, 41, 39, 50]
    assert deal(SEED, 1000, 990, 10) == [442, 876, 915, 932, 440, 515, 748, 196, 553, 742]
    assert deal("0123456789abcdef0123456789abcdef", 78, 0, 6) == [63, 2, 23, 37, 44, 9]


def test_known_permuted_deals():
    assert deal(SEED, 1001, 0, 8) == [419, 254, 778, 276, 476, 420, 586, 215]
    assert deal(SEED, 10**9, 123456, 5) == [
        337973141,
        155856869,
        105246408,
        837342631,
        350480533,
    ]


# --- Seeding ---------------------------------------------------------------


def test_positions_are_independent_of_how_the_stream_is_split():
    whole = random_stream(SEED, 0, 6, lambda r: integer(r, 1, 6))
    assert random_stream(SEED, 3, 3, lambda r: integer(r, 1, 6)) == whole[3:]


def test_position_encoding_is_unambiguous():
    # Concatenation would make these one key.
    first = engine._position_key("1", "random", 23)
    second = engine._position_key("12", "random", 3)
    assert first != second
    assert engine._position_key("a", "random", 0) != engine._position_key("a", "deck", 0)


def test_purposes_are_separate_streams():
    a = seeded_source(SEED, engine.RANDOM, 0).getrandbits(64)
    b = seeded_source(SEED, engine.DECK, 0).getrandbits(64)
    assert a != b


def test_seed_must_be_a_string():
    with pytest.raises(DivinationError) as caught:
        seeded_source(123, "random", 0)  # type: ignore[arg-type]
    assert caught.value.code == "seed-not-a-string"


def test_unicode_seeds_are_accepted():
    assert random_stream("☯ 易經", 0, 2, unit_float) == random_stream("☯ 易經", 0, 2, unit_float)


# --- Draws -----------------------------------------------------------------


@pytest.mark.parametrize("n", [1, 2, 3, 7, 8, 9, 1000, 2**64 + 1])
def test_below_stays_in_range(n):
    rng = random.Random(n)
    assert all(0 <= below(rng, n) < n for _ in range(200))


def test_below_is_roughly_uniform():
    rng = random.Random(1)
    counts = Counter(below(rng, 6) for _ in range(60_000))
    assert set(counts) == set(range(6))
    assert all(9_000 < c < 11_000 for c in counts.values())


def test_integer_includes_both_ends():
    rng = random.Random(2)
    assert {integer(rng, -2, 2) for _ in range(500)} == {-2, -1, 0, 1, 2}
    assert integer(rng, 5, 5) == 5


def test_unit_float_range():
    rng = random.Random(3)
    assert all(0.0 <= unit_float(rng) < 1.0 for _ in range(1000))


def test_weighted_index_never_chooses_zero_weight():
    rng = random.Random(4)
    counts = Counter(weighted_index(rng, [0, 1, 0, 3]) for _ in range(8000))
    assert set(counts) == {1, 3}
    assert 1700 < counts[1] < 2300


def test_shuffle_is_a_permutation_and_leaves_the_input():
    items = list(range(50))
    shuffled = shuffle(random.Random(5), items)
    assert sorted(shuffled) == items
    assert shuffled != items
    assert items == list(range(50))


def test_shuffle_of_short_sequences():
    assert shuffle(random.Random(6), []) == []
    assert shuffle(random.Random(6), ["only"]) == ["only"]


@pytest.mark.parametrize(
    ("call", "code"),
    [
        (lambda r: below(r, 0), "not-positive"),
        (lambda r: below(r, 2.0), "not-an-integer"),
        (lambda r: below(r, True), "not-an-integer"),
        (lambda r: integer(r, 3, 2), "range-empty"),
        (lambda r: choice(r, []), "items-empty"),
        (lambda r: weighted_index(r, []), "weights-empty"),
        (lambda r: weighted_index(r, [1, -1]), "weight-invalid"),
        (lambda r: weighted_index(r, [1, 0.5]), "weight-invalid"),
        (lambda r: weighted_index(r, [0, 0]), "weights-all-zero"),
    ],
)
def test_draw_errors(call, code):
    with pytest.raises(DivinationError) as caught:
        call(random.Random(0))
    assert caught.value.code == code


# --- Decks -----------------------------------------------------------------


@pytest.mark.parametrize("size", [1, 52, 78, 1000, 1001, 4096])
def test_deal_whole_deck_is_a_permutation(size):
    assert sorted(deal(SEED, size, 0, size)) == list(range(size))


@pytest.mark.parametrize("size", [52, 1001])
def test_deal_is_consistent_across_calls(size):
    whole = deal(SEED, size, 0, 20)
    assert deal(SEED, size, 0, 7) + deal(SEED, size, 7, 13) == whole


def test_deal_differs_by_seed():
    assert deal("a", 52, 0, 52) != deal("b", 52, 0, 52)


def test_deal_to_the_end_and_past_it():
    assert len(deal(SEED, 10, 8, 2)) == 2
    assert deal(SEED, 10, 10, 0) == []
    with pytest.raises(DivinationError) as caught:
        deal(SEED, 10, 8, 3)
    assert caught.value.code == "deck-exhausted"
    assert caught.value.details == {"size": 10, "offset": 8, "count": 3}


@pytest.mark.parametrize(
    ("args", "code"),
    [
        ((0, 0, 0), "not-positive"),
        ((10, -1, 1), "negative"),
        ((10, 0, -1), "negative"),
        ((10, 0, 1.0), "not-an-integer"),
    ],
)
def test_deal_errors(args, code):
    with pytest.raises(DivinationError) as caught:
        deal(SEED, *args)
    assert caught.value.code == code


@pytest.mark.parametrize("size", [1, 2, 3, 5, 1001, 1024, 1025, 3000])
def test_keyed_permutation_is_a_bijection(size):
    permutation = KeyedPermutation(SEED, size)
    assert sorted(permutation) == list(range(size))
    assert len(permutation) == size


def test_keyed_permutation_bounds():
    permutation = KeyedPermutation(SEED, 1001)
    with pytest.raises(IndexError):
        permutation[1001]


def test_keyed_permutation_passes_differ():
    first = [KeyedPermutation(SEED, 5000, pass_index=0)[i] for i in range(20)]
    second = [KeyedPermutation(SEED, 5000, pass_index=1)[i] for i in range(20)]
    assert first != second


def test_huge_deck_is_cheap_at_any_position():
    assert len(set(deal(SEED, 10**18, 10**17, 50))) == 50


# --- Secure source ---------------------------------------------------------


def test_secure_seed_shape():
    seed = secure_seed()
    assert len(seed) == 32
    int(seed, 16)
    assert secure_seed() != seed


@pytest.mark.parametrize(("size", "count"), [(1, 1), (52, 52), (78, 10), (10**12, 100)])
def test_secure_deal_is_distinct_and_in_range(size, count):
    drawn = secure_deal(size, count)
    assert len(drawn) == len(set(drawn)) == count
    assert all(0 <= i < size for i in drawn)


def test_secure_deal_whole_deck():
    assert sorted(secure_deal(30, 30)) == list(range(30))


def test_secure_deal_past_the_end():
    with pytest.raises(DivinationError) as caught:
        secure_deal(5, 6)
    assert caught.value.code == "deal-exceeds-deck"


def test_a_keyed_permutation_past_its_limit_is_refused():
    with pytest.raises(DivinationError) as caught:
        KeyedPermutation(SEED, engine.MAX_KEYED_DECK + 1)
    assert caught.value.code == "deck-too-large"


def test_the_weighted_chooser_follows_the_running_totals():
    # The first index whose running total exceeds the target, so a zero weight
    # is never chosen, wherever it is.
    weights = [0, 2, 0, 1, 0]
    rng = random.Random(1)
    counts = Counter(engine.weighted_chooser(weights)(rng) for _ in range(3000))
    assert set(counts) == {1, 3}
    assert 1800 < counts[1] < 2200
