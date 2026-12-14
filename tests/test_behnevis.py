"""Automatic Behnevis: the letter model, the choice, and the two put together.

Every word here is written for the test; no corpus text (NOTICE).
"""

from pathlib import Path

import pytest

from murfulu.behnevis.choice import Answered, ChoiceModel, left_by_signs, ranked
from murfulu.behnevis.letters import LetterModel, align, shape
from murfulu.behnevis.transcribe import (
    BANK,
    CHOICE,
    FUNCTION,
    LETTERS,
    Transcriber,
    bank_from,
)


@pytest.mark.parametrize(
    ("spelling", "latin", "pieces"),
    [
        ("ترک", "tork", ["to", "r", "k"]),
        ("خواب", "xāb", ["x", "", "ā", "b"]),  # the silent vav
        ("خانه", "xāne", ["x", "ā", "ne", ""]),  # the final he: the e is the n's
        ("مسئول", "masˈul", ["ma", "s", "ˈ", "u", "l"]),  # the mark for hamza
    ],
)
def test_each_letter_takes_its_piece_of_the_reading(
    spelling: str, latin: str, pieces: list[str]
):
    assert align(shape(spelling), latin) == pieces


def test_a_reading_the_letters_cannot_make_does_not_line_up():
    assert align(shape("دل"), "qal") is None
    assert align(("χ",), "x") is None


BANK_PAIRS = [
    ("دست", "Dast"),
    ("کار", "Kār"),
    ("بار", "Bār"),
    ("دار", "Dār"),
    ("داد", "Dād"),
    ("کام", "Kām"),
    ("بام", "Bām"),
]


def test_the_letter_model_guesses_from_the_surroundings_it_has_seen():
    model = LetterModel.train(BANK_PAIRS)
    latin, confidence = model.guess("دام") or ("", 0.0)
    assert latin == "dām"
    assert 0 < confidence <= 1
    assert model.guess("χ") is None
    assert model.guess("ژ") is None  # a letter it never saw


def test_one_hard_letter_lowers_the_whole_word():
    model = LetterModel.train(
        [("سرد", "sard"), ("سرو", "sarv"), ("گرد", "gerd"), ("گرگ", "gorg")]
    )
    _, sure = model.guess("سرد") or ("", 0.0)
    _, unsure = model.guess("گرد") or ("", 0.0)
    assert unsure <= 0.5 < sure


def test_the_letter_model_survives_a_round_trip():
    model = LetterModel.train(BANK_PAIRS)
    again = LetterModel.from_dict(model.to_dict())
    assert again.guess("دام") == model.guess("دام")


def test_a_function_word_starts_ahead_and_answers_move_the_choice():
    empty = ChoiceModel()
    probs = empty.probabilities("که", ["ke", "keh"], function_reading="ke")
    assert probs["ke"] == pytest.approx(0.9)

    two = ChoiceModel()
    assert two.probabilities("ترک", ["Tark", "tork"]) == {"Tark": 0.5, "tork": 0.5}

    taught = ChoiceModel.train(
        [Answered("ترک", "tork")] * 9 + [Answered("ترک", "Tark")]
    )
    probs = taught.probabilities("ترک", ["Tark", "tork"])
    assert probs["tork"] > 0.8


def test_a_neighbour_seen_often_enough_overrules_the_spelling_alone():
    answers = [Answered("ترک", "tork")] * 8 + [Answered("ترک", "Tark", before="از")] * 6
    model = ChoiceModel.train(answers)
    assert (
        max(model.probabilities("ترک", ["Tark", "tork"]).items(), key=lambda kv: kv[1])[
            0
        ]
        == "tork"
    )
    after_az = model.probabilities("ترک", ["Tark", "tork"], before="از")
    assert after_az["Tark"] > after_az["tork"]


def test_a_single_candidate_is_certain_before_coverage():
    assert ChoiceModel().probabilities("دست", ["Dast"]) == {"Dast": 1.0}


@pytest.fixture
def transcriber() -> Transcriber:
    pairs = [
        *BANK_PAIRS,
        ("که", "keh"),
        ("ترک", "Tark"),
        ("ترک", "tork"),
        ("بود", "Bud"),
    ]
    return Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train(pairs),
        choice=ChoiceModel.train([Answered("ترک", "tork")] * 9),
        functions={"که": ("ke",)},
        covered={"بود": (1, 9)},
    )


def test_each_word_says_where_its_reading_came_from(transcriber: Transcriber):
    words = transcriber.line("که دست دام ترک")
    assert [(w.latin, w.source) for w in words] == [
        ("ke", FUNCTION),
        ("Dast", BANK),
        ("dām", LETTERS),
        ("tork", CHOICE),
    ]
    assert all(0 < w.confidence <= 1 for w in words)


def test_the_words_own_signs_settle_the_choice(transcriber: Transcriber):
    [marked] = transcriber.line("تَرک")
    assert marked.latin == "Tark"
    [unmarked] = transcriber.line("تَرک", use_signs=False)
    assert unmarked.latin == "tork"


def test_signs_that_fit_no_reading_send_the_word_to_a_person(transcriber: Transcriber):
    [word] = transcriber.line("بُوَد")
    assert word.confidence == 0.0


def test_a_spelling_the_corpus_often_contradicts_is_not_trusted(
    transcriber: Transcriber,
):
    [bud] = transcriber.line("بود")
    [dast] = transcriber.line("دست")
    assert bud.confidence < 0.3 < 0.85 < dast.confidence


def test_the_model_file_survives_a_round_trip(transcriber: Transcriber, tmp_path: Path):
    path = tmp_path / "model.json"
    transcriber.save(path, {"corpus_version": "test"})
    again = Transcriber.load(path, transcriber.bank)
    again.functions = transcriber.functions
    assert [w.as_dict() for w in again.line("که دست دام ترک بود")] == [
        w.as_dict() for w in transcriber.line("که دست دام ترک بود")
    ]


def test_a_guess_the_words_signs_rule_out_goes_to_a_person(transcriber: Transcriber):
    [plain] = transcriber.line("دام")
    [marked] = transcriber.line("دُام")  # a damma: the guess dām cannot stand
    assert plain.latin == marked.latin == "dām"
    assert plain.confidence > 0 and marked.confidence == 0.0


def test_a_reading_variant_is_a_candidate_too():
    pairs = [("رخ", "rex"), ("رخ", "rox")]
    model = Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train(pairs),
        choice=ChoiceModel(),
        functions={},
    )
    [word] = model.line("رُخ")
    assert word.latin == "rox"


def test_a_reading_the_signs_cannot_judge_is_not_confirmed_by_them():
    model = Transcriber(
        bank={"باد": ("qqq",)},  # no letter of باد is spelled q: nothing to judge
        letters=LetterModel.train(BANK_PAIRS),
        choice=ChoiceModel(),
        functions={},
    )
    [word] = model.line("بَاد")
    assert word.latin == "qqq"
    assert word.confidence == pytest.approx(model.covered_prior)


def test_a_tie_goes_to_the_alphabetically_first_reading():
    assert ranked({"tork": 0.5, "Tark": 0.5})[0][0] == "Tark"


def _left(written: str, candidates: list[str]) -> str | None:
    """What the build counts for a marked word among these readings."""
    from murfulu.search import harakat

    return left_by_signs(candidates, [harakat.fits(written, c) for c in candidates])


def test_a_reading_listed_with_and_without_a_capital_is_counted_once():
    # The bank holds دم as *Dam* (the noun), *dam* (the verb stem) and *Dom*.
    assert _left("دَم", ["Dom", "Dam", "dam"]) == "Dam"
    assert _left("دُم", ["Dom", "Dam", "dam"]) == "Dom"
    # The order the bank lists them in decides nothing, nor does a capital
    # that stands on a letter outside ASCII.
    assert _left("دَم", ["dam", "Dam", "Dom"]) == "Dam"
    assert _left("شَش", ["šaš", "Šaš", "Šoš"]) == "Šaš"


def test_signs_that_leave_two_sounds_or_have_nothing_to_choose_count_nothing():
    # Two sounds fit (کَلک: the lam and the kaf carry no sign).
    assert _left("کَلک", ["Kalak", "kalek", "Kolk"]) is None
    # One sound only, however it is listed: the word was never in question.
    assert _left("کَم", ["Kam", "kam"]) is None
    assert _left("کَم", ["kam"]) is None
    # No reading fits, and no sign at all.
    assert _left("دِم", ["Dom", "Dam", "dam"]) is None
    assert _left("دم", ["Dom", "Dam", "dam"]) is None
    # A reading the signs cannot judge leaves the question open.
    assert left_by_signs(["Dam", "dam", "Dom"], [True, True, None]) is None


def test_the_common_sound_wins_over_its_rarer_rival_once_it_is_counted():
    bank = ["Dom", "Dam", "dam"]
    places = ["دَم"] * 6 + ["دُم"] * 2
    read = [_left(written, bank) for written in places]
    model = ChoiceModel.train(Answered("دم", r) for r in read if r is not None)
    assert ranked(model.probabilities("دم", bank))[0][0] == "Dam"


def test_counting_the_sound_leaves_the_noun_its_capital():
    # زَن says nothing about the capital. Where nothing else decides, the
    # noun *Zan* is written, counted or not, and not the verb stem *zan*.
    bank = ["Zan", "zan", "Zon"]
    assert _left("زَن", bank) == "Zan"
    for model in (ChoiceModel(), ChoiceModel.train([Answered("زن", "Zan")] * 3)):
        assert ranked(model.probabilities("زن", bank))[0][0] == "Zan"


def test_a_persons_pick_still_decides_the_capital_in_its_place():
    # Six marked places say the sound; one pick between the same words says
    # which of the two it is there. Elsewhere one pick alone does not outweigh
    # them, as with any other reading; three do.
    bank = ["Zan", "zan", "Zon"]
    marked = [Answered("زن", "Zan", "پیر", "گفت")] * 6
    pick = Answered("زن", "zan", "دست", "ای", by_person=True)
    model = ChoiceModel.train([*marked, pick])
    there = model.probabilities("زن", bank, "دست", "ای")
    assert ranked(there)[0][0] == "zan"
    elsewhere = model.probabilities("زن", bank, "آن", "آمد")
    assert ranked(elsewhere)[0][0] == "Zan"
    often = ChoiceModel.train([*marked, pick, pick, pick])
    assert ranked(often.probabilities("زن", bank, "آن", "آمد"))[0][0] == "zan"


def test_a_function_word_keeps_its_prior_whatever_its_marked_places_say():
    model = ChoiceModel.train([Answered("به", "bah")] * 9)
    probs = model.probabilities("به", ["be", "bah"], function_reading="be")
    assert probs["be"] == pytest.approx(0.9)


def test_an_inflected_form_is_guessed_but_held_below_the_threshold():
    from murfulu.corpus.inflection import Analyser, Held

    pairs = [("بخش", "baxš"), ("چشم", "čašm"), ("خشم", "xašm"), ("پشم", "pašm")]
    model = Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train(pairs),
        choice=ChoiceModel(),
        functions={},
        inflection=Analyser(Held.of([], [], ["بخش"])),
    )
    [word] = model.line("بخشم")
    assert word.source == "inflected"
    assert word.confidence <= model.inflected_cap


def test_an_inflected_form_with_a_half_space_is_held_too():
    from murfulu.corpus.inflection import Analyser, Held

    pairs = [("بی‌کس", "bikas"), ("کسان", "Kasān"), ("بیکس", "bikas")]
    model = Transcriber(
        bank={},
        letters=LetterModel.train(pairs),
        choice=ChoiceModel(),
        functions={},
        inflection=Analyser(Held.of(["بی‌کس"], [], [])),
    )
    [word] = model.line("بی‌کسان")
    assert word.source == "inflected"
    assert word.confidence <= model.inflected_cap


def test_the_lower_bound_is_the_exact_clopper_pearson_one():
    from murfulu.behnevis.stats import lower_bound, needed_without_error

    assert lower_bound(9, 10) == pytest.approx(0.6058, abs=1e-4)  # Beta(0.05; 9, 2)
    assert lower_bound(300, 300) == pytest.approx(0.05 ** (1 / 300))
    assert lower_bound(300, 300) < 0.991  # 300 of 300 proves only about 99 %
    assert lower_bound(0, 10) == 0.0
    assert needed_without_error(0.99) == 299


def test_poets_that_differ_widen_the_bound():
    from murfulu.behnevis.stats import cluster_lower_bound, lower_bound

    alike = [(9, 10)] * 20
    unlike = [(10, 10)] * 10 + [(8, 10)] * 10
    # alike poets: no wider than the answers taken one by one
    assert cluster_lower_bound(alike) == pytest.approx(lower_bound(180, 200))
    assert cluster_lower_bound(unlike) < 0.9
    # the same 180 of 200, as independent answers, claim more certainty
    assert cluster_lower_bound(unlike, 0.05) < lower_bound(180, 200, 0.05) + 0.02


def test_poets_without_a_single_error_do_not_prove_perfection():
    from murfulu.behnevis.stats import cluster_lower_bound

    assert cluster_lower_bound([(10, 10)] * 7, 0.001) == pytest.approx(0.001 ** (1 / 7))


def test_a_function_word_is_not_doubted_by_its_marked_exceptions():
    model = Transcriber(
        bank={"که": ("keh",)},
        letters=LetterModel.train(BANK_PAIRS),
        choice=ChoiceModel(),
        functions={"که": ("ke",)},
        covered={"که": (1, 9)},  # marked mostly where it is another word
    )
    [word] = model.line("که")
    assert (word.latin, word.confidence) == ("ke", pytest.approx(0.9))


def test_alternatives_come_from_the_stems_and_the_next_best_guesses():
    from murfulu.behnevis.inflect import Inflector
    from murfulu.corpus.inflection import Analyser, Held

    pairs = [("بخش", "baxš"), ("چشم", "čašm"), ("خشم", "xašm"), ("رود", "Rud")]
    analyser = Analyser(Held.of(["رود"], [], ["بخش", "رو"]))
    inflector = Inflector(
        analyser, {"رود": ("Rud",)}, {}, {"بخش": ("baxš",), "رو": ("row",)}
    )
    model = Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train(pairs),
        choice=ChoiceModel(),
        functions={},
        inflection=analyser,
        inflector=inflector,
    )
    [baxsam] = model.line("بخشم")
    assert baxsam.latin == "baxšam" and baxsam.confidence <= model.inflected_cap
    # the letter model's guesses follow, without a number that would mislead
    assert all(p is None for _, p in baxsam.candidates[1:])
    [rud] = model.line("رود")
    assert rud.latin == "Rud"
    assert [c for c, _ in rud.candidates] == ["Rud", "ravad", "rovad"]
    assert dict(rud.candidates)["ravad"] is None


def test_the_letter_model_offers_its_next_best_guesses():
    model = LetterModel.train(BANK_PAIRS)
    best = model.guesses("دام", k=3)
    assert best[0][0] == (model.guess("دام") or ("",))[0]
    assert len({latin for latin, _ in best}) == len(best)


def test_after_a_vowel_the_written_ye_is_the_glide():
    from murfulu.behnevis.inflect import Inflector
    from murfulu.corpus.inflection import Analyser, Held

    analyser = Analyser(Held.of([], [], ["گو"]))
    inflector = Inflector(analyser, {}, {}, {"گو": ("gu",)})
    assert "guyam" in inflector.readings("گویم")
    assert "guyim" not in inflector.readings("گویم")
    assert "guyad" in inflector.readings("گوید")
    with_ye = Inflector(Analyser(Held.of([], [], ["زی"])), {}, {}, {"زی": ("zi",)})
    assert with_ye.readings("زییم") == ["ziyim"]


def test_every_reading_of_a_headword_is_inflected():
    from types import SimpleNamespace

    from murfulu.behnevis.inflect import Inflector
    from murfulu.corpus.inflection import Analyser, Held

    rokh = SimpleNamespace(spelling_fa="رخ", latin="rex", all_latin=("rex", "rox"))
    analyser = Analyser(Held.of(["رخ"]))
    inflector = Inflector.from_readings([rokh], analyser)
    assert {"rexhā", "roxhā"} <= set(inflector.readings("رخها"))


def test_va_is_o_inside_a_verse_half_and_va_at_its_start_and_in_prose():
    pairs = [("نگشود", "nagošud"), ("نگشاید", "nagošāyad")]
    model = Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train(pairs),
        choice=ChoiceModel(),
        functions={"و": ("va", "o")},
    )
    inside = model.line("نگشود و نگشاید", verse=True)[1]
    assert (inside.latin, inside.source) == ("o", "function")
    assert inside.confidence == pytest.approx(0.8)  # mid: a rule of thumb
    assert model.line("و نگشاید", verse=True)[0].latin == "va"
    assert model.line("نگشود و نگشاید", verse=False)[1].latin == "va"
    # without knowing verse from prose, و is the function word as before
    assert model.line("نگشود و نگشاید")[1].confidence == pytest.approx(0.9)


def test_a_built_reading_is_as_sure_as_its_pattern_family_measured():
    from murfulu.behnevis.inflect import Inflector
    from murfulu.corpus.inflection import Analyser, Held

    analyser = Analyser(Held.of([], [], ["بخش"]))
    model = Transcriber(
        bank={},
        letters=LetterModel.train([("بخش", "baxš"), ("چشم", "čašm")]),
        choice=ChoiceModel(),
        functions={},
        inflection=analyser,
        inflector=Inflector(analyser, {}, {}, {"بخش": ("baxš",)}),
        inflected_fit={"verb:bare": (74, 100)},
    )
    [word] = model.line("بخشم")
    assert word.latin == "baxšam"
    assert word.confidence == pytest.approx(75 / 102)
    assert model.fitted("verb:na") == model.inflected_cap  # never measured


def test_the_model_is_read_again_when_its_file_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    import os

    from murfulu.behnevis import serve

    loads: list[str] = []
    monkeypatch.setattr(
        serve, "_load", lambda model, changed, snapshot: loads.append(model) or changed
    )
    model = tmp_path / "behnevis.json"
    model.write_text("{}")
    monkeypatch.setenv(serve.PATH_VARIABLE, str(model))

    class _Lexicon:
        snapshot_id = "lexicon-test"

        def __enter__(self) -> "_Lexicon":
            return self

        def __exit__(self, *_: object) -> None:
            return None

    monkeypatch.setattr(serve.Lexicon, "open", staticmethod(lambda: _Lexicon()))
    first = serve.loaded()
    os.utime(model, (1, 1))
    second = serve.loaded()
    assert first != second  # a new modification time is a new cache key


def test_a_persons_picks_move_even_a_function_word():
    marks_only = ChoiceModel.train([Answered("به", "Beh", before="از")] * 20)
    assert marks_only.probabilities(
        "به", ["be", "Beh"], before="از", function_reading="be"
    )["be"] == pytest.approx(0.9)
    picked = ChoiceModel.train(
        [Answered("به", "Beh", before="از", by_person=True)] * 20
    )
    probs = picked.probabilities(
        "به", ["be", "Beh"], before="از", function_reading="be"
    )
    assert probs["Beh"] > probs["be"]
    again = ChoiceModel.from_dict(picked.to_dict())
    assert (
        again.probabilities("به", ["be", "Beh"], before="از", function_reading="be")
        == probs
    )


def test_picks_are_read_against_the_current_bank_and_keep_their_poet(tmp_path: Path):
    import json

    from murfulu.behnevis.picks import picks_from

    rows = [
        {
            "spelling_fa": "دل",
            "latin": "Del",
            "in_bank": False,
            "before": "ما",
            "after": None,
            "heading": "حافظ · غزلیات · غزل ۳",
        },
        {
            "spelling_fa": "آرد",
            "latin": "ārad",
            "in_bank": True,
            "before": None,
            "after": None,
            "heading": "سعدی · گلستان",
        },
    ]
    path = tmp_path / "picks.jsonl"
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    found = picks_from(path, {"دل": ("Dal", "Del"), "آرد": ("Ārd",)}, {})
    # Del is in the bank now, whatever the saved flag says; ārad is not
    assert [(a.spelling, a.reading, a.author, a.by_person) for a in found] == [
        ("دل", "Del", "حافظ", True)
    ]


def test_picks_move_the_verse_rule_for_va_too():
    pairs = [("نگشود", "nagošud"), ("نگشاید", "nagošāyad")]
    picks = [Answered("و", "va", before="نگشود", after="نگشاید", by_person=True)] * 10
    model = Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train(pairs),
        choice=ChoiceModel.train(picks),
        functions={"و": ("va", "o")},
    )
    word = model.line("نگشود و نگشاید", verse=True)[1]
    assert word.latin == "va"


def test_one_pick_does_not_lift_the_va_rule_to_sure():
    pairs = [("نگشود", "nagošud"), ("نگشاید", "nagošāyad"), ("رفت", "raft")]
    model = Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train(pairs),
        choice=ChoiceModel.train([Answered("و", "o", by_person=True)]),
        functions={"و": ("va", "o")},
    )
    word = model.line("رفت و رفت", verse=True)[1]
    assert word.latin == "o" and word.confidence < 0.9


def test_an_ending_after_a_half_space_is_read_apart(transcriber: Transcriber):
    """کار‌ای is کار *Kār* and the ending ای *-i*; the key alone loses the cut."""
    [word] = transcriber.line("کار‌ای")
    assert word.latin == "Kāri"
    [plural] = transcriber.line("دست‌ها")
    assert plural.latin == "Dasthā"


def test_a_readings_word_classes_come_from_the_bank_by_reading():
    from murfulu.behnevis.transcribe import classes_from

    model = Transcriber(
        bank=bank_from([("بزرگ", "bozorg"), ("دستور", "Dastur")]),
        letters=LetterModel.train([("بزرگ", "bozorg")]),
        choice=ChoiceModel(),
        classes=classes_from(
            [
                ("بزرگ", "bozorg", ["برنام"]),
                ("بزرگ", "Bazrag", ["نام"]),
                ("دستور", "Dastur", ["نام"]),
            ]
        ),
    )
    assert model.word_classes("بزرگ", "bozorg") == ("برنام",)
    assert model.word_classes("بزرگ", "Bozorg") == ()  # a case the bank lacks
    # A word and an ending after a half-space: the word's classes.
    assert model.word_classes("دستور‌های", "Dasturhāy") == ("نام",)
