"""Verb or noun by place: ``murfulu.behnevis.verbs``.

The verb readings are built from a few hand-given stems with the endings and
prefixes of ``rules/behnevis_verbs.yaml``; :func:`settle` is tested on
hand-made lines, so no model is needed.
"""

from __future__ import annotations

from typing import Any

from murfulu.behnevis.transcribe import Word
from murfulu.behnevis.verbs import FINITE, PARTICIPLE, STEM, Verbs, settle

PAST = {"رفت": ("raft",), "آمد": ("āmad",), "بود": ("bud",), "داشت": ("dāšt",)}
PRESENT = {"رو": ("row",), "آ": ("ā",), "باش": ("bāš",), "دار": ("dār",)}


def _verbs() -> Verbs:
    return Verbs(PAST, PRESENT)


def test_the_forms_come_from_the_stems_with_endings_and_prefixes():
    verbs = _verbs()
    assert ("raftam", FINITE) in verbs.forms("رفتم")
    assert ("raft", FINITE) in verbs.forms("رفت")
    assert ("miravam", FINITE) in verbs.forms("میروم")  # ow → av before a vowel
    assert ("āyad", FINITE) in verbs.forms("آید")  # the ی is the glide
    assert ("dāram", FINITE) in verbs.forms("دارم")
    assert ("rafte", PARTICIPLE) in verbs.forms("رفته")
    assert ("bāš", STEM) in verbs.forms("باش")
    found = dict(verbs.forms("بیاید"))
    assert found.get("beyāyad") == found.get("biyāyad") == FINITE
    assert verbs.finite("رفتم") and not verbs.finite("باش")
    assert verbs.is_auxiliary("بود") and not verbs.is_auxiliary("رفت")


def _settle(
    pairs: list[tuple[str, str, str]], *, verse: bool = False
) -> list[str | None]:
    """(Persian, punctuation after, reading) for each word: the readings after."""
    words: list[dict[str, Any]] = [{"fa": fa, "after": after} for fa, after, _ in pairs]
    reads = [
        Word(fa, fa, latin, 0.95, "bank", ((latin, 0.95),)) for fa, _, latin in pairs
    ]
    settled = settle(words, [fa for fa, _, _ in pairs], reads, _verbs(), verse=verse)
    return [w.latin for w in settled]


def test_a_noun_reading_at_the_clause_end_is_the_verb():
    assert _settle([("او", "", "u"), ("رفت", ".", "Raft")]) == ["u", "raft"]
    # Before a clause word too («که»), but not before و: Raft o Āmad.
    assert _settle([("رفت", "", "Raft"), ("که", "", "ke")])[0] == "raft"
    assert _settle([("رفت", "", "Raft"), ("و", "", "o"), ("آمد", "", "Āmad")])[0] == (
        "Raft"
    )


def test_after_a_preposition_the_word_stays_the_noun():
    assert _settle([("به", "", "be"), ("رفت", ".", "Raft")]) == ["be", "Raft"]


def test_a_participle_before_an_auxiliary():
    assert _settle([("رفته", "", "Rafte"), ("بود", ".", "Bud")]) == ["rafte", "bud"]


def test_other_letters_only_in_prose_at_a_sentence_end():
    # دارم: the bank's noun reading *Dārem*; the verb is *dāram*.
    assert _settle([("من", "", "man"), ("دارم", ".", "Dārem")])[1] == "dāram"
    # Before a comma (Mardí, ke …) the place is not plain enough.
    assert _settle([("دارم", "،", "Dārem"), ("که", "", "ke")])[0] == "Dārem"
    # In verse the metre chose the letters; only the class may change.
    assert _settle([("من", "", "man"), ("دارم", "", "Dārem")], verse=True)[1] == (
        "Dārem"
    )


def test_a_bare_stem_is_an_imperative_only_in_verse_and_not_at_the_line_end():
    assert _settle([("باش", "", "Bāš"), ("که", "", "ke")], verse=True)[0] == "bāš"
    assert _settle([("باش", "", "Bāš"), ("که", "", "ke")])[0] == "Bāš"
    assert _settle([("دل", "", "Del"), ("باش", "", "Bāš")], verse=True)[1] == "Bāš"
