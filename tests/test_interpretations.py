"""The interpretation texts, their provenance, and how the tools attach them."""

from __future__ import annotations

import re

import pytest

from divinatory import casting, decks, draws, interpretations
from divinatory.errors import DivinationError

SEED = "d1v1nat10n"
SOURCES = interpretations.builtin()


# --- The data --------------------------------------------------------------


def test_the_sources():
    assert {source.id: source.applies_to for source in SOURCES.values()} == {
        "foli": ("cards", "cards-jokers"),
        "hartmann": ("geomancy",),
        "legge": ("iching",),
        "waite": ("tarot",),
    }


def test_every_source_applies_to_something_that_exists():
    for source in SOURCES.values():
        for target in source.applies_to:
            assert target in decks.builtin() or target in interpretations.SYSTEMS, target


def test_every_source_records_where_its_text_came_from():
    for source in SOURCES.values():
        record = source.source
        assert record["scan"].startswith("https://"), source.id
        assert "ublic domain" in record["copyright"], source.id
        assert record["transcription"], source.id
        assert source.credit().startswith(record["author"]), source.id


def _ids(deck: str) -> set[str]:
    return {item["id"] for item in decks.get(deck).items}


def test_waite_interprets_every_tarot_card():
    waite = SOURCES["waite"]
    assert set(waite.items) == _ids("tarot")
    for card, entry in waite.items.items():
        assert entry["meaning"], card
        # Waite gives no reversed meaning for the Two of Cups, and says so by omission.
        assert ("reversed" in entry) == (card != "cups-2"), card
        if card.startswith("major"):
            assert "picture" not in entry and "additional" not in entry, card
        else:
            assert entry["picture"] and entry["additional"], card


def test_foli_interprets_every_card_and_notes_the_jokers():
    foli = SOURCES["foli"]
    jokers = {"joker-red", "joker-black"}
    assert set(foli.items) == _ids("cards-jokers") == _ids("cards") | jokers
    # The jokers' entries are the package's note, never Foli's text, and only they have one.
    noted = {card for card, entry in foli.items.items() if "note" in entry}
    assert noted == jokers
    assert all(set(foli.items[card]) == {"note"} for card in jokers)
    assert foli.fields["note"].startswith("Not Foli's")
    selected = {card for card, entry in foli.items.items() if "selected_pack" in entry}
    # The selected pack of thirty-two: sevens to aces.
    ranks = {"7", "8", "9", "10", "jack", "queen", "king", "ace"}
    assert selected == {card for card in foli.items if card.split("-")[1] in ranks}
    assert all("selected_pack_reversed" in foli.items[card] for card in selected)


def test_legge_has_the_text_of_every_hexagram():
    legge = SOURCES["legge"]
    assert set(legge.items) == {str(number) for number in range(1, 65)}
    for number, entry in legge.items.items():
        assert entry["judgement"], number
        assert len(entry["lines"]) == (7 if number in ("1", "2") else 6), number


def test_each_hexagram_text_opens_with_its_paragraphs_in_order():
    ordinals = ["first", "second", "third", "fourth", "fifth", "sixth|topmost"]
    for number, entry in SOURCES["legge"].items.items():
        for ordinal, line in zip(ordinals, entry["lines"], strict=False):
            # Legge varies the opening ("The first line", "From the first line",
            # "(To the subject of) the fourth line"), but names the line early.
            assert re.search(rf"\b({ordinal})\b", line[:45]), (number, line[:45])


def test_legge_names_each_hexagram_as_his_contents_do():
    legge = SOURCES["legge"]
    for hexagram in casting.hexagrams():
        name = "Khan" if hexagram["number"] == 29 else hexagram["legge"]
        if hexagram["number"] == 52:
            continue  # king Wăn's paragraph on Kăn does not name it
        assert name in legge.items[str(hexagram["number"])]["judgement"], hexagram["number"]


def test_hartmann_signifies_every_figure():
    hartmann = SOURCES["hartmann"]
    figures = {figure["id"]: figure["name"] for figure in casting.figures()}
    assert set(hartmann.items) == set(figures)
    for figure, entry in hartmann.items.items():
        assert entry["signification"].startswith(figures[figure].split()[0]), figure
    assert hartmann.general


def test_no_transcription_markup_or_ocr_residue_is_left():
    for source in SOURCES.values():
        for item, entry in source.items.items():
            texts = entry["lines"] if "lines" in entry else []
            texts += [value for value in entry.values() if isinstance(value, str)]
            for text in texts:
                assert not re.search(r"\{\{|\}\}|''|\s[,.;:]|\s{2}|­|\[\w*\]", text), (
                    source.id,
                    item,
                    text,
                )


@pytest.mark.parametrize(
    ("source", "item", "field", "printed"),
    [
        # Each was read off the scan where the transcription or OCR differed.
        ("waite", "cups-3", "additional", "Unexpected advancement for a military man."),
        ("waite", "major-20", "reversed", "Weakness, pusillanimity; simplicity;"),
        ("waite", "major-20", "meaning", "total loss though lawsuit"),  # Waite's misprint
        ("legge", "17", 1, "if he be firm and correct, there will be good fortune"),
        ("legge", "29", "judgement", "the mind is penetrating"),
        ("legge", "6", 5, "contending;—and with great good fortune"),
        ("legge", "36", 5, "the count of *K*î fulfilled"),
        ("legge", "46", 4, "mount *Kh*î."),
        ("legge", "63", 3, "Kâo ℨung who attacked the Demon region"),
        ("legge", "45", 5, "great, long-continued, and firmly correct"),
        ("hartmann", "acquisitio", "signification", "and it number 7."),  # as printed
        ("foli", "clubs-ace", "selected_pack_reversed", "a tiresome correspondence."),
    ],
)
def test_the_text_is_as_printed(source, item, field, printed):
    entry = SOURCES[source].items[item]
    text = entry["lines"][field - 1] if isinstance(field, int) else entry[field]
    assert printed in text


# --- The tools -------------------------------------------------------------


def test_interpret_does_not_change_what_is_drawn():
    plain = draws.deal(SEED, deck="tarot", count=10)
    interpreted = draws.deal(SEED, deck="tarot", count=10, interpret=True)
    for value in interpreted["values"]:
        del value["interpretation"]
    del interpreted["sources"]
    assert interpreted == plain


def test_a_deal_carries_each_cards_text_and_credits_the_book():
    result = draws.deal(SEED, deck="tarot", count=3, interpret=True)
    for value in result["values"]:
        assert value["interpretation"]["waite"] == SOURCES["waite"].items[value["id"]]
    assert result["sources"]["waite"]["credit"].startswith("Arthur Edward Waite")


def test_a_joker_carries_the_note_in_a_draw_and_a_lookup_alike():
    result = draws.seeded_random(SEED, "choice", deck="cards-jokers", count=200, interpret=True)
    jokers = [value for value in result["values"] if value["id"].startswith("joker")]
    assert jokers
    for value in jokers:
        looked_up = interpretations.interpret("cards-jokers", value["id"])["interpretations"]
        assert value["interpretation"] == looked_up == {"foli": SOURCES["foli"].items[value["id"]]}


def test_secure_random_interprets_too():
    result = draws.secure_random("deal", deck="cards", count=5, interpret=True)
    assert all(value["interpretation"]["foli"]["meaning"] for value in result["values"])


@pytest.mark.parametrize(
    ("arguments", "code"),
    [
        ({"deck": "runes"}, "interpretation-unavailable"),
        ({"deck": "d6"}, "interpretation-unavailable"),
        ({"items": ["a", "b"]}, "interpretation-needs-deck"),
        ({"low": 1, "high": 6}, "interpretation-needs-deck"),
        ({"deck": "ogham"}, "deck-unknown"),
    ],
)
def test_interpret_is_refused_where_there_is_nothing_to_say(arguments, code):
    with pytest.raises(DivinationError) as raised:
        draws.deal(SEED, interpret=True, **arguments)
    assert raised.value.code == code


def test_an_iching_cast_reads_the_judgements_and_the_changing_lines():
    casts = draws.cast(SEED, "iching-yarrow", count=20, interpret=True)
    assert set(casts["sources"]) == {"legge"}
    for cast in casts["values"]:
        text = SOURCES["legge"].items[str(cast["primary"]["number"])]
        reading = cast["primary"]["interpretation"]["legge"]
        assert reading["judgement"] == text["judgement"]
        assert list(reading["changing_lines"]) == [str(line) for line in cast["changing"]]
        for line, words in reading["changing_lines"].items():
            assert words == text["lines"][int(line) - 1]
        if cast["relating"] is not None:
            relating = SOURCES["legge"].items[str(cast["relating"]["number"])]
            assert cast["relating"]["interpretation"]["legge"] == {
                "judgement": relating["judgement"]
            }


def test_all_six_lines_changing_in_khien_reads_the_seventh_paragraph(monkeypatch):
    cast = {
        "changing": [1, 2, 3, 4, 5, 6],
        "primary": {"number": 1},
        "relating": {"number": 2},
    }
    draws._interpret_cast(cast, [SOURCES["legge"]])
    reading = cast["primary"]["interpretation"]["legge"]
    assert reading["all_lines"] == SOURCES["legge"].items["1"]["lines"][6]


def test_a_geomantic_chart_signifies_every_figure():
    chart = draws.cast(SEED, "geomancy", interpret=True)["values"][0]
    figures = chart["mothers"] + chart["daughters"] + chart["nieces"]
    figures += [chart[key] for key in ("right_witness", "left_witness", "judge", "reconciler")]
    for figure in figures:
        expected = SOURCES["hartmann"].items[figure["id"]]
        assert figure["interpretation"] == {"hartmann": expected}
    assert all("interpretation" not in row for row in chart["rows"])


def test_the_lookup():
    found = interpretations.interpret("iching", "15")
    assert found["interpretations"]["legge"]["judgement"].startswith("*Kh*ien indicates")
    assert set(interpretations.interpret("tarot")["sources"]) == {"waite"}
    with pytest.raises(DivinationError) as raised:
        interpretations.interpret("tarot", "major-99")
    assert raised.value.code == "interpretation-item-unknown"
    with pytest.raises(DivinationError) as raised:
        interpretations.interpret("runes")
    assert raised.value.code == "interpretation-unavailable"


def test_list_decks_names_the_books():
    listed = {deck["id"]: deck["interpretations"] for deck in draws.list_decks()["decks"]}
    assert listed["runes"] == [] and listed["d6"] == []
    assert listed["tarot"][0].startswith("Arthur Edward Waite")
    assert listed["cards"] == listed["cards-jokers"]
