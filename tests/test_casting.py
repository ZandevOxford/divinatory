"""Casting: the I Ching by yarrow stalks and coins, and geomancy."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path

import pytest

from divinatory import casting, draws
from divinatory.errors import DivinationError

SEED = "d1v1nat10n"


def casts(method: str, total: int) -> list[dict]:
    """``total`` casts of ``method``, across as many calls as the limit needs."""
    found: list[dict] = []
    while len(found) < total:
        count = min(draws.MAX_CASTS, total - len(found))
        found += draws.cast(SEED, method, offset=len(found), count=count)["values"]
    return found


def numbers(cast: dict) -> tuple:
    relating = cast["relating"] and cast["relating"]["number"]
    return [line["value"] for line in cast["lines"]], cast["primary"]["number"], relating


# --- Known outputs ---------------------------------------------------------
#
# Part of the v1 contract: the order of every draw within a cast decides it.
# Generated once and committed; a failure is a version change.


def test_known_yarrow_casts():
    values = draws.cast(SEED, "iching-yarrow", count=3)["values"]
    assert [numbers(cast) for cast in values] == KNOWN_YARROW
    assert values[0]["lines"][0]["changes"] == [
        {"stalks": 49, "left": 21, "right": 28, "left_remainder": 1, "right_remainder": 3,
         "set_aside": 5},
        {"stalks": 44, "left": 17, "right": 27, "left_remainder": 1, "right_remainder": 2,
         "set_aside": 4},
        {"stalks": 40, "left": 20, "right": 20, "left_remainder": 4, "right_remainder": 3,
         "set_aside": 8},
    ]  # fmt: skip


def test_known_coin_casts():
    values = draws.cast(SEED, "iching-coins", count=3)["values"]
    assert [numbers(cast) for cast in values] == KNOWN_COINS
    assert [line["coins"] for line in values[0]["lines"][:2]] == KNOWN_FIRST_COINS


def test_known_geomancy_cast():
    (chart,) = draws.cast(SEED, "geomancy")["values"]
    assert [row["marks"] for row in chart["rows"]] == KNOWN_MARKS
    names = [figure["id"] for figure in chart["mothers"] + chart["daughters"] + chart["nieces"]]
    names += [chart[key]["id"] for key in ("right_witness", "left_witness", "judge", "reconciler")]
    assert names == KNOWN_CHART


# --- I Ching ---------------------------------------------------------------


@pytest.mark.parametrize("method", ["iching-yarrow", "iching-coins"])
def test_hexagrams_follow_from_the_lines(method):
    by_number = {hexagram["number"]: hexagram for hexagram in casting.hexagrams()}
    for cast in casts(method, 100):
        lines = cast["lines"]
        assert [line["position"] for line in lines] == [1, 2, 3, 4, 5, 6]
        primary = "".join("1" if line["value"] in (7, 9) else "0" for line in lines)
        assert by_number[cast["primary"]["number"]]["lines"] == primary
        assert cast["changing"] == [line["position"] for line in lines if line["value"] in (6, 9)]
        if not cast["changing"]:
            assert cast["relating"] is None
            continue
        relating = "".join("0" if line["value"] == 9 else "1" if line["value"] == 6 else bit
                           for line, bit in zip(lines, primary, strict=True))  # fmt: skip
        assert by_number[cast["relating"]["number"]]["lines"] == relating


def test_yarrow_working_adds_up():
    for cast in casts("iching-yarrow", 50):
        for line in cast["lines"]:
            stalks = casting.YARROW_STALKS
            for change in line["changes"]:
                assert change["stalks"] == stalks == change["left"] + change["right"]
                assert change["left"] >= 1 and change["right"] >= 2
                assert (change["left"] - change["left_remainder"]) % 4 == 0
                assert (change["right"] - 1 - change["right_remainder"]) % 4 == 0
                assert 1 <= change["left_remainder"] <= 4 and 1 <= change["right_remainder"] <= 4
                assert (
                    change["set_aside"] == 1 + change["left_remainder"] + change["right_remainder"]
                )
                stalks -= change["set_aside"]
            assert line["remaining"] == stalks == 4 * line["value"]


def test_coin_lines_sum_their_faces():
    for cast in casts("iching-coins", 50):
        for line in cast["lines"]:
            assert line["value"] == sum(3 if face == "heads" else 2 for face in line["coins"])


def _yarrow_odds() -> dict[int, Fraction]:
    """The exact odds of each line under the documented split: each stalk left or right evenly."""

    def remainder(n):
        return (n - 1) % 4 + 1

    stalks = {casting.YARROW_STALKS: Fraction(1)}
    for _ in range(3):
        after: dict[int, Fraction] = Counter()
        for n, p in stalks.items():
            splits = range(1, n - 1)
            total = sum(comb(n, left) for left in splits)
            for left in splits:
                kept = n - 1 - remainder(left) - remainder(n - left - 1)
                after[kept] += p * Fraction(comb(n, left), total)
        stalks = after
    return {n // 4: p for n, p in stalks.items()}


def test_the_yarrow_split_gives_the_classical_odds():
    """The claim in the module docstring: within 2 parts in 100,000 of 1, 5, 7, 3 in 16."""
    classical = {6: Fraction(1, 16), 7: Fraction(5, 16), 8: Fraction(7, 16), 9: Fraction(3, 16)}
    for value, p in _yarrow_odds().items():
        assert abs(p - classical[value]) < Fraction(2, 100_000)


@pytest.mark.parametrize(
    ("method", "odds"),
    [
        ("iching-yarrow", {6: 1 / 16, 7: 5 / 16, 8: 7 / 16, 9: 3 / 16}),
        ("iching-coins", {6: 1 / 8, 7: 3 / 8, 8: 3 / 8, 9: 1 / 8}),
    ],
)
def test_lines_come_at_their_odds(method, odds):
    """Within five standard deviations over 6,000 lines."""
    lines = Counter(line["value"] for cast in casts(method, 1000) for line in cast["lines"])
    total = lines.total()
    for value, p in odds.items():
        assert abs(lines[value] - total * p) < 5 * (total * p * (1 - p)) ** 0.5, value


def test_the_hexagram_data():
    found = casting.hexagrams()
    assert [hexagram["number"] for hexagram in found] == list(range(1, 65))
    assert len({hexagram["lines"] for hexagram in found}) == 64
    # Unicode encodes the hexagrams in King Wen order, which checks every number.
    assert all(hexagram["glyph"] == chr(0x4DC0 + hexagram["number"] - 1) for hexagram in found)
    by_number = {hexagram["number"]: hexagram for hexagram in found}
    assert by_number[1]["lines"] == "111111" and by_number[2]["lines"] == "000000"
    assert by_number[63]["lines"] == "101010" and by_number[64]["lines"] == "010101"
    assert (by_number[11]["lower"]["english"], by_number[11]["upper"]["english"]) == (
        "Heaven",
        "Earth",
    )
    assert (by_number[1]["name"], by_number[1]["legge"]) == ("乾", "*Kh*ien")
    # Legge tells these apart only by an italic letter, which must survive.
    assert by_number[51]["legge"] == "*K*ăn" and by_number[52]["legge"] == "Kăn"
    assert len({hexagram["name"] for hexagram in found}) == 64


def test_a_doubled_trigram_names_its_hexagram():
    for hexagram in casting.hexagrams():
        if hexagram["lower"] == hexagram["upper"]:
            assert hexagram["name"] == hexagram["lower"]["name"], hexagram["number"]
            assert hexagram["english"] == hexagram["lower"]["english"], hexagram["number"]


# --- Geomancy --------------------------------------------------------------


def _add(first, second):
    return [1 if (a + b) % 2 else 2 for a, b in zip(first, second, strict=True)]


def test_the_shield_chart_follows_from_the_rows():
    for chart in casts("geomancy", 100):
        points = [row["points"] for row in chart["rows"]]
        assert [row["row"] for row in chart["rows"]] == list(range(1, 17))
        for row in chart["rows"]:
            assert casting.MARKS_LOW <= row["marks"] <= casting.MARKS_HIGH
            assert row["points"] == (1 if row["marks"] % 2 else 2)
        mothers = [figure["points"] for figure in chart["mothers"]]
        assert mothers == [points[0:4], points[4:8], points[8:12], points[12:16]]
        daughters = [figure["points"] for figure in chart["daughters"]]
        assert daughters == [[mother[rank] for mother in mothers] for rank in range(4)]
        nieces = [figure["points"] for figure in chart["nieces"]]
        assert nieces == [
            _add(mothers[0], mothers[1]),
            _add(mothers[2], mothers[3]),
            _add(daughters[0], daughters[1]),
            _add(daughters[2], daughters[3]),
        ]
        assert chart["right_witness"]["points"] == _add(nieces[0], nieces[1])
        assert chart["left_witness"]["points"] == _add(nieces[2], nieces[3])
        judge = chart["judge"]["points"]
        assert judge == _add(chart["right_witness"]["points"], chart["left_witness"]["points"])
        assert chart["reconciler"]["points"] == _add(judge, mothers[0])
        # A Judge always has an even number of points: one of the eight such figures.
        assert sum(judge) % 2 == 0


def test_the_figure_data():
    found = casting.figures()
    assert len(found) == 16
    assert len({tuple(figure["points"]) for figure in found}) == 16
    by_id = {figure["id"]: figure for figure in found}
    assert by_id["via"]["points"] == [1, 1, 1, 1]
    assert by_id["populus"]["points"] == [2, 2, 2, 2]
    assert by_id["puella"]["points"] == [1, 2, 1, 1]
    assert by_id["puer"]["points"] == [1, 1, 2, 1]


# --- Streams ---------------------------------------------------------------


@pytest.mark.parametrize("method", list(casting.METHODS))
def test_casts_continue_from_next_offset(method):
    whole = draws.cast(SEED, method, count=5)
    first = draws.cast(SEED, method, count=2)
    rest = draws.cast(SEED, method, offset=first["next_offset"], count=3)
    assert first["values"] + rest["values"] == whole["values"]
    assert whole["next_offset"] == 5 and whole["algorithm"] == "v1"


def test_methods_draw_from_separate_streams():
    yarrow = casts("iching-yarrow", 5)
    coins = casts("iching-coins", 5)
    assert [numbers(cast)[1:] for cast in yarrow] != [numbers(cast)[1:] for cast in coins]


@pytest.mark.parametrize(
    ("call", "code"),
    [
        (lambda: draws.cast(SEED, "tea-leaves"), "method-unknown"),
        (lambda: draws.cast(SEED, "geomancy", count=draws.MAX_CASTS + 1), "count-too-large"),
        (lambda: draws.cast(SEED, "geomancy", count=0), "not-positive"),
        (lambda: draws.cast(SEED, "geomancy", offset=-1), "negative"),
        (lambda: draws.cast(7, "geomancy"), "seed-not-a-string"),
    ],
)
def test_refusals(call, code):
    with pytest.raises(DivinationError) as caught:
        call()
    assert caught.value.code == code


# Known outputs, referred to above.
KNOWN_YARROW = [
    ([8, 8, 8, 8, 7, 9], 20, 8),
    ([7, 8, 9, 9, 7, 9], 13, 3),
    ([9, 8, 7, 7, 8, 8], 55, 62),
]
KNOWN_COINS = [
    ([8, 8, 7, 9, 7, 7], 33, 53),
    ([8, 7, 7, 7, 7, 8], 28, None),
    ([6, 7, 7, 9, 7, 7], 44, 9),
]
KNOWN_FIRST_COINS = [["heads", "tails", "heads"], ["heads", "heads", "tails"]]
KNOWN_MARKS = [23, 11, 20, 25, 12, 23, 25, 16, 18, 19, 21, 19, 18, 15, 21, 20]
KNOWN_CHART = [
    "puer",
    "conjunctio",
    "caput-draconis",
    "conjunctio",
    "laetitia",
    "via",
    "caput-draconis",
    "amissio",
    "puella",
    "tristitia",
    "caput-draconis",
    "puer",
    "amissio",
    "amissio",
    "populus",
    "puer",
]


# --- The hand-written page -------------------------------------------------
#
# docs/decks.md documents the casting methods by hand; these catch it falling
# behind the data and the methods.

PAGE = Path(__file__).resolve().parents[1] / "docs" / "decks.md"


def _page_rows() -> list[str]:
    return PAGE.read_text(encoding="utf-8").splitlines()


def test_the_page_has_a_section_for_every_method():
    headings = [line for line in _page_rows() if line.startswith("### ")]
    for name in casting.METHODS:
        assert any(f"`{name}`" in heading for heading in headings), name


def test_the_page_lists_every_hexagram_as_the_data_has_it():
    rows = _page_rows()
    for hexagram in casting.hexagrams():
        cells = (hexagram["number"], hexagram["glyph"], hexagram["name"], hexagram["pinyin"],
                 hexagram["legge"], hexagram["english"],
                 hexagram["lower"]["english"], hexagram["upper"]["english"])  # fmt: skip
        assert "| " + " | ".join(map(str, cells)) + " |" in rows, hexagram["number"]


def test_the_page_lists_every_figure_as_the_data_has_it():
    rows = _page_rows()
    dots = {1: "•", 2: "• •"}
    for figure in casting.figures():
        cells = [figure["name"], figure["english"], f"`{figure['id']}`"]
        cells += [dots[point] for point in figure["points"]]
        assert "| " + " | ".join(cells) + " |" in rows, figure["id"]
