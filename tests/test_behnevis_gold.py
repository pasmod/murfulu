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


def test_his_rulings_correct_his_examples_and_keep_the_book():
    """L58, L59 and L60 (2026-12-05): as he ruled them.

    ``behnevis`` is the line as ruled and is what is compared; ``book`` keeps
    the book's letters, and only a capital or a join differs between them.
    17 lines in version 12; «نسخه ۲» writes 12 of them as ruled itself, so
    5 are left (zendegi mikoni, edāme dād, dard mikonad: the nām of a
    compound verb that L60 writes with a capital).
    """
    _, entries = gold.load()
    ruled = [entry for entry in entries if set(entry.ruled) & {"L58", "L59", "L60"}]
    assert {entry.id for entry in ruled} == {
        "r23-060",
        "r23-063",
        "r23-065",
        "r23-085",
        "r23-086",
    }
    for entry in ruled:
        assert entry.book is not None and entry.book != entry.behnevis
        book, ruled_line = entry.book[0], entry.behnevis[0]
        assert book.lower().replace(" ", "") == ruled_line.lower().replace(" ", "")
    by_id = {entry.id: entry for entry in entries}
    assert by_id["r18-028"].behnevis == ("Beman begu, Tanhāyi čegune ast.",)
    assert by_id["r18-012"].behnevis == ("Hafteí se Ruz Kār mikonam.",)
    assert by_id["r18-014"].behnevis == ("Metrí dah Yoro.",)  # «نسخه ۲»'s letters
    assert by_id["r23-065"].behnevis == ("Bāānke xaste bud, be Kāraš Edāme dād.",)
    assert by_id["r23-085"].behnevis[0].startswith("Saram Dard mikonad")
    # Not the nām of a compound verb, so L60 does not reach it (L69).
    assert by_id["r22-058"].book is None


def test_withdrawn_questions_correct_his_examples_by_his_own_rules():
    """2026-12-06: L63, L64 and L67's point 7, settled by rules 18, 12 and 3.

    8 words of 5 entries then; ``book`` keeps his letters. «نسخه ۲» writes ˈ
    itself and the vocative apart, so only L63's -í of rule 18's list is
    left, in 2 entries. L65 corrects nothing: rules 21 and 23 write «az in
    Ruy» apart, as he did.
    """
    _, entries = gold.load()
    by_id = {entry.id: entry for entry in entries}
    later = {entry.id for entry in entries if set(entry.ruled) & {"L63", "L64", "L67"}}
    # «نسخه ۲» writes ˈ itself (L67's point 7) and the vocative apart (L64's
    # corrections undone): only rule 18's list still corrects his examples.
    assert later == {"r19-046", "r24-hafez"}
    for entry_id in later:
        assert by_id[entry_id].book is not None
        assert by_id[entry_id].book != by_id[entry_id].behnevis
    assert "xeylí parišān" in by_id["r19-046"].behnevis[0]
    assert by_id["r23-082"].behnevis[0].startswith("Ey ke az")
    assert "basí Gardeš" in by_id["r24-hafez"].behnevis[5]
    assert "ey Del!" in by_id["r24-hafez"].behnevis[6]
    assert "ey Dust," in by_id["r24-saadi"].behnevis[2]
    assert by_id["r24-saadi"].behnevis[6].startswith("Saˈdiyā")
    assert "Šāˈeré" in by_id["r19-041"].behnevis[0]
    assert by_id["r23-083"].book is None  # «az in Ruy», as the rules write it


#: The numerals a counted noun follows in his prose examples.
NUMERALS = {"yek", "do", "se", "panj", "dah", "bist", "sad", "hezār"}


def test_no_prose_example_writes_a_counted_noun_small():
    """L59: a nām is always written with a capital, also after a numeral.

    Checked over every prose line, not only the ones his question listed: the
    list was built from where the system disagreed, and a noun the bank lacks
    (yuro) was small on both sides.
    """
    _, entries = gold.load()
    small = []
    # The poems are left out: in «čun Bolbol hezār ārad» a verb follows it.
    for entry in (e for e in entries if not e.id.startswith("r24-")):
        words = [w.strip(".,!?;:") for line in entry.behnevis for w in line.split()]
        small += [
            (entry.id, before, word)
            for before, word in zip(words, words[1:], strict=False)
            if before.lower() in NUMERALS
            and word
            and word not in NUMERALS
            and word[0].islower()
        ]
    assert small == []
