"""The tools' requests and results, without a server."""

from __future__ import annotations

import re
from collections import Counter

import pytest

from divinatory import draws
from divinatory.errors import DivinationError

SEED = "d1v1nat10n"


def code_of(call, *args, **kwargs) -> str:
    with pytest.raises(DivinationError) as caught:
        call(*args, **kwargs)
    return caught.value.code


# --- Known outputs ---------------------------------------------------------
#
# Part of the v1 contract alongside the engine's own table: how a request maps
# onto engine draws (an item per index, low plus an index) decides the values a
# caller sees. Generated once and committed; a failure is a version change.


def test_known_integers():
    result = draws.seeded_random(SEED, "integer", low=1, high=6, count=6)
    assert result["values"] == [4, 2, 6, 4, 1, 2]


def test_known_floats():
    values = draws.seeded_random(SEED, "float", count=2)["values"]
    assert values == [0.8944828066316701, 0.9467901747295157]


def test_known_choices():
    values = draws.seeded_random(SEED, "choice", items=["yes", "no", "maybe"], count=5)["values"]
    assert values == ["no", "yes", "maybe", "no", "yes"]


def test_known_large_integers():
    values = draws.seeded_random(SEED, "integer", low="0", high=str(2**64), count=2)["values"]
    assert values == ["2717110248091310584", "8055982433325668191"]


def test_known_deals():
    assert draws.deal(SEED, items=list("abcdefgh"), count=8)["values"] == list("acdhgbef")
    assert draws.deal(SEED, low=-5, high=5, count=11)["values"] == [
        -5, -1, 0, -4, -3, 2, 1, 4, 5, -2, 3,
    ]  # fmt: skip
    assert draws.deal(SEED, low=1, high=10**9, count=4)["values"] == [
        470475484, 979091889, 842672542, 313982888,
    ]  # fmt: skip


# --- Seeded streams --------------------------------------------------------


def test_a_stream_continues_from_next_offset():
    whole = draws.seeded_random(SEED, "integer", low=1, high=6, count=6)
    first = draws.seeded_random(SEED, "integer", low=1, high=6, count=3)
    rest = draws.seeded_random(SEED, "integer", low=1, high=6, offset=first["next_offset"], count=3)
    assert first["values"] + rest["values"] == whole["values"]


def test_a_seeded_result_says_how_to_continue():
    result = draws.seeded_random(SEED, "float", offset=7, count=3)
    assert {k: v for k, v in result.items() if k != "values"} == {
        "seed": SEED,
        "offset": 7,
        "next_offset": 10,
        "algorithm": "v1",
    }


def test_a_deal_continues_without_repeats():
    deck = list(range(20))
    dealt = []
    offset = 0
    while offset < len(deck):
        result = draws.deal(SEED, offset=offset, count=7 if offset < 14 else 6, items=deck)
        dealt += result["values"]
        offset = result["next_offset"]
    assert sorted(dealt) == deck
    assert result["remaining"] == 0
    assert result["size"] == 20


def test_dealing_past_the_end_says_to_take_a_new_seed():
    assert code_of(draws.deal, SEED, offset=8, count=4, low=1, high=10) == "deck-exhausted"


def test_weights_are_followed():
    values = draws.seeded_random(
        SEED, "choice", items=["a", "b", "c"], weights=[0, 1, 3], count=1000
    )
    counts = Counter(values["values"])
    assert counts["a"] == 0
    assert 650 < counts["c"] < 850


def test_items_are_returned_as_given():
    item = {"name": "the Tower", "number": 16}
    assert draws.seeded_random(SEED, "choice", items=[item])["values"] == [item]
    assert draws.deal(SEED, items=[item])["values"] == [item]


# --- The secure source -----------------------------------------------------


def test_secure_seed_is_128_bits_of_hex():
    assert re.fullmatch(r"[0-9a-f]{32}", draws.secure_seed()["seed"])


def test_secure_values_of_each_kind():
    assert all(
        1 <= value <= 6
        for value in draws.secure_random("integer", low=1, high=6, count=50)["values"]
    )
    assert all(0 <= value < 1 for value in draws.secure_random("float", count=50)["values"])
    assert set(draws.secure_random("choice", items=["x", "y"], count=50)["values"]) <= {"x", "y"}
    dealt = draws.secure_random("deal", items=list("abcde"), count=5)["values"]
    assert sorted(dealt) == list("abcde")


def test_a_secure_result_is_only_the_values():
    assert set(draws.secure_random("float")) == {"values"}


def test_a_secure_deal_of_a_huge_range():
    values = draws.secure_random("deal", low=1, high=str(10**18), count=100)["values"]
    assert len(set(values)) == 100
    assert all(1 <= int(value) <= 10**18 for value in values)


def test_a_secure_deal_too_large_for_its_deck():
    assert code_of(draws.secure_random, "deal", items=[1, 2], count=3) == "deal-exceeds-deck"


# --- Large integers --------------------------------------------------------


def test_a_range_past_two_to_the_53_gives_every_value_as_a_string():
    # Even values that would fit: the type follows the request, not the draw.
    result = draws.seeded_random(SEED, "integer", low=0, high=str(2**53), count=20)
    assert all(isinstance(value, str) for value in result["values"])


def test_a_range_within_two_to_the_53_gives_numbers():
    result = draws.seeded_random(SEED, "integer", low=-(2**53 - 1), high=2**53 - 1, count=20)
    assert all(isinstance(value, int) for value in result["values"])


def test_a_huge_deck_reports_its_size_as_a_string():
    result = draws.deal(SEED, low=1, high=str(2**60))
    assert result["size"] == str(2**60)
    assert result["remaining"] == str(2**60 - 1)


@pytest.mark.parametrize("bound", [2**53, -(2**53), 2**64])
def test_a_bound_beyond_two_to_the_53_must_be_a_string(bound):
    # A client may have rounded a JSON number this large, so only digits are trusted.
    assert code_of(draws.secure_random, "integer", low=0, high=bound) == "integer-unsafe"
    assert draws.secure_random("integer", low=0, high=str(abs(bound)))["values"]


@pytest.mark.parametrize("bound", ["1.5", "", "ten", " 1", "1e3", "9" * 5000])
def test_a_bound_string_must_be_decimal_digits(bound):
    assert code_of(draws.secure_random, "integer", low=bound, high=10) == "not-an-integer"


def test_a_negative_bound_string():
    assert draws.seeded_random(SEED, "integer", low="-3", high="-3")["values"] == [-3]


# --- Refusals --------------------------------------------------------------


@pytest.mark.parametrize(
    ("kind", "arguments", "code"),
    [
        ("integer", {"low": 1}, "argument-required"),
        ("integer", {"high": 1}, "argument-required"),
        ("integer", {"low": 1, "high": 2, "items": [1]}, "argument-not-for-kind"),
        ("float", {"low": 1}, "argument-not-for-kind"),
        ("float", {"weights": [1]}, "argument-not-for-kind"),
        ("choice", {}, "items-missing"),
        ("choice", {"items": []}, "items-empty"),
        ("choice", {"items": [1], "low": 1}, "argument-not-for-kind"),
        ("choice", {"items": [1, 2], "weights": [1]}, "weights-mismatch"),
        ("choice", {"items": [1, 2], "weights": [0, 0]}, "weights-all-zero"),
        ("choice", {"items": [1, 2], "weights": [1, -1]}, "weight-invalid"),
        ("integer", {"low": 2, "high": 1}, "range-empty"),
        ("deal", {}, "deck-missing"),
        ("deal", {"low": 1}, "deck-missing"),
        ("deal", {"items": [1], "low": 1}, "deck-ambiguous"),
        ("deal", {"items": [1], "weights": [1]}, "argument-not-for-kind"),
        ("dice", {}, "argument-required"),
        ("dice", {"dice": "d6", "low": 1}, "argument-not-for-kind"),
        ("integer", {"low": 1, "high": 2, "dice": "d6"}, "argument-not-for-kind"),
        ("roll", {}, "kind-unknown"),
    ],
)
def test_secure_refusals(kind, arguments, code):
    assert code_of(draws.secure_random, kind, **arguments) == code


def test_a_seeded_stream_does_not_deal():
    assert code_of(draws.seeded_random, SEED, "deal", items=[1]) == "kind-unknown"


@pytest.mark.parametrize(
    ("count", "code"),
    [(0, "not-positive"), (draws.MAX_COUNT + 1, "count-too-large"), (True, "not-an-integer")],
)
def test_count_limits(count, code):
    assert code_of(draws.secure_random, "float", count=count) == code
    assert code_of(draws.seeded_random, SEED, "float", count=count) == code
    assert code_of(draws.deal, SEED, items=list(range(2000)), count=count) == code


def test_the_most_values_one_call_returns():
    result = draws.seeded_random(SEED, "float", count=draws.MAX_COUNT)
    assert len(result["values"]) == draws.MAX_COUNT


def test_a_negative_offset():
    assert code_of(draws.seeded_random, SEED, "float", offset=-1) == "negative"


# --- Limits on size ----------------------------------------------------------


def test_a_seeded_deck_past_the_keyed_limit_is_refused():
    assert code_of(draws.deal, SEED, low=1, high=str(2**512 + 1)) == "deck-too-large"
    assert draws.deal(SEED, low=1, high=str(2**512))["size"] == str(2**512)


def test_a_bound_past_the_limit_is_refused():
    too_high = str(2**1024 + 1)
    assert code_of(draws.secure_random, "integer", low=0, high=too_high) == "bound-too-large"
    too_low = str(-(2**1024) - 1)
    assert code_of(draws.seeded_random, SEED, "integer", low=too_low, high=0) == "bound-too-large"


def test_a_secure_integer_at_the_bound_limit():
    (value,) = draws.secure_random("integer", low=str(-(2**1024)), high=str(2**1024))["values"]
    assert -(2**1024) <= int(value) <= 2**1024


# --- Large offsets -------------------------------------------------------------


def test_offsets_in_a_huge_deck_travel_as_strings():
    offset = str(2**53 + 1)
    result = draws.deal(SEED, low=1, high=str(2**60), offset=offset, count=2)
    assert result["offset"] == offset
    assert result["next_offset"] == str(2**53 + 3)
    following = draws.deal(SEED, low=1, high=str(2**60), offset=result["next_offset"])
    assert following["offset"] == str(2**53 + 3)


def test_offsets_in_a_small_deck_are_numbers():
    result = draws.deal(SEED, low=1, high=10, offset="2", count=2)
    assert (result["offset"], result["next_offset"]) == (2, 4)


def test_a_string_offset_gives_the_same_stream():
    as_number = draws.seeded_random(SEED, "integer", low=1, high=6, offset=3, count=3)
    as_string = draws.seeded_random(SEED, "integer", low=1, high=6, offset="3", count=3)
    assert as_string == as_number


def test_an_offset_beyond_two_to_the_53_must_be_a_string():
    assert code_of(draws.seeded_random, SEED, "float", offset=2**53) == "integer-unsafe"
    safe = draws.seeded_random(SEED, "float", offset=2**53 - 1)
    assert safe["next_offset"] == str(2**53)


@pytest.mark.parametrize(("offset", "code"), [("-1", "negative"), ("x", "not-an-integer")])
def test_a_bad_offset_string(offset, code):
    assert code_of(draws.seeded_random, SEED, "float", offset=offset) == code
