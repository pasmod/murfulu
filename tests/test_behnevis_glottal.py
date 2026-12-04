"""Rule 3 of the Behnevis book: ع and ء written ˈ, placed by murfulu.

karbon's readings write ع as a vowel letter (the vowel it carries, or the
stand-in *a*) and ء as nothing; ``murfulu.behnevis.glottal`` puts the ˈ where
the spelling and the reading's vowels place it, and leaves a place open where
they do not. The rule's own examples (version 1, writing rule 3) come first.
"""

from __future__ import annotations

import time

import pytest

from murfulu.behnevis.glottal import letters, place


def _one(written: str, reading: str) -> tuple[str, str, str]:
    out, places = place(written, reading)
    assert len(places) == 1, places
    return out, places[0].outcome, places[0].why


@pytest.mark.parametrize(
    ("written", "reading", "expected", "where"),
    [
        # Between two vowels.
        ("سؤال", "soāl", "soˈāl", "between_vowels"),
        ("رئیس", "rais", "raˈis", "between_vowels"),
        ("ساعت", "Sāat", "Sāˈat", "between_vowels"),
        ("طبیعی", "tabiai", "tabiˈi", "between_vowels"),
        # After a vowel, before a consonant.
        ("مؤمن", "Momen", "Moˈmen", "before_consonant"),
        ("تأثیر", "Tasir", "Taˈsir", "before_consonant"),
        ("معلوم", "Maalum", "Maˈlum", "before_consonant"),
        ("معنی", "Maani", "Maˈni", "before_consonant"),
        ("بعد", "baad", "baˈd", "before_consonant"),
        # At the word's end.
        ("جزء", "Joz", "Jozˈ", "word_end"),
        ("شیء", "Šey", "Šeyˈ", "word_end"),
        ("سوء", "Su", "Suˈ", "word_end"),
        ("جمع", "Jama", "Jamˈ", "word_end"),
        ("شمع", "Šama", "Šamˈ", "word_end"),
        ("نوع", "Nowa", "Nowˈ", "word_end"),
    ],
)
def test_the_rules_own_examples(
    written: str, reading: str, expected: str, where: str
) -> None:
    assert _one(written, reading) == (expected, "written", where)


def test_nothing_at_the_start_and_a_final_hamza_no_longer_said_is_dropped():
    assert place("علم", "Elm") == ("Elm", [])
    assert place("عالم", "Ālam") == ("Ālam", [])
    for written, reading in (("امضاء", "Emzā"), ("انشاء", "Enšā")):
        assert _one(written, reading) == (reading, "dropped", "word_end")


def test_the_stand_in_a_is_told_from_the_vowel_the_ain_carries():
    # After a long vowel the a is the ع's own vowel.
    assert _one("ساعتی", "Sāati")[0] == "Sāˈati"
    # Before another vowel, at the end, after a short vowel: the stand-in.
    assert _one("سعادت", "saaādat")[0] == "saˈādat"
    assert _one("انواع", "anvāe")[0] == "anvāˈ"
    assert _one("نعمتی", "neamati")[0] == "neˈmati"
    # Before a doubled consonant, and e or o: its own vowel.
    assert _one("معلم", "moallem")[0] == "moˈallem"
    assert _one("معده", "maede")[0] == "maˈede"
    # A vowel sign in the text decides: fatha, its own; sukun, the stand-in.
    assert _one("مُعَلِّم", "moalem")[0] == "moˈalem"
    assert _one("مَعْلوم", "maalum")[0] == "maˈlum"


def test_a_result_must_be_a_persian_syllable():
    # *taˈlq* ends on three consonants: the a is the ع's own (taʕalloq).
    assert _one("تعلق", "taalq")[0] == "taˈalq"
    # No word starts on two consonants: بعد *bed* is *beˈd*, not *bˈed*.
    assert _one("بعد", "bed")[0] == "beˈd"
    # Nothing fits at all: open.
    assert _one("منبع", "monb")[1:] == ("open", "no_place")


@pytest.mark.parametrize(
    ("written", "reading", "why"),
    [
        ("کنعان", "konān", "after_consonant"),  # a place rule 3 does not name
        ("مشعلی", "mašali", "between_consonants"),
        ("بی‌عفافی", "biefāfi", "part_start"),  # a word's start, or not?
        ("العفو", "aleafu", "part_start"),  # after the Arabic article
        ("فائده", "fāyde", "glide"),  # rule 2's y or rule 3's ˈ?
        ("خطائی", "xatāi", "glide"),  # a final ئی: Persian's -i
        ("تأثیر", "tāsir", "seat"),  # the seat read as ā
        ("جامعه", "jāma", "after_consonant"),  # a silent ه after it
    ],
)
def test_what_stays_open(written: str, reading: str, why: str) -> None:
    assert _one(written, reading) == (reading, "open", why)


def test_rule_2s_glide_and_a_mark_already_written():
    assert _one("پائیز", "Pāyiz") == ("Pāyiz", "glide", "")
    assert _one("شعرگوی", "šeˈrguy") == ("šeˈrguy", "already", "")


def test_the_word_as_written():
    word = letters("مُعَلِّمِ‌خانهٔ")
    assert word.letters == "معلمخانه"
    assert word.starts == frozenset({0, 4})
    assert "َ" in word.signs[1]  # the fatha on ع
    assert letters("یٔ").letters == "ئ"


def test_a_long_reading_that_does_not_line_up_is_placed_quickly() -> None:
    """Dead ends are walked once: this took over 20 s before 2026-12-04."""
    started = time.perf_counter()
    reading = "aoaoaoaoaoaoaoaoaoaoaoaox"
    assert place("عو" * 12, reading)[0] == reading
    assert place("خانه " * 40 + "شعر", "xāne" * 40 + "šeax")[0].endswith("šeax")
    assert time.perf_counter() - started < 0.5
