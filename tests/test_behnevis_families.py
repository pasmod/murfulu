"""The bank's word families as a prior on its readings: ``murfulu.behnevis.families``.

Editions vowel the unusual reading of a spelling, so the marked corpus
over-counts it (*Gel* for گل); the bank's words built on each reading are a
second witness (DECISIONS 2026-12-03, sixth). Tested on a hand-made bank.
"""

from __future__ import annotations

import pytest

from murfulu.behnevis.choice import Answered, ChoiceModel
from murfulu.behnevis.families import Families
from murfulu.behnevis.letters import LetterModel
from murfulu.behnevis.transcribe import Transcriber, bank_from

PAIRS = [
    ("گل", "Gol"),
    ("گل", "Gel"),
    ("گلاب", "Golāb"),
    ("گلدان", "Goldān"),
    ("گلستان", "Golestān"),
    ("گلکار", "Gelkār"),
    ("سرخگل", "Sorxgol"),
    ("کوه", "Kuh"),
    ("کوه", "Kovve"),
    ("کوهستان", "Kuhestān"),
    ("خواه", "Xāh"),
    ("خواه", "xāh"),
    ("خواهش", "Xāheš"),
]


def _families() -> Families:
    return Families(bank_from(PAIRS))


def test_words_that_begin_or_end_with_the_spelling_count_for_their_reading():
    found = _families().counts("گل", ["Gol", "Gel"])
    # گلاب، گلدان، گلستان and سرخگل for Gol; گلکار for Gel.
    assert found == {"Gol": 4, "Gel": 1}
    assert _families().counts("کوه", ["Kuh", "Kovve"]) == {"Kuh": 1, "Kovve": 0}


def test_readings_that_differ_only_in_case_share_their_count():
    assert _families().counts("خواه", ["Xāh", "xāh"]) == {"Xāh": 1, "xāh": 1}


def test_the_family_outweighs_the_marked_counts_only_in_proportion():
    model = ChoiceModel.train([Answered("گل", "Gel")] * 3 + [Answered("گل", "Gol")] * 2)
    alone = model.probabilities("گل", ["Gol", "Gel"])
    assert alone["Gel"] > alone["Gol"]
    weighed = model.probabilities("گل", ["Gol", "Gel"], family={"Gol": 40, "Gel": 4})
    assert weighed["Gol"] > weighed["Gel"]
    # Without answers the family decides; with none either, the readings tie.
    assert ChoiceModel().probabilities("کوه", ["Kuh", "Kovve"], family={"Kuh": 9})[
        "Kuh"
    ] == pytest.approx(10 / 11)
    tie = ChoiceModel().probabilities("کوه", ["Kuh", "Kovve"], family={})
    assert tie["Kuh"] == tie["Kovve"]


def test_a_small_or_empty_family_does_not_outweigh_many_answers():
    model = ChoiceModel.train([Answered("دل", "Del")] * 30)
    alone = model.probabilities("دل", ["Del", "Dal"])
    # Silence is not a tie: thirty answers stay as sure as without the family.
    assert model.probabilities("دل", ["Del", "Dal"], family={}) == alone
    # Two words built on Dal weigh as two answers, not as thirty.
    weighed = model.probabilities("دل", ["Del", "Dal"], family={"Dal": 2})
    assert weighed["Del"] > 0.9


def _transcriber(answers: list[Answered]) -> Transcriber:
    return Transcriber(
        bank=bank_from(PAIRS),
        letters=LetterModel.train(PAIRS),
        choice=ChoiceModel.train(answers),
        functions={},
    )


def test_the_family_orders_the_readings_but_never_raises_the_confidence():
    model = _transcriber([Answered("گل", "Gel")] * 3 + [Answered("گل", "Gol")] * 2)
    word = model.word("گل", "گل", None, None)
    assert word.latin == "Gol"
    # No surer than the marked answers alone make Gol: (2 + 0.5) / 6.
    assert word.confidence <= 2.5 / 6 + 1e-9
    # Without answers, a tie the alphabet broke (Kovve) now goes to Kuh, at
    # the confidence of a tie (times the prior that the bank holds the right
    # reading at all).
    model = _transcriber([])
    word = model.word("کوه", "کوه", None, None)
    assert word.latin == "Kuh"
    assert word.confidence == pytest.approx(0.5 * model.covered_prior)


def test_the_family_can_be_switched_off():
    model = _transcriber([Answered("گل", "Gel")] * 3 + [Answered("گل", "Gol")] * 2)
    model.use_families = False
    assert model.word("گل", "گل", None, None).latin == "Gel"
