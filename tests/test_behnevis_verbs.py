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


def test_a_participle_with_the_negative_or_continuous_prefix_is_one():
    """Rule 8 joins «است» to narafte and nayāmade too; be- builds none."""
    verbs = _verbs()
    assert verbs.participle("رفته") and verbs.participle("نرفته")
    assert verbs.participle("نیامده") and verbs.participle("میرفته")
    assert not verbs.participle("برفته") and not verbs.participle("نرفت")
    assert ("narafte", PARTICIPLE) not in verbs.forms("نرفته")  # no new reading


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


def test_a_guess_from_the_letters_at_a_clause_end_takes_the_stems_form():
    words: list[dict[str, Any]] = [
        {"fa": "بدار", "after": ""},
        {"fa": "که", "after": ""},
    ]
    reads = [
        Word("بدار", "بدار", "bodār", 0.3, "letters", (("bodār", 0.3),)),
        Word("که", "که", "ke", 0.9, "function", (("ke", 0.9),)),
    ]
    # In verse too: the guess's letters are no evidence the metre must keep.
    settled = settle(words, ["بدار", "که"], reads, _verbs(), verse=True)
    assert settled[0].latin == "bedār"
    assert settled[0].confidence == 0.3  # still a guess as far as the screen goes


def test_a_pronoun_and_the_copula_at_a_clause_end():
    verbs = _verbs()
    assert ("toam", FINITE) in verbs.forms("توام")
    assert ("māst", FINITE) in verbs.forms("ماست")
    assert ("manam", FINITE) in verbs.forms("منم")
    assert ("māyim", FINITE) in verbs.forms("ماییم")
    assert _settle([("او", "", "u"), ("ماست", ".", "Māst")]) == ["u", "māst"]
    # Before a noun it stays the bank's noun.
    assert _settle([("ماست", "", "Māst"), ("خوب", ".", "xub")])[0] == "Māst"


def _settle_guessed(
    pairs: list[tuple[str, str, str]], *, verse: bool = False
) -> list[str | None]:
    """As :func:`_settle`, every reading a guess: the bank holds none of the words."""
    words: list[dict[str, Any]] = [{"fa": fa, "after": after} for fa, after, _ in pairs]
    reads = [
        Word(fa, fa, latin, 0.4, "inflected", ((latin, 0.4),)) for fa, _, latin in pairs
    ]
    keys = [fa.replace("أ", "ا") for fa, _, _ in pairs]
    settled = settle(words, keys, reads, _verbs(), verse=verse)
    return [w.latin for w in settled]


def test_after_a_preposition_and_a_determiner_the_noun_stays_in_prose():
    """Rules 12 and 21 of «نسخه ۲»: «be če Kāri?», «az in Ruy»."""
    for before in (
        [("از", "", "az"), ("این", "", "in")],
        [("به", "", "be"), ("چه", "", "če")],
        [("ازین", "", "azin")],
    ):
        assert _settle([*before, ("روی", "؟", "Ruy")])[-1] == "Ruy"
        # Verse keeps the verb, which stands there as often (ز چه روی).
        assert _settle([*before, ("داری", "", "Dāri")], verse=True)[-1] == "dāri"
        # A form that needs no می in prose is the verb: «بعد از آن رفت».
        assert _settle([*before, ("رفت", ".", "Raft")])[-1] == "raft"
        assert _settle([*before, ("بودی", ".", "Budi")])[-1] == "budi"
        # So is one that never takes می: «تو از این داری؟».
        assert _settle([*before, ("داری", "؟", "Dāri")])[-1] == "dāri"
    # Without the preposition, or after punctuation, nothing says noun; وین is
    # «و این».
    for before in (
        [("چه", "", "če")],
        [("وین", "", "vin")],
        [("از", "", "az"), ("این", "،", "in")],
    ):
        assert _settle([*before, ("روی", "؟", "Ruy")])[-1] == "ravi"


def test_a_pronoun_and_the_copula_after_a_preposition_and_inside_a_clause():
    """Rules 9 and 12 of «نسخه ۲»: *azust*, *azānam*; the copula is no noun."""
    for verse in (False, True):
        after = [("از", "", "az"), ("اوست", ".", "Avsat")]
        assert _settle_guessed(after, verse=verse)[1] == "ust"
        assert _settle_guessed([("از", "", "az"), ("آنم", "", "Ānam")])[1] == "ānam"
        inside = [("اوست", "", "Avsat"), ("خدای", "", "Xodāy"), ("ما", "", "mā")]
        assert _settle_guessed(inside, verse=verse)[0] == "ust"
    inside = [("تویی", "", "Tuyi"), ("یار", "", "Yār"), ("من", "", "man")]
    assert _settle_guessed(inside)[0] == "toyi"
    assert _settle_guessed([("آنند", "", "ānend"), ("که", "", "ke")])[0] == "ānand"


def test_where_the_letters_may_be_another_word_the_copula_is_not_taken():
    # The bank's own word stays: yoghurt, unless the clause ends there.
    assert _settle([("از", "", "az"), ("ماست", "", "Māst"), ("خوب", "", "xub")])[1] == (
        "Māst"
    )
    # -i is also a noun's: an outline, not "you are"; nor is «با توای یار» toi.
    outline = [("شمایی", "", "šemāyi"), ("کلی", "", "kolli"), ("از", "", "az")]
    assert _settle_guessed(outline)[0] == "šemāyi"
    call = [("توای", "", "tavāy"), ("یار", "", "Yār"), ("من", "", "man")]
    assert _settle_guessed(call)[0] == "tavāy"
    # «بزم از منی و از تویی», «هر تویی ز کمسان‌باف»: you-ness, a layer.
    for before in (
        [("از", "", "az")],
        [("هر", "", "har")],
        [("منی", "", "Mani"), ("و", "", "o")],
    ):
        noun = [*before, ("تویی", "", "Tuyi"), ("گفت", "", "goft"), ("او", "", "u")]
        assert _settle_guessed(noun, verse=True)[len(before)] == "Tuyi"
    # A verb the stems build is no pronoun: تواند is *tavānad*.
    verbs = Verbs(PAST, {**PRESENT, "توان": ("tavān",)})
    assert verbs.pronoun_copula("تواند") is None
    assert verbs.pronoun_copula("اوست") == "ust"
    # توأم «twin, together»: written with a hamza, or in prose before «با».
    for pairs in (
        [("توأم", "", "tavām"), ("شدند", "", "šodand"), ("و", "", "va")],
        [("توام", "", "tavām"), ("با", "", "bā"), ("او", "", "u")],
    ):
        assert _settle_guessed(pairs)[0] == "tavām"
    lover = [("توام", "", "tavām"), ("با", "", "bā"), ("او", "", "u")]
    assert _settle_guessed(lover, verse=True)[0] == "toam"


def test_the_vocative_opens_a_clause_of_its_own():
    assert (
        _settle([("باش", "", "Bāš"), ("ای", "", "ey"), ("دل", "", "Del")], verse=True)[
            0
        ]
        == "bāš"
    )


def _settle_rejected(
    pairs: list[tuple[str, str, str]],
    *,
    rejected: frozenset[str] = frozenset({"رود", "برود", "دود"}),
    corpus: frozenset[str] = frozenset({"میرود", "میدود"}),
    verse: bool = False,
    prose: bool | None = None,
    source: str = "bank",
) -> list[str | None]:
    """:func:`_settle` with the marked corpus rejecting the bank's readings."""
    words: list[dict[str, Any]] = [{"fa": fa, "after": after} for fa, after, _ in pairs]
    reads = [
        Word(fa, fa, latin, 0.95, source, ((latin, 0.95),)) for fa, _, latin in pairs
    ]
    settled = settle(
        words,
        [fa for fa, _, _ in pairs],
        reads,
        Verbs({**PAST}, {**PRESENT, "دو": ("dav",)}),
        verse=verse,
        prose=prose,
        rejected=rejected.__contains__,
        written=corpus.__contains__,
        opens=frozenset({"این", "که"}).__contains__,
    )
    return [w.latin for w in settled]


def test_a_noun_reading_the_marks_reject_is_the_verb_before_and_or_a_comma():
    """شود *Ševed*: marked 9 times and never as the noun (FINDINGS 2026-12-12)."""
    line = [("او", "", "u"), ("رود", "", "Rud"), ("و", "", "va"), ("این", ".", "in")]
    assert _settle_rejected(line)[1] == "ravad"
    comma = [("او", "", "u"), ("رود", "،", "Rud"), ("که", "", "ke")]
    assert _settle_rejected(comma)[0:2] == ["u", "ravad"]
    # Without the marks' verdict «و» is no clause end and a comma too weak.
    assert _settle_rejected(line, rejected=frozenset())[1] == "Rud"
    assert _settle_rejected(comma, rejected=frozenset())[1] == "Rud"
    # In verse the metre chose the letters; a text of unknown kind is no prose.
    assert _settle_rejected(line, verse=True)[1] == "Rud"
    assert _settle_rejected(line, prose=False)[1] == "Rud"


def test_the_rejected_noun_stays_where_its_place_or_the_corpus_says_noun():
    # After a determiner (از این روی که), alone or joined to a preposition,
    # and after a preposition: a noun.
    after = ("که", "", "ke")
    assert _settle_rejected([("این", "", "in"), ("رود", "،", "Rud"), after])[1] == "Rud"
    assert _settle_rejected([("باین", "", "bein"), ("رود", "،", "Rud"), after])[1] == (
        "Rud"
    )
    assert _settle_rejected([("ازین", "", "azin"), ("رود", "،", "Rud"), after])[1] == (
        "Rud"
    )
    assert _settle_rejected([("به", "", "be"), ("رود", "،", "Rud"), after])[1] == "Rud"
    # Mid-clause, before a noun: no clause end at all.
    assert _settle_rejected([("رود", "", "Rud"), ("آب", ".", "Āb")])[0] == "Rud"
    # Before «و» and a noun: a list of nouns as likely (دود و خاکستر).
    smoke = [("دود", "", "Dud"), ("و", "", "va"), ("خاکستر", ".", "Xākestar")]
    assert _settle_rejected(smoke)[0] == "Dud"
    # A verb the corpus never writes with mi- is no verb (سیم is no *siyam*).
    line = [("او", "", "u"), ("رود", "", "Rud"), ("و", "", "va"), ("این", "", "in")]
    assert _settle_rejected(line, corpus=frozenset())[1] == "Rud"


def test_the_word_own_vowel_sign_overrules_the_verb():
    """دُود is the noun *Dud*: its damma does not fit *davad* (the review)."""
    line = [("او", "", "u"), ("دُود", "،", "Dud"), ("که", "", "ke")]
    words: list[dict[str, Any]] = [{"fa": fa, "after": after} for fa, after, _ in line]
    reads = [
        Word(fa, key, latin, 0.95, "bank", ((latin, 0.95),))
        for (fa, _, latin), key in zip(line, ["او", "دود", "که"], strict=True)
    ]
    settled = settle(
        words,
        ["او", "دود", "که"],
        reads,
        Verbs({}, {"دو": ("dav",)}),
        verse=False,
        rejected=frozenset({"دود"}).__contains__,
        written=frozenset({"میدود"}).__contains__,
    )
    assert settled[1].latin == "Dud"


def test_the_older_sentence_end_test_still_acts_where_the_stronger_finds_nothing():
    """او برود.: the be- form is left out of the stronger test, not of the older."""
    assert _settle_rejected([("او", "", "u"), ("برود", ".", "Borud")])[1] == "beravad"
    # Before a comma the older test changes no letters (برهان is no *berahān*).
    line = [("او", "", "u"), ("برود", "،", "Borud"), ("که", "", "ke")]
    assert _settle_rejected(line)[1] == "Borud"


def test_a_word_the_bank_lacks_takes_the_stems_verb_anywhere_in_prose():
    """آید, guessed *āid* from its letters, is *āyad* mid-clause."""
    line = [("پدید", "", "padid"), ("آید", "", "āid"), ("در", "", "dar")]
    corpus = frozenset({"میآید"})
    assert _settle_rejected(line, source="letters", corpus=corpus)[1] == "āyad"
    assert _settle_rejected(line, source="letters", corpus=frozenset())[1] == "āid"
    assert _settle_rejected(line, source="letters", corpus=corpus, prose=False)[1] == (
        "āid"
    )


def test_the_forms_for_a_rejected_noun_leave_out_be_and_bare_stems():
    verbs = _verbs()
    assert ("beravad", FINITE) in verbs.forms("برود")
    everything = frozenset({"میرود"}).__contains__
    assert verbs.unprefixed_finite("برود", lambda spelling: True) == []
    assert verbs.unprefixed_finite("نرود", everything) == ["naravad"]
    assert verbs.unprefixed_finite("رود", everything) == ["ravad"]
    assert verbs.unprefixed_finite("رود", lambda spelling: False) == []
    # na- with a bare stem is an imperative (نخل is no *naxal*).
    assert verbs.unprefixed_finite("نرو", lambda spelling: True) == []


def test_a_word_the_bank_lacks_is_no_pronoun_with_the_copula_mid_clause():
    """شمایی in «شمایی کلی از طرح» is *šemāyi*, an outline (the review)."""
    verbs = _verbs()
    assert "šomāyi" in verbs.unprefixed_finite("شمایی", lambda spelling: True)
    assert verbs.unprefixed_finite("شمایی", lambda spelling: True, copula=False) == []
    line = [("شمایی", "", "šemāyi"), ("کلی", "", "kolli"), ("از", "", "az")]
    assert _settle_rejected(line, source="letters")[0] == "šemāyi"
