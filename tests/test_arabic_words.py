"""Word formation leaves Arabic words alone (rules/arabic_words.yaml).

The linguist's ruling of 2026-12-12: Behnevis handles Arabic loanwords, word
formation does not deal with Arabic words at all. The bank has no origin
field, so a word counts as Arabic only where the data marks it: a letter
Persian writes only in Arabic words, or Dehkhoda's «از ع» tag at the head of
its definition. Asked in one place, murfulu.lexicon.bank, which every
word-formation path goes through.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from murfulu.generation import bases_of
from murfulu.lexicon import arabic, bank
from murfulu.lexicon.categories import UnmappableCategoryError
from murfulu.lexicon.entries import Reading

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / "rules"


def _reading(
    spelling: str,
    *groups: str,
    latin: str = "x",
    definition: str | None = None,
    category: str | None = "اسم ذات",
    **more: object,
) -> Reading:
    return Reading(
        spelling_fa=spelling,
        spelling_normalized=spelling,
        latin=latin,
        lexicon_categories=(category,),
        bank_groups=groups,
        definition_fa=definition,
        **more,  # type: ignore[arg-type]
    )  # fmt: skip


def test_the_file_sets_the_arabic_only_letters_and_the_tag() -> None:
    words = arabic.load(RULES)
    assert words.letters == frozenset("ثحصضطظع")
    # Persian's own words use these: گذشتن, دروغ, قاشق.
    assert not words.letters & set("ذقغ")
    assert words.tag is not None


@pytest.mark.parametrize(
    ("spelling", "latin", "found"),
    [("حق‌دار", "haqqdār", "ح"), ("بی‌مثلی", "Bimesli", "ث"), ("صف‌شکن", "safšekan", "ص")],
)
def test_an_arabic_letter_keeps_a_word_out_whatever_its_group(
    spelling: str, latin: str, found: str
) -> None:
    mapping = bank.load(RULES)
    word = _reading(spelling, "برنام", latin=latin)
    assert arabic.mark(word, arabic.load(RULES)) == arabic.Mark(arabic.LETTERS, found)
    assert bank.exclusion(word, mapping) == bank.ARABIC
    with pytest.raises(bank.ExcludedFromWordFormationError) as raised:
        bank.word_classes_of(word, mapping)
    assert raised.value.reason == bank.ARABIC
    assert bases_of(word) == []


def test_dehkhodas_tag_at_the_head_keeps_a_word_out() -> None:
    word = _reading("جهالت", "کارنام", latin="Jahālat",
                    definition="(از ع، مص) جهل. نادان بودن.")  # fmt: skip
    assert arabic.mark(word) == arabic.Mark(arabic.DEHKHODA_TAG, "(از ع،")
    assert bank.exclusion(word) == bank.ARABIC
    assert bases_of(word) == []


@pytest.mark.parametrize(
    "definition",
    [
        # «(ع)» after a prophet's name says nothing about the headword.
        "وعده گاه : تا او این شکایت بر موسی (ع) کرد",
        # A second sense tagged Arabic is not the headword's origin.
        "سرنوشت. تقدیر. || (ع اِ) نام گیاهی",
        # At the head of گزیت it names the Arabic form of a non-Arabic word.
        "(معرب آن جزیه است) از لغت های آرامی است",
    ],
)
def test_a_tag_elsewhere_in_the_definition_marks_nothing(definition: str) -> None:
    word = _reading("میقاتگاه", "نام", latin="Miqātgāh", definition=definition)
    assert arabic.mark(word) is None
    assert bank.exclusion(word) is None


@pytest.mark.parametrize(
    ("spelling", "latin", "definition"),
    [
        ("گاث", "Gās", "همان گاه است که به پارسی کنونی بمعنی تخت نامیده میشود. "
         "(ایران باستان ص ۱۵۸۴)"),
        ("ثور واهر", "Suravāhara", "بفارسی هخامنشی بمعنی بهار پرغرور."),
        ("پرثنگا", "Parsangā", "پرثنها (در پارسی باستان: پرسنگ، فرسخ)"),
    ],
)  # fmt: skip
def test_an_old_persian_word_written_with_th_is_not_arabic(
    spelling: str, latin: str, definition: str
) -> None:
    # ث writes the θ of Old Persian; Dehkhoda says so, and that lifts the mark.
    word = _reading(spelling, "نام", latin=latin, definition=definition)
    assert arabic.mark(word) is None
    assert bank.exclusion(word) is None
    assert bank.word_classes_of(word) == ("nam",)


def test_dehkhodas_arabic_tag_still_marks_beside_old_persian() -> None:
    word = _reading("ثبات", "کارنام", latin="Sabāt",
                    definition="(از ع، اِمص) پایداری. در فارسی باستان نیز…")  # fmt: skip
    assert arabic.mark(word) == arabic.Mark(arabic.DEHKHODA_TAG, "(از ع،")


def test_persian_letters_alone_mark_nothing() -> None:
    # ذ, ق and غ are in Persian's own words; an unmarked Arabic word (سفره)
    # stays in word formation until the data marks it (L73, UPSTREAM A23).
    for spelling in ("گذشتن", "دروغ", "قاشق", "سفره"):
        word = _reading(spelling, "نام")
        assert bank.exclusion(word) is None
        assert bank.word_classes_of(word) == ("nam",)


def test_the_linguists_group_is_named_before_the_letters() -> None:
    word = _reading("حساب‌دان", "نام", "وام‌واژه", latin="hesābdān")
    assert bank.exclusion(word) == bank.LOANWORD
    with pytest.raises(bank.ExcludedFromWordFormationError) as raised:
        bank.word_classes_of(word)
    assert raised.value.reason == bank.LOANWORD


def test_an_arabic_verb_offers_no_stems() -> None:
    verb = _reading("طلبیدن", "نابسودکارواژه", latin="talabidan", category="مصدر",
                    past_stem_latin="talabid", present_stem_latin="talab")  # fmt: skip
    assert bases_of(verb) == []


def test_a_snapshot_before_the_bank_is_asked_too() -> None:
    old = _reading("حکیمانه", latin="hakimāne", category="صفت")
    with pytest.raises(UnmappableCategoryError):
        bank.word_classes_of(old)
    assert bases_of(old) == []
    # Without a mark it falls back to its category, as before.
    assert bank.word_classes_of(_reading("دانا", latin="dānā", category="صفت"))


def test_an_empty_set_of_marks_is_the_state_before_the_ruling() -> None:
    # What the measurement compares against: nothing marked, only the group.
    word = _reading("حق‌دار", "برنام", latin="haqqdār")
    assert bank.exclusion(word, words=arabic.ArabicWords()) is None
    assert bank.word_classes_of(word, words=arabic.ArabicWords())


def test_the_loader_refuses_a_letter_that_is_not_one(tmp_path: Path) -> None:
    (tmp_path / arabic.ARABIC_WORDS_FILE).write_text(
        "letters:\n  set: [حح]\n", encoding="utf-8"
    )
    with pytest.raises(arabic.ArabicWordsError, match="single letters"):
        arabic.load(tmp_path)
