"""The writing rules of the Behnevis book (version 1) on a line of readings.

``murfulu.behnevis.writing`` joins what the book writes together and puts the
capitals; where the words alone cannot decide, it leaves an open note with
the rule's number. Tested on hand-made lines, with readings given, so no
model is needed; ``murfulu.behnevis.sample`` on one line too.
"""

from __future__ import annotations

from typing import Any

from murfulu.behnevis.sample import lay_out_line
from murfulu.behnevis.writing import Piece, annotate_line, text, write


def _line(*words: str | tuple[str, str], **options: Any) -> list[Piece]:
    """Words as «فارسی=latin», or (that, punctuation after it)."""
    parts = []
    for word in words:
        item, after = (word, "") if isinstance(word, str) else word
        fa, _, latin = item.partition("=")
        parts.append((fa, after, fa, latin or None))
    options.setdefault("start", False)
    return write(parts, **options)


def _notes(pieces: list[Piece]) -> list[tuple[str, str, bool]]:
    return [(n.rule, n.what, n.done) for p in pieces for n in p.notes]


def test_ra_and_the_endings_join_the_word_before():
    assert text(_line("کتاب=Ketāb", "را=rā")) == "Ketābrā"
    assert text(_line("کتاب=Ketāb", "ها=hā")) == "Ketābhā"
    assert text(_line("رفته=rafte", "اند=and")) == "rafteand"
    # A half-space before a space is Persian's, not Behnevis's.
    assert text(_line(("رایض=Rāyez", "\u200c"), "چاکر=Čāker")) == "Rāyez Čāker"
    # Punctuation between: no host, written as it stands.
    assert text(_line(("کتاب=Ketāb", "،"), "را=rā")) == "Ketāb, rā"
    # An ending that is also a word of its own is joined, and left open.
    pieces = _line("سرد=sard", "تر=tar")
    assert text(pieces) == "sardtar"
    assert ("14", "ending_word", False) in _notes(pieces)


def test_a_marker_joins_a_pronoun_not_a_noun():
    pieces = _line("به=be", "من=man")
    assert text(pieces) == "beman" and ("11", "pronoun", True) in _notes(pieces)
    assert text(_line("به=be", "خانه=Xāne")) == "be Xāne"
    # «این» alone stands for a noun; before one it goes with it. A guess: open.
    alone = _line("به=be", "این=in", ("نگاه=Negāh", ""), "کن=kon")
    assert text(alone) == "be in Negāh kon"
    assert ("11", "pronoun_alone", False) in _notes(alone)
    assert text(_line("به=be", "این=in")) == "bein"
    # A next word without a reading says nothing: the words stay apart.
    assert text(_line("از=az", "آن=ān", "سینۀ")) == "az ān سینۀ"


def test_a_verb_prefix_joins_the_verb():
    assert text(_line("می=mi", "رود=ravad")) == "miravad"
    # Before a capital the reading is a noun: «می» may be wine.
    pieces = _line("می=mey", "ناب=Nāb")
    assert text(pieces) == "mey Nāb"
    assert ("4", "prefix_mey", False) in _notes(pieces)
    # A particle joins only a form with mi-, and is left open.
    pieces = _line("بر=bar", "می=mi", "آید=āyad")
    assert text(pieces) == "barmiāyad"
    assert ("4", "particle", False) in _notes(pieces)
    assert text(_line("بر=bar", "سر=Sar")) == "bar Sar"


def test_a_fixed_conjunction_is_one_word_unless_punctuation_splits_it():
    pieces = _line("از=az", "آنجا=ānjā", "که=ke")
    assert text(pieces) == "azānjāke"
    assert ("23", "conjunction", False) in _notes(pieces)
    assert text(_line("از=az", ("آنجا=ānjā", "،"), "که=ke")) == "az ānjā, ke"


def test_capitals_in_prose_and_in_verse():
    prose = _line(("رفت=raft", "."), "او=u", "آمد=āmad", start=True)
    assert text(prose) == "Raft. U āmad"
    assert [n for n in _notes(prose) if n[0] == "3b"] == [("3b", "capital", True)] * 2
    # Classical verse: only where the poem starts and after a full stop (24).
    verse = _line("دل=del", "رفت=raft", verse=True, start=False)
    assert text(verse) == "del raft"
    verse = _line(("دل=del", "."), "رفت=raft", verse=True, start=True)
    assert text(verse) == "Del. Raft"
    assert ("24", "capital", True) in _notes(verse)


def test_the_ezafe_where_the_text_marks_it():
    assert text(_line("کتابِ=Ketāb", "من=man")) == "Ketābé man"
    assert text(_line("خانهٔ=Xāne", "ما=mā")) == "Xāneé mā"
    assert text(_line("سبوِ=Sabu", "می=mey")) == "Sabuyé mey"
    assert text(_line("کتاب=Ketāb", "من=man")) == "Ketāb man"


def test_prepositions_take_e_where_the_reading_is_one():
    pieces = _line("روی=ruy", "میز=Miz")
    assert text(pieces) == "ruyé Miz" and ("13", "preposition", True) in _notes(pieces)
    # Read as the noun, or one that is as often a word of its own: open.
    assert ("13", "preposition_noun", False) in _notes(_line("روی=Ruy", "میز=Miz"))
    pieces = _line("پس=pas", "از=az")
    assert text(pieces) == "pas az"
    assert ("13", "preposition_noun", False) in _notes(pieces)


def test_rule_18_the_book_list_and_the_open_cases():
    assert text(_line("کسی=kasi")) == "kasí"
    assert ("18", "stressed_noun", False) in _notes(_line("کسی=Kasi"))
    pieces = write(
        [("کتابی", "", "کتابی", "Ketābi")],
        start=False,
        known=lambda spelling: spelling == "کتاب",
    )
    assert text(pieces) == "Ketābi"
    assert ("18", "indefinite", False) in _notes(pieces)


def test_open_notes_for_the_glottal_the_vocative_and_a_missing_reading():
    assert ("3", "glottal", False) in _notes(_line("نعمت=neamat"))
    assert not _notes(_line("نعمت=neˈmat"))
    assert not _notes(_line("علی=Ali"))  # at the word's start: no mark
    assert ("12", "vocative", False) in _notes(_line("ای=ey", "دل=Del"))
    pieces = _line("سینۀ")
    assert text(pieces) == "سینۀ" and _notes(pieces) == [("", "no_reading", False)]


def _word(fa: str, latin: str | None, confidence: float = 0.95) -> dict[str, Any]:
    word: dict[str, Any] = {"fa": fa, "s": fa}
    if latin is not None:
        word["auto"] = {"latin": latin, "confidence": confidence, "candidates": []}
    return word


def test_a_reading_screen_line_is_written():
    words = [_word("کتاب", "Ketāb"), _word("را", "rā"), _word("دیدم", "didam")]
    line: dict[str, Any] = {"words": words}
    latin_of = {id(w): w["auto"]["latin"] for w in words}
    annotate_line(line, latin_of, verse=False, start=True, known=lambda s: False)
    assert line["written"] == "Ketābrā didam"
    assert words[1]["auto"]["written"] == ""
    assert words[0]["auto"]["rules"] == [{"rule": "10", "what": "ra", "done": True}]


def test_a_sample_line_marks_the_unsure_and_hands_on_a_joined_doubt():
    words = [
        _word("کتاب", "Ketāb"),
        _word("را", "rā", 0.4),
        _word("دید", "did", 0.8),
        _word("نعمت", "neamat", 0.5),
    ]
    line = lay_out_line(
        {"words": words}, verse=False, start=True, known=lambda s: False
    )
    assert line.latin_text("[{}]") == "[Ketābrā] did [neamat]"
    first, second = line.marks
    assert (first.fa, first.confidence) == ("کتاب", 0.4)  # را's doubt, on its host
    assert second.confidence == 0.5 and [n.rule for n in second.notes] == ["3"]
    assert line.words == 4 and line.mid == 1
