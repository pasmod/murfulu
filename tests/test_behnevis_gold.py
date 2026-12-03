"""The automatic Behnevis measured against the linguist's own examples.

``murfulu.behnevis.gold`` compares a line of the linguist's with the
system's, word by word; tested on hand-made lines, so no model is needed.
The set itself, ``rules/behnevis_gold.yaml``, is checked for its shape.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from murfulu.behnevis import gold, gold_read, writing


@pytest.mark.parametrize(
    ("linguist", "system", "verdict"),
    [
        ("ast", "ast", None),
        ("ast", "Est", "reading"),
        ("Golé", "Gel", "reading"),  # another word first, the ezafe second
        ("sine", "سینه", "reading"),  # no reading: the Persian stood
        ("Golé", "Gol", "ezafe"),
        ("bālāyé", "bālāy", "ezafe"),  # the ی read, the ezafe not
        ("Xāneyé", "Xāne", "ezafe"),
        ("Del", "del", "capital"),
        ("Ketābí", "Ketābi", "rule"),  # rule 18
        ("Xāneyé", "Xāneé", "rule"),  # the book has both (L56)
    ],
)
def test_one_word_gets_one_verdict(linguist: str, system: str, verdict: str | None):
    assert gold.pair(linguist, system) == verdict


def test_a_line_is_compared_word_by_word_without_punctuation():
    compared = gold.compare(
        "Mardí, ke āmad, Barādaré man ast.", "Mardi, ke Āmad, Barādar man Est."
    )
    assert [(w, v) for w, v, _ in compared.gold if v] == [
        ("Mardí", "rule"),
        ("āmad", "capital"),
        ("Barādaré", "ezafe"),
        ("ast", "reading"),
    ]
    counts = compared.counts()
    assert (counts["words"], counts["same"]) == (6, 2)
    # The system's line as written, punctuation kept, each word's verdict.
    assert compared.system[0] == ("Mardi,", "rule")
    assert compared.system[1] == ("ke", None)


def test_words_cut_differently_are_one_joining_difference():
    compared = gold.compare("Azānjāke u bimār bud.", "Az ānjā ke u bimār bud.")
    assert compared.gold[0] == ("Azānjāke", "joining", True)
    assert [v for _, v in compared.system[:3]] == ["joining"] * 3
    assert compared.differences() == [("Azānjāke", "Az ānjā ke", "joining")]
    two = gold.compare("Be man begu", "Beman begu")
    assert two.differences() == [("Be man", "Beman", "joining")]


def test_the_glottal_signs_count_as_one_and_slips_are_not_counted():
    assert gold.compare("baʿd az", "baˈd az").counts()["same"] == 2
    assert gold.compare("Sā'atí", "Sāˈatí").counts()["same"] == 1
    compared = gold.compare("Bārf bārid", "Barf bārid", unsure=["Bārf"])
    assert compared.counts()["words"] == 1 and compared.counts()["same"] == 1


def test_an_arabic_word_and_a_missing_word():
    compared = gold.compare("qāla rasul", "qal rasul", arabic=["qāla"])
    assert compared.gold[0][1] == "arabic"
    compared = gold.compare("Man in Kārrā", "Man in")
    assert compared.gold[2][1] == "rule"


def test_the_ezafe_missing_is_counted_whatever_else_differs():
    compared = gold.compare("Golé zibā, Šahré bozorg", "Gel zibā, Šahr Bazrag")
    assert compared.gold[0][1] == "reading"  # the word's one verdict
    assert gold.ezafe_missing(compared) == 2


def test_totals_give_the_share_of_words_the_same():
    found = gold.totals(
        [gold.compare("Golé zibā", "Gol zibā"), gold.compare("Del raft", "Del raft")]
    )
    assert (found["words"], found["same"], found["share"]) == (4, 3, 0.75)
    assert found["lines_same"] == 1 and found["differ"]["ezafe"] == 1


def test_the_system_line_in_any_state_of_the_system():
    words: list[dict[str, Any]] = [
        {"fa": "کتاب", "s": "کتاب", "auto": {"latin": "Ketāb"}},
        {"fa": "را", "s": "را", "auto": {"latin": "rā"}, "after": "،"},
        {"fa": "سینۀ", "s": "سینۀ"},
    ]
    assert gold_read.system_line({"words": words}) == "Ketāb rā، سینۀ"
    assert gold_read.system_line({"words": words, "written": "Ketābrā"}) == "Ketābrā"


def test_the_set_has_the_shape_the_measure_needs():
    version, entries = gold.load()
    raw = yaml.safe_load(writing.RULES.read_text(encoding="utf-8"))
    assert version == raw["book_version"]  # the writing rules' book
    assert len({e.id for e in entries}) == len(entries)
    for entry in entries:
        assert entry.behnevis and all(line.strip() for line in entry.behnevis)
        assert entry.rule.isdigit()
        if entry.verse:
            assert entry.fa is None and entry.units
            assert len(entry.behnevis) == 2 * len(entry.units)  # two halves each
        else:
            assert entry.fa and entry.persian in ("book", "reconstructed")
            assert not set("َُِ") & set("".join(entry.fa))  # no vowels
        for word in entry.unsure:
            assert word in " ".join(entry.behnevis)
