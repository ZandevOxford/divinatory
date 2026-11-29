"""The built-in decks: their data, and draws from them with attributes."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pytest

from divinatory import decks, draws, engine
from divinatory.errors import DivinationError

SEED = "d1v1nat10n"


def code_of(call, *args, **kwargs) -> str:
    with pytest.raises(DivinationError) as caught:
        call(*args, **kwargs)
    return caught.value.code


def picked(values, *fields):
    return [tuple(value[field] for field in fields) for value in values]


# --- Known outputs ---------------------------------------------------------
#
# Part of the v1 contract: the order of each deck file's items and the
# attribute streams decide what a caller sees. Generated once and committed; a
# failure is a version change, not a test to update.


def test_known_tarot_deal():
    values = draws.deal(SEED, deck="tarot", count=6)["values"]
    assert picked(values, "id", "orientation") == [
        ("pentacles-knight", "upright"),
        ("wands-ace", "reversed"),
        ("wands-4", "reversed"),
        ("major-17", "reversed"),
        ("major-14", "upright"),
        ("major-7", "upright"),
    ]


def test_known_rune_deal():
    values = draws.deal(SEED, deck="runes", count=6)["values"]
    assert picked(values, "id", "orientation") == [
        ("hagalaz", None),
        ("raidho", "reversed"),
        ("jera", None),
        ("dagaz", None),
        ("fehu", "upright"),
        ("laguz", "upright"),
    ]


def test_known_card_deal():
    values = draws.deal(SEED, deck="cards-jokers", count=4)["values"]
    assert picked(values, "id") == [
        ("diamonds-ace",),
        ("clubs-7",),
        ("hearts-queen",),
        ("clubs-4",),
    ]


def test_known_random_draws_from_decks():
    tarot = draws.seeded_random(SEED, "choice", deck="tarot", count=4)["values"]
    assert picked(tarot, "id", "orientation") == [
        ("swords-3", "upright"),
        ("wands-6", "upright"),
        ("pentacles-6", "reversed"),
        ("swords-6", "reversed"),
    ]
    coin = draws.seeded_random(SEED, "choice", deck="coin", count=6)["values"]
    assert [value["id"] for value in coin] == ["heads", "tails", "tails", "heads", "heads", "heads"]


# --- Attributes ------------------------------------------------------------


def test_a_deck_deals_as_its_items_would():
    """Naming a deck changes the shape of the values, never which items come out."""
    tarot = decks.get("tarot")
    by_deck = draws.deal(SEED, deck="tarot", count=78)["values"]
    by_items = draws.deal(SEED, items=[item["id"] for item in tarot.items], count=78)["values"]
    assert [value["id"] for value in by_deck] == by_items


def test_a_die_rolls_as_an_integer_range_would():
    rolls = draws.seeded_random(SEED, "choice", deck="d6", offset=3, count=20)["values"]
    integers = draws.seeded_random(SEED, "integer", low=1, high=6, offset=3, count=20)["values"]
    assert [roll["value"] for roll in rolls] == integers


@pytest.mark.parametrize(
    "draw",
    [
        lambda offset, count: draws.deal(SEED, deck="tarot", offset=offset, count=count),
        lambda offset, count: draws.seeded_random(
            SEED, "choice", deck="tarot", offset=offset, count=count
        ),
    ],
)
def test_attributes_continue_across_calls(draw):
    whole = draw(0, 12)["values"]
    first = draw(0, 5)
    rest = draw(first["next_offset"], 7)
    assert first["values"] + rest["values"] == whole


def test_deal_and_random_draw_attributes_from_separate_streams():
    assert engine.attribute_purpose(engine.DECK, "orientation") != engine.attribute_purpose(
        engine.RANDOM, "orientation"
    )


def test_every_tarot_card_can_come_out_either_way():
    orientations = Counter(
        value["orientation"]
        for offset in range(40)
        for value in draws.deal(f"{SEED}-{offset}", deck="tarot", count=78)["values"]
    )
    assert set(orientations) == {"upright", "reversed"}
    assert abs(orientations["upright"] - orientations["reversed"]) < 0.05 * orientations.total()


def test_runes_that_look_the_same_turned_over_have_no_orientation():
    runes = draws.deal(SEED, deck="runes", count=24)["values"]
    unturnable = {rune["id"] for rune in runes if rune["orientation"] is None}
    assert unturnable == {
        "gebo", "hagalaz", "naudiz", "isa", "jera", "eihwaz", "sowilo", "ingwaz", "dagaz",
    }  # fmt: skip


def test_secure_draws_from_decks_have_the_same_shape():
    (card,) = draws.secure_random("deal", deck="tarot")["values"]
    assert set(card) == set(decks.get("tarot").items[0]) | {"orientation"}
    hands = draws.secure_random("deal", deck="cards", count=52)["values"]
    assert len({card["id"] for card in hands}) == 52
    assert draws.secure_random("choice", deck="d20", count=3)["values"][0]["value"] in range(1, 21)


# --- The data --------------------------------------------------------------


def test_the_builtin_decks():
    sizes = {deck.id: len(deck) for deck in decks.builtin().values()}
    assert sizes == {
        "cards": 52, "cards-jokers": 54, "coin": 2, "d10": 10, "d12": 12, "d20": 20,
        "d4": 4, "d6": 6, "d8": 8, "runes": 24, "tarot": 78,
    }  # fmt: skip


def test_tarot_follows_rider_waite_smith():
    majors = [item for item in decks.get("tarot").items if item["arcana"] == "major"]
    assert [item["number"] for item in majors] == list(range(22))
    assert majors[8]["name"] == "Strength" and majors[11]["name"] == "Justice"
    suits = Counter(item["suit"] for item in decks.get("tarot").items if item["suit"])
    assert suits == {"wands": 14, "cups": 14, "swords": 14, "pentacles": 14}


def test_the_jokers_deck_is_the_cards_deck_and_two_jokers():
    cards, jokers = decks.get("cards").items, decks.get("cards-jokers").items
    assert jokers[:52] == cards
    assert [item["rank"] for item in jokers[52:]] == ["joker", "joker"]


def test_list_decks():
    listed = draws.list_decks()["decks"]
    assert [deck["id"] for deck in listed] == list(decks.builtin())
    (tarot,) = draws.list_decks("tarot")["decks"]
    assert tarot["attributes"] == [{"name": "orientation", "values": ["upright", "reversed"]}]
    assert len(tarot["items"]) == 78
    (runes,) = draws.list_decks("runes")["decks"]
    assert len(runes["attributes"][0]["except"]) == 9


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        (lambda d: d.update(id="other"), "file name"),
        (lambda d: d.update(colour="red"), "unknown fields"),
        (lambda d: d["items"].append(dict(d["items"][0])), "repeat"),
        (lambda d: d["items"][0].pop("name"), "no name"),
        (lambda d: d["attributes"][0].update(name="suit"), "item field"),
        (lambda d: d["attributes"][0].update(weights=[1]), "one weight per value"),
        (lambda d: d["attributes"][0].update(weights=[0, 0]), "unusable weights"),
        (lambda d: d["attributes"][0].update(**{"except": ["nonesuch"]}), "not in the deck"),
    ],
)
def test_a_malformed_deck_file_fails_to_load(change, problem):
    tarot = decks.get("tarot")
    data = {
        "id": "tarot",
        "name": tarot.name,
        "description": tarot.description,
        "items": [dict(item) for item in tarot.items],
        "attributes": [{"name": "orientation", "values": ["upright", "reversed"],
                        "weights": [1, 1]}],
    }  # fmt: skip
    decks._parse(json.loads(json.dumps(data)), "tarot.json")
    change(data)
    with pytest.raises(ValueError, match=problem):
        decks._parse(data, "tarot.json")


# --- Refusals --------------------------------------------------------------


@pytest.mark.parametrize(
    ("call", "code"),
    [
        (lambda: draws.deal(SEED, deck="ogham"), "deck-unknown"),
        (lambda: draws.deal(SEED, deck="tarot", items=[1]), "deck-ambiguous"),
        (lambda: draws.deal(SEED, deck="tarot", low=1, high=2), "deck-ambiguous"),
        (lambda: draws.deal(SEED, deck="tarot", count=79), "deck-exhausted"),
        (lambda: draws.seeded_random(SEED, "choice", deck="d6", items=[1]), "deck-ambiguous"),
        (lambda: draws.seeded_random(SEED, "integer", deck="d6"), "argument-not-for-kind"),
        (lambda: draws.secure_random("float", deck="coin"), "argument-not-for-kind"),
        (lambda: draws.seeded_random(SEED, "choice", deck="d6", weights=[1]), "weights-mismatch"),
        (lambda: draws.list_decks("ogham"), "deck-unknown"),
    ],
)
def test_refusals(call, code):
    assert code_of(call) == code


# --- The hand-written page -------------------------------------------------
#
# docs/decks.md is written for readers rather than generated, so these catch
# it falling behind the data: a deck without a section, or an item listed by
# name that the page leaves out or misnames.

PAGE = Path(__file__).resolve().parents[1] / "docs" / "decks.md"


def test_the_decks_page_has_a_section_for_every_deck():
    headings = [line for line in PAGE.read_text(encoding="utf-8").splitlines()
                if line.startswith("## ")]  # fmt: skip
    for deck in decks.builtin():
        assert any(f"`{deck}`" in heading for heading in headings), deck


@pytest.mark.parametrize(
    ("deck", "listed"),
    [
        ("tarot", lambda item: item["arcana"] == "major"),
        ("runes", lambda item: True),
        ("cards-jokers", lambda item: item["rank"] == "joker"),
    ],
)
def test_the_decks_page_lists_items_as_the_data_has_them(deck, listed):
    """Each row of the page's table for these items names the item and its id."""
    rows = PAGE.read_text(encoding="utf-8").splitlines()
    for item in filter(listed, decks.get(deck).items):
        assert any(f"| {item['name']} |" in row and f"`{item['id']}`" in row for row in rows), item[
            "id"
        ]


def test_the_decks_page_says_which_runes_cannot_reverse():
    rows = [row for row in PAGE.read_text(encoding="utf-8").splitlines() if row.count("|") == 6]
    on_page = {row.split("`")[1] for row in rows if row.rstrip(" |").endswith("no")}
    (attribute,) = decks.get("runes").attributes
    assert on_page == attribute.excluded
