"""Old joined spellings read as two words, and a shadda read as a doubled letter.

The Daneshnameh comparison of 2026-12-11 found two faults of the reading
screen's own: بفعل and آنست read as one word (*bafal*, *ānst*) where Behnevis
writes *be Feˈl* and *ān ast*, and امّا read *amā* where the book writes
*ammā*. Hand-made banks and counts; no model and no corpus.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from pathlib import Path
from types import SimpleNamespace

import pytest

from murfulu.behnevis import joined, serve, verbs
from murfulu.behnevis.choice import Answered, ChoiceModel
from murfulu.behnevis.decided import EVERYWHERE, Decided, Decision
from murfulu.behnevis.letters import LetterModel
from murfulu.behnevis.transcribe import (
    DECIDED,
    LETTERS,
    Transcriber,
    Word,
    bank_from,
    key,
)
from murfulu.behnevis.writing import text, write
from murfulu.search import harakat

BANK = {
    "فعل": ("Feˈl",),
    "آن": ("ān",),
    "بهار": ("Bahār",),
    "بها": ("Bahā",),
    "بجای": ("bejāy",),
    "جایی": ("Jāyi",),
    "خدا": ("Xodā",),
    "رفت": ("raft",),
    "برای": ("barāy",),
    "بای": ("bāy",),
    "ایشان": ("išān",),
}
FUNCTIONS = {"آن": ("ān",), "این": ("in",), "است": ("ast",)}
COUNTS = {
    "فعل": 3062,
    "بفعل": 120,
    "آن": 240_533,
    "آنست": 6588,
    "جایی": 3815,
    "نکته": 15,
    "بجایی": 247,
    "بها": 2441,
    "بهای": 855,
    "هار": 52,
    "بهار": 8912,
    "الله": 44_414,
    "بالله": 2017,
    "رنگی": 20,
    "برنگی": 1,
    "کن": 37_855,
    "بکن": 1882,
    "نشسته": 4521,
    "بنشسته": 507,
    "دین": 19_175,
    "بدین": 900,
    "گوید": 5000,
    "بگوید": 100,
    "خدا": 50_000,
    "خداست": 900,
    "رفت": 30_000,
    "رفتست": 300,
    "برای": 100_000,
    "رایت": 2228,
    "برایت": 102,
    "بای": 500,
    "ایشان": 30_655,
    "بایشان": 768,
}
FINITE = {"بکن", "گوید", "رفت", "رفتست"}
PARTICIPLES = {"نشسته"}


def _split(
    written: str,
    *,
    counts: Mapping[str, int] | None = COUNTS,
    finite: Callable[[str], bool] = FINITE.__contains__,
) -> joined.Split | None:
    return joined.split(
        written,
        key(written),
        bank=BANK,
        functions=FUNCTIONS,
        finite=finite,
        participle=PARTICIPLES.__contains__,
        counts=counts,
        key=key,
    )


def test_be_joined_to_a_noun_is_split_where_the_corpus_writes_the_noun_alone():
    assert _split("بفعل") == joined.Split("فعل", "be")
    # The signs on the ب stay with it; the rest starts at its own letter.
    assert _split("بِفعل") == joined.Split("فعل", "be")
    # Nothing is split without the counts beside the model.
    assert _split("بفعل", counts=None) is None


def test_the_copula_joined_to_the_word_before_is_split():
    assert _split("آنست") == joined.Split("آن", "ast")
    assert _split("آنست").before is False and _split("بفعل").before is True
    # After a vowel letter ست is today's spelling too; a perfect stays whole.
    assert _split("خداست") is None
    assert _split("رفتست") is None


@pytest.mark.parametrize(
    ("written", "why"),
    [
        ("بهار", "the bank holds the word whole"),
        ("بجای", "the bank holds the be- word whole"),
        ("بهای", "a bank word and the ending ی"),
        ("برایت", "a frequent bank word and a joined pronoun"),
        ("بالله", "the Arabic bi- and the article"),
        ("بکن", "a finite verb with the prefix be-"),
        ("بگوید", "the rest is a finite verb"),
        ("بنشسته", "be- before a past participle"),
        ("بدین", "«د» and a pronoun: bedin"),
        ("برنگی", "the rest is no known word and written fewer than 25 times"),
        ("بنکته", "the joined spelling is not counted: up to four times, as often"),
    ],
)
def test_what_is_never_split(written: str, why: str):
    assert _split(written) is None, why


def test_a_be_word_with_an_ending_is_be_and_the_rest():
    # بجای is the bank's bejāy, but بجایی is far more often «به» + جایی.
    assert _split("بجایی") == joined.Split("جایی", "be")
    # بای + شان would read too much into a short ending: ایشان is far more
    # frequent than بای, so بایشان is «به» + ایشان.
    assert _split("بایشان") == joined.Split("ایشان", "be")


def test_the_writing_rules_write_the_split_word_as_two():
    split_be = {"part": "be", "fa": "فعل", "spelling": "فعل", "latin": "Feˈl"}
    pieces = write([("بفعل", "", "بفعل", "be Feˈl", split_be)], start=False)
    assert text(pieces) == "be Feˈl"
    assert len(pieces) == 1 and pieces[0].fa == "بفعل"
    split_ast = {"part": "ast", "fa": "آن", "spelling": "آن", "latin": "ān"}
    pieces = write([("آنست", "", "آنست", "ān ast", split_ast)], start=False)
    assert text(pieces) == "ān ast"
    # «به» before a pronoun joins it, as rule 12 writes بآن.
    split_pronoun = {"part": "be", "fa": "آن", "spelling": "آن", "latin": "ān"}
    pieces = write([("بآن", "", "بآن", "be ān", split_pronoun)], start=False)
    assert text(pieces) == "beān"


def test_az_in_stays_apart_before_a_word_the_bank_does_not_know():
    # «از این دو علم»: before a numeral or a word of no known class, «این»
    # goes with the noun after it and is not the pronoun *azin*.
    words = [
        ("از", "", "از", "az"),
        ("این", "", "این", "in"),
        ("علم", "", "علم", "alam"),
    ]
    assert text(write(words, start=False)) == "azin alam"
    # Apart; the capital is rule 3b's, a noun after «این».
    assert text(write(words, start=False, classless="علم".__eq__)) == "az in Alam"
    numeral = [("از", "", "از", "az"), ("این", "", "این", "in"), ("دو", "", "دو", "do")]
    assert text(write(numeral, start=False)) == "az in do"


@pytest.mark.parametrize(
    ("written", "reading", "doubled", "mended"),
    [
        ("امّا", "amā", False, "ammā"),
        ("امّا", "ammā", True, "ammā"),
        ("حدّ", "had", False, "hadd"),
        ("دوّم", "Dovom", False, "Dovvom"),
        ("خاصّ", "xās", False, "xāss"),
        ("ماهیّت", "Māhiyat", False, "Māhiyyat"),
        ("معیّن", "moain", False, None),  # the marked letter is read as a vowel
        ("اما", "amā", None, None),  # no shadda: nothing to say
    ],
)
def test_a_shadda_asks_for_the_letter_twice(
    written: str, reading: str, doubled: bool | None, mended: str | None
):
    assert harakat.doubled(written, reading) is doubled
    if doubled is not None:
        assert harakat.double(written, reading) == mended


def test_the_reading_screen_doubles_a_marked_letter():
    pairs = [("حد", "Had"), ("حد", "Hadd")]
    model = Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train(
            [("خانه", "Xāne"), ("مدت", "modat"), ("کمک", "Komak")]
        ),
        choice=ChoiceModel(),
    )
    # The bank offers both and the model cannot choose; the shadda does.
    [word] = model.line("حدّ")
    assert (word.latin, word.confidence) == ("Hadd", 1.0)
    assert model.line("حد")[0].confidence < 0.5  # without the sign: a tie
    # A reading guessed from the letters is mended and keeps its number.
    plain, marked = model.line("مدت")[0], model.line("مدّت")[0]
    assert (plain.latin, plain.source) == ("modat", LETTERS)
    assert (marked.latin, marked.confidence) == ("moddat", plain.confidence)


def test_the_counts_beside_the_model_are_keyed_as_the_model_keys(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    model = tmp_path / "behnevis-v9.json"
    model.write_text("{}", encoding="utf-8")
    monkeypatch.setenv(serve.PATH_VARIABLE, str(model))
    assert serve.counts() is None  # no file beside the model: nothing is split
    table = tmp_path / "behnevis-counts-v9.json"
    table.write_text(
        json.dumps({"سینه": 3, "سینۀ": 3, "فعل": 3062, "بفعل": 4}), encoding="utf-8"
    )
    # Keyed first, then cut: سینه and سینۀ are one spelling, six times.
    assert serve.counts() == {"سینه": 6, "فعل": 3062}
    table.write_text("not json", encoding="utf-8")
    assert serve.counts() is None  # unreadable: the screen still reads


def test_the_reading_screen_reads_and_writes_a_joined_word_as_two(
    monkeypatch: pytest.MonkeyPatch,
):
    pairs = [("فعل", "Feˈl"), ("کرد", "kard")]
    model = Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train([*pairs, ("بلبل", "Bolbol")]),
        choice=ChoiceModel(),
        functions={"به": ("be",), "است": ("ast",)},
    )
    monkeypatch.setattr(serve, "counts", lambda: {"فعل": 3062, "بفعل": 120})
    words = [{"fa": "بفعل", "s": "بفعل"}, {"fa": "کرد", "s": "کرد"}]
    units = [{"kind": "prose", "lines": [{"words": words}]}]
    serve.annotate(units, model)
    auto = words[0]["auto"]
    assert auto["latin"] == "be Feˈl" and auto["split"]["part"] == "be"
    assert auto["candidates"][0][0] == "be Feˈl"
    # The whole word's own reading stays offered last, to undo the split.
    assert auto["candidates"][-1][1] is None and " " not in auto["candidates"][-1][0]
    # A prose line starts a sentence: its first letter is a capital.
    assert units[0]["lines"][0]["written"] == "Be Feˈl kard"


def test_signs_after_the_copula_do_not_hide_it():
    assert _split("آنسْت") == joined.Split("آن", "ast")
    assert _split("آنست‌") == joined.Split("آن", "ast")


def test_a_split_word_names_its_own_words_and_no_others():
    # «به او بایشان»: the text's «به» joins او, the split-off one ایشان. The
    # fold must take away its own «به», not the text's, which is equal to it.
    split = {"part": "be", "fa": "ایشان", "spelling": "ایشان", "latin": "išān"}
    words = [
        ("به", "", "به", "be"),
        ("او", "", "او", "u"),
        ("بایشان", "", "بایشان", "be išān", split),
    ]
    pieces = write(words, start=False)
    assert text(pieces) == "beu beišān"
    assert [p.fa for p in pieces] == ["به", "او", "بایشان"]
    assert pieces[0].joined == [] and [p.fa for p in pieces[1].joined] == ["به"]
    assert pieces[2].joined == []


@pytest.mark.parametrize("number", ["۲", "۲،", "۲٫۵", "12"])
def test_a_numeral_in_digits_keeps_az_in_apart(number: str):
    words = [("از", "", "از", "az"), ("این", "", "این", "in"), (number, "", None, None)]
    assert text(write(words, start=False)).startswith("az in ")


def test_a_decision_and_the_candidates_give_way_to_the_shadda():
    pairs = [("حد", "Had"), ("حد", "Hadd")]
    model = Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train(pairs),
        choice=ChoiceModel.train([Answered("حد", "Had")] * 5),
        decided=Decided.of([Decision("حد", "Had", EVERYWHERE, None, 1)]),
    )
    [word] = model.line("حدّ")
    assert word.latin == "Hadd" and word.source != DECIDED
    # The reading the shadda rules out is no longer offered, so nothing
    # downstream (the metre) can choose it, and the number does not depend
    # on which reading the model had first.
    assert [latin for latin, _ in word.candidates] == ["Hadd"]
    assert word.confidence == 1.0
    assert model.line("حد")[0].latin == "Had"  # without the sign: the decision


def test_metre_and_numbers_see_only_the_readings_the_shadda_allows():
    # معلّم: the bank's moalem is ruled out; the two that double it share
    # what is left, both on one scale, so the metre weighs them fairly.
    pairs = [("معلم", "moalem"), ("معلم", "moallem"), ("معلم", "mollem")]
    model = Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train(pairs),
        choice=ChoiceModel.train(
            [Answered("معلم", "moalem")] * 4
            + [Answered("معلم", "moallem")] * 3
            + [Answered("معلم", "mollem")] * 3
        ),
    )
    [word] = model.line("معلّم")
    numbers = dict(word.candidates)
    assert "moalem" not in numbers
    assert word.latin in ("moallem", "mollem")
    assert sum(n for n in numbers.values() if n is not None) == pytest.approx(1.0)
    assert word.confidence == numbers[word.latin]


def test_a_verb_form_the_shadda_rules_out_is_not_settled_on():
    class Stems:
        rules = SimpleNamespace(prepositions=set(), determiners=set())

        def forms(self, spelling: str) -> list[tuple[str, str]]:
            return [("šod", verbs.FINITE)] if spelling == "شد" else []

        def is_auxiliary(self, spelling: str) -> bool:
            return False

    read = Word("شدّ", "شد", "Šadd", 0.9, "bank", (("Šadd", 0.9),))
    words = [{"fa": "شدّ", "s": "شد", "after": "."}]
    [settled] = verbs.settle(words, ["شد"], [read], Stems(), verse=False)
    assert settled.latin == "Šadd"


def test_the_marked_corpus_rejects_a_reading_only_on_enough_places():
    model = Transcriber(
        bank=bank_from([("شود", "Ševed")]),
        letters=LetterModel.train([("خانه", "Xāne")]),
        choice=ChoiceModel(),
        covered={"شود": (0, 9), "رود": (1, 9), "دارد": (0, 1), "گرد": (424, 6)},
    )
    assert model.rejected("شود")  # 9 marked places, none fits
    assert model.rejected("رود")  # 1 of 10: at most a tenth
    assert not model.rejected("دارد")  # one place says too little
    assert not model.rejected("گرد")
    assert not model.rejected("خانه")  # never marked
