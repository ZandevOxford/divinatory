"""Dice notation: what it reads, what it refuses, and how a roll is drawn."""

from __future__ import annotations

import pytest

from divinatory import dice, draws
from divinatory.errors import DivinationError

SEED = "d1v1nat10n"


def code_of(notation: object) -> str:
    with pytest.raises(DivinationError) as caught:
        dice.parse(notation)
    return caught.value.code


# --- Known outputs ---------------------------------------------------------
#
# Part of the v1 contract: each roll is one position of the random stream, its
# dice drawn in written order. Generated once and committed; a failure is a
# version change.


def test_known_rolls():
    result = draws.seeded_random(SEED, "dice", dice="3d6+10", count=3)
    assert [value["terms"][0]["rolls"] for value in result["values"]] == [
        [4, 6, 2],
        [2, 4, 4],
        [6, 5, 1],
    ]
    assert [value["total"] for value in result["values"]] == [22, 20, 22]
    assert result["total"] == 64


def test_known_rolls_of_several_terms():
    result = draws.seeded_random(SEED, "dice", dice="2d20 - 1d4 + d% - 2", count=2)
    rolls = [[term["rolls"] for term in value["terms"]] for value in result["values"]]
    assert rolls == [[[14, 5], [1], [29]], [[7, 14], [2], [41]]]
    assert [value["total"] for value in result["values"]] == [45, 58]
    assert result["total"] == 103


def test_one_die_rolls_as_an_integer_range_and_a_deck_would():
    rolls = draws.seeded_random(SEED, "dice", dice="d6", offset=3, count=20)["values"]
    integers = draws.seeded_random(SEED, "integer", low=1, high=6, offset=3, count=20)["values"]
    faces = draws.seeded_random(SEED, "choice", deck="d6", offset=3, count=20)["values"]
    assert [roll["total"] for roll in rolls] == integers == [face["value"] for face in faces]


# --- Results ---------------------------------------------------------------


def test_a_roll_lists_every_die_and_totals_them():
    value = draws.seeded_random(SEED, "dice", dice="2d6 + 1d8 - 1d4 - 3")["values"][0]
    assert value["notation"] == "2d6+1d8-1d4-3"
    assert [term["term"] for term in value["terms"]] == ["2d6", "1d8", "1d4"]
    assert [term["sign"] for term in value["terms"]] == [1, 1, -1]
    for term in value["terms"]:
        assert len(term["rolls"]) == int(term["term"].split("d")[0])
        assert all(1 <= roll <= term["sides"] for roll in term["rolls"])
        assert term["subtotal"] == term["sign"] * sum(term["rolls"])
    assert value["modifier"] == -3
    assert value["total"] == sum(term["subtotal"] for term in value["terms"]) - 3


def test_a_roll_is_one_position_however_many_dice():
    whole = draws.seeded_random(SEED, "dice", dice="5d6", count=4)
    assert whole["next_offset"] == 4
    later = draws.seeded_random(SEED, "dice", dice="5d6", offset=2, count=2)
    assert later["values"] == whole["values"][2:]


def test_percentile_dice_have_a_hundred_sides():
    parsed = dice.parse("3d%")
    assert parsed.notation == "3d%"
    assert parsed.terms[0].sides == 100
    assert draws.seeded_random(SEED, "dice", dice="d%")["values"][0]["terms"][0]["sides"] == 100


@pytest.mark.parametrize(
    ("notation", "canonical"),
    [
        ("d20", "1d20"),
        ("+3d6", "3d6"),
        ("-d4+5", "-1d4+5"),
        ("  2d6  +  10  ", "2d6+10"),
        ("03d06+007", "3d6+7"),
        ("10+d6", "10+1d6"),
    ],
)
def test_notation_is_given_back_without_spaces(notation, canonical):
    assert dice.parse(notation).notation == canonical


def test_secure_rolls_are_totalled():
    result = draws.secure_random("dice", dice="4d6-4", count=5)
    assert set(result) == {"values", "total"}
    assert all(0 <= value["total"] <= 20 for value in result["values"])
    assert result["total"] == sum(value["total"] for value in result["values"])


def test_other_kinds_have_no_total():
    assert "total" not in draws.seeded_random(SEED, "integer", low=1, high=6)
    assert "total" not in draws.secure_random("float")


# --- Refusals --------------------------------------------------------------


@pytest.mark.parametrize(
    ("notation", "code"),
    [
        ("", "dice-invalid"),
        ("d", "dice-invalid"),
        ("3d", "dice-invalid"),
        ("3 d6", "dice-invalid"),
        ("d 6", "dice-invalid"),
        ("1 0+d6", "dice-invalid"),
        ("3D6", "dice-invalid"),
        ("3d6+", "dice-invalid"),
        ("3d6 4", "dice-invalid"),
        ("2x6", "dice-invalid"),
        ("d%%", "dice-invalid"),
        ("3d6++1", "dice-invalid"),
        (6, "dice-invalid"),
        ("10", "dice-none"),
        ("1+2-3", "dice-none"),
        ("0d6", "dice-zero"),
        ("d0", "dice-zero"),
        ("1001d2", "dice-too-large"),
        ("600d6+401d4", "dice-too-large"),
        ("d1000001", "dice-too-large"),
        ("d6+1000001", "dice-too-large"),
        ("9" * 5000 + "d6", "dice-too-large"),
    ],
)
def test_refusals(notation, code):
    assert code_of(notation) == code


def test_the_limits_themselves_are_allowed():
    parsed = dice.parse(f"{dice.MAX_DICE}d{dice.MAX_SIDES}+{dice.MAX_SIDES}")
    assert parsed.terms[0].count == dice.MAX_DICE
    assert parsed.modifier == dice.MAX_SIDES


def test_a_refusal_says_where_parsing_stopped():
    with pytest.raises(DivinationError) as caught:
        dice.parse("3d6 + 2x")
    assert caught.value.details["position"] == 8


def test_a_huge_number_is_not_echoed_back():
    with pytest.raises(DivinationError) as caught:
        dice.parse("9" * 5000 + "d6")
    assert caught.value.details["value"] == "a number 5000 digits long"


def test_dice_need_no_interpretation():
    with pytest.raises(DivinationError) as caught:
        draws.seeded_random(SEED, "dice", dice="d6", interpret=True)
    assert caught.value.code == "interpretation-needs-deck"
