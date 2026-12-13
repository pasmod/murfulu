"""Sentence rules before the counts: ``murfulu.behnevis.sentence``.

The model's counts favour a reading the sentence rules out for a few short,
frequent spellings (کی *Ki*, کم *kem*, کند *kond*). These tests build a small
model whose counts are wrong on purpose, so a rule is seen to decide, and read
hand-made lines; the filed rules (``rules/sentence_readings.yaml``) are the
ones tested, so a change there shows here.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Iterable

import pytest

from murfulu.behnevis.choice import Answered, ChoiceModel
from murfulu.behnevis.letters import LetterModel
from murfulu.behnevis.sentence import Place, Rules, laid, load
from murfulu.behnevis.transcribe import (
    CHOICE,
    FUNCTION,
    SENTENCE,
    Transcriber,
    bank_from,
    key,
    load_function_readings,
)
from murfulu.behnevis.verbs import Verbs

PAIRS = [
    *(("کی", r) for r in ("Kay", "Ki", "ki", "key", "keey")),
    *(("کم", r) for r in ("Kam", "Kom", "kem", "kam")),
    ("کند", "kand"),
    ("کند", "kond"),
    ("کنند", "Kanand"),
    *(("درد", r) for r in ("Dard", "Dord", "Derad")),
    *(("جهان", r) for r in ("Jahān", "jahān", "jehān")),
    ("چرا", "čerā"),
    ("چرا", "Čarā"),
    ("سر", "Sar"),
    ("تیغ", "Tiq"),
    ("رفتی", "rafti"),
]


class _Inflector:
    """The stems' readings of a few verb forms, as :class:`.Inflector` gives them."""

    FORMS = {
        "کند": [("kand", "verb:bare"), ("konad", "verb:bare"), ("kanad", "verb:bare")],
        "کنند": [("konand", "verb:bare"), ("kanand", "verb:bare")],
        "میکند": [
            ("mikand", "verb:mi"),
            ("mikonad", "verb:mi"),
            ("mikanad", "verb:mi"),
        ],
        "کنارها": [("Kenārhā", "noun:plural"), ("Konnārhā", "noun:plural")],
    }

    def analyses(self, spelling: str) -> list[tuple[str, str]]:
        return list(self.FORMS.get(spelling, []))


class _Analyser:
    """Says which spellings read as an inflected form (``corpus/inflection.py``)."""

    def best(self, spelling: str) -> bool:
        return spelling in _Inflector.FORMS


def _answers(found: Iterable[tuple[str, str, int]]) -> list[Answered]:
    return [Answered(s, r) for s, r, n in found for _ in range(n)]


def _model() -> Transcriber:
    """Counts that choose wrong on purpose: kem, kond, Dord, jehān, Čarā."""
    choice = ChoiceModel.train(
        _answers(
            [
                ("کم", "kem", 20),
                ("کند", "kond", 40),
                ("درد", "Dord", 40),
                ("جهان", "jehān", 5),
                ("چرا", "Čarā", 5),
            ]
        )
    )
    return Transcriber(
        bank=bank_from(PAIRS),
        letters=LetterModel.train(PAIRS),
        choice=choice,
        inflector=_Inflector(),  # type: ignore[arg-type]
        inflection=_Analyser(),  # type: ignore[arg-type]
        verbs=Verbs(
            {"کند": ("kand",), "رفت": ("raft",)},
            {"کن": ("kon", "kan"), "رو": ("row",)},
        ),
        use_families=False,
    )


def _read(text: str, *, verse: bool | None = False) -> list[tuple[str | None, str]]:
    return [(w.latin, w.source) for w in _model().line(text, verse=verse)]


def test_the_filed_rules_load_and_name_only_known_conditions():
    rules = load()
    assert {"کی", "کم", "کند", "کنند", "چرا", "درد", "جهان"} <= set(rules.rules)
    assert rules.stems == {"کن": "kon"}
    with pytest.raises(ValueError, match="unknown conditions"):
        Rules.from_dict(
            {"rules": [{"spellings": ["کی"], "reading": "key", "when": ["nowhere"]}]},
            key,
        )


def test_a_place_knows_its_sentence():
    words = [("دیروز", "دیروز", ""), ("کی", "کی", ""), ("رفتی", "رفتی", "؟")]
    place = Place.of(words, 1, verse=False)
    assert place.question() and place.before() == "دیروز" and place.next() == "رفتی"
    # A comma ends the reach of the word before, and a full stop the question.
    stopped = Place.of([("بود", "بود", "،"), ("کی", "کی", ".")], 1)
    assert stopped.before() is None and stopped.clause_start()
    assert not stopped.question()
    assert Place.of([("تا", "تا", ""), ("به", "به", ""), ("کی", "کی", "")], 2).follows(
        ("تا", "به")
    )
    assert Place.of([("تیغِ", "تیغ", ""), ("کند", "کند", "")], 1).after_ezafe()
    # The kasra written before a shadda (NFC's order) is still the ezafe.
    hess = unicodedata.normalize("NFC", "حس\u0651\u0650")
    assert Place.of([(hess, "حس", ""), ("کند", "کند", "")], 1).after_ezafe()
    assert not Place.of([("تیغ", "تیغ", ""), ("کند", "کند", "")], 1).after_ezafe()


def test_punctuation_written_apart_is_read_after_the_word_before():
    # «این ، چرا»: the comma is a token of its own, with no spelling.
    words = laid([("این", "این", ""), ("،", None, ""), ("چرا", "چرا", "")])
    assert words == [("این", "این", "،"), ("چرا", "چرا", "")]
    assert Place.of(words, 1).before() is None
    # Latin or a number with no spelling is passed over: its full stop ends
    # no sentence.
    latin = laid([("کی", "کی", ""), ("3.12", None, ""), ("رفتی", "رفتی", "؟")])
    assert latin == [("کی", "کی", ""), ("رفتی", "رفتی", "؟")]


def test_ki_in_a_question_or_after_ta_is_when():
    assert _read("دیروز با که و کی رفتی؟")[4] == ("key", SENTENCE)
    assert _read("تا به کی")[2] == ("key", SENTENCE)
    # In prose with no question mark only the rule for «تا» gives *key*.
    assert _read("تا کی")[1] == ("key", SENTENCE)
    # A colon does not end the question.
    assert _read("کی به خانه رفتی: سر یا تیغ؟")[0] == ("key", SENTENCE)
    assert _read("کی با Python 3.12 رفتی؟")[0] == ("key", SENTENCE)


def test_ki_after_a_preposition_in_prose_is_whom():
    assert _read("با کی رفتی؟")[1] == ("ki", SENTENCE)
    assert _read("تا به کی رفتی؟")[2] == ("key", SENTENCE)
    assert _read("با کی", verse=True)[1] == ("key", SENTENCE)


def test_ki_in_verse_is_when_and_in_prose_otherwise_who():
    assert _read("خدا کی بر سر", verse=True)[1] == ("key", SENTENCE)
    # Before its verb in prose: … و کی رفتی که …
    assert _read("و کی رفتی که", verse=False)[1] == ("key", SENTENCE)
    # Elsewhere in prose: the old spelling of «که», or "who" — never the noun.
    assert _read("گفته‌اند کی در سر", verse=False)[1] == ("ki", SENTENCE)


def test_without_its_place_or_kind_a_word_is_read_by_the_counts():
    model = _model()
    alone = model.word("کم", "کم", None, None)
    assert (alone.latin, alone.source) == ("kem", CHOICE)
    # A text of unknown kind is neither verse nor prose: the prose rule waits.
    assert _read("کم", verse=None)[0] == ("kem", CHOICE)


def test_kam_in_prose_but_verse_is_left_to_the_counts():
    assert _read("کم افتد", verse=False)[0] == ("kam", SENTENCE)
    assert _read("کم افتد", verse=True)[0] == ("kem", CHOICE)


def test_the_words_own_signs_overrule_a_rule():
    # «کِم» rules out *kam*: the verse contraction stays, prose or not.
    [word] = _model().line("کِم", verse=False)
    assert word.latin == "kem"


def test_cera_is_why_except_in_a_nouns_place():
    assert _read("که چرا گفتم")[1] == ("čerā", SENTENCE)
    assert _read("در چرا")[1][0] == "Čarā"
    # A comma written apart ends the reach of the preposition.
    assert _read("در ، چرا گفتم")[1] == ("čerā", SENTENCE)
    # In a question it asks "why" even after a determiner.
    assert _read("این چرا رفتی؟")[1] == ("čerā", SENTENCE)
    # … but not after a preposition: گله را به چرا بردی؟
    assert _read("سر را به چرا رفتی؟")[3][0] == "Čarā"


def test_dard_before_its_verb_in_prose_is_pain():
    assert _read("سر درد رفتی")[1] == ("Dard", SENTENCE)
    assert _read("سر درد رفتی", verse=True)[1][0] == "Dord"  # verse: the counts


def test_jahan_is_the_world_in_prose_and_after_a_preposition():
    assert _read("جهان")[0] == ("Jahān", SENTENCE)
    assert _read("به جهان", verse=True)[1] == ("Jahān", SENTENCE)
    assert _read("جهان", verse=True)[0][0] == "jehān"  # no signal: the counts


def test_a_form_of_kon_is_kardans_verb_except_in_an_adjectives_place():
    assert _read("سر کند")[1] == ("konad", SENTENCE)
    assert _read("گر کنند", verse=True)[1] == ("konand", SENTENCE)
    # After the ezafe's mark, a preposition or a determiner: not the verb.
    assert _read("تیغِ کند")[1][0] == "kond"
    assert _read("به کند")[1][0] != "konad"
    assert _read("این کند")[1][0] != "konad"
    # Before a copula it is the adjective: این چاقو کند است.
    assert _read("سر کند است")[1][0] == "kond"
    assert _read("سر کند هستند")[1][0] == "kond"
    assert _read("سر کند شده است")[1][0] == "kond"
    assert _read("سر چه کند است")[2][0] == "kond"
    # With an ending after a half-space it is no finite verb: کند‌تر.
    assert _read("سر کند\u200cتر")[1][0] == "kondtar"
    # «چه» and «همه» are determiners before a noun, pronouns before a verb.
    assert _read("چه کند")[1] == ("konad", SENTENCE)
    assert _read("همه کنند")[1] == ("konand", SENTENCE)


def test_the_stems_put_kardans_forms_first_and_leave_other_words_alone():
    [word] = _model().line("می‌کند")
    assert word.latin == "mikonad"
    assert [c for c, _ in word.candidates][:3] == ["mikonad", "mikand", "mikanad"]
    [other] = _model().line("کنارها")
    assert other.latin == "Kenārhā"  # no verb of کن: its order stands


def test_a_rule_shows_what_it_overruled():
    word = _model().line("کم افتد", verse=False)[0]
    offered = [c for c, _ in word.candidates]
    assert offered[0] == "kam" and "kem" in offered


def test_the_new_function_words_read_as_the_function_word():
    readings = load_function_readings()
    for spelling, latin in [
        ("برین", "barin"),
        ("بدو", "bedu"),
        ("بل", "bal"),
        ("کو", "ku"),
        ("زین", "zin"),
        ("نیز", "niz"),
        ("اما", "ammā"),
        ("لیکن", "liken"),
    ]:
        assert readings[spelling][0] == latin
    model = Transcriber(
        bank=bank_from([("بدو", "bedow"), ("بدو", "bedu")]),
        letters=LetterModel.train([("بدو", "bedu")]),
        choice=ChoiceModel.train(_answers([("بدو", "bedow", 5)])),
    )
    [word] = model.line("بدو")
    assert (word.latin, word.source) == ("bedu", FUNCTION)


def test_a_rule_does_not_revive_a_reading_the_signs_rule_out():
    # «چُرا»: the damma fits none of the readings, so a person decides.
    assert _read("که چُرا گفتم")[1][1] != SENTENCE
    # «کَند»: the signs leave the stems' *kand*, not *konad*.
    assert _read("سر کَند")[1][0] == "kand"
