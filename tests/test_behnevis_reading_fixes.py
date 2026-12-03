"""Two readings the sample texts of 2026-12-03 showed wrong, and their fixes.

«است» was read *Est*: the bank holds Ost, Est and ast, the corpus could not
choose, and the tie fell to Est. «سینۀ» had no reading at all: the one letter
«ۀ» kept the word from its bank entry سینه. Hand-made words; no corpus text.
"""

from __future__ import annotations

from murfulu.behnevis.choice import ChoiceModel
from murfulu.behnevis.letters import LetterModel
from murfulu.behnevis.transcribe import (
    FUNCTION,
    Transcriber,
    bank_from,
    key,
    load_function_readings,
)
from murfulu.behnevis.writing import text, write

PAIRS = [("است", "Ost"), ("است", "Est"), ("است", "ast"), ("سینه", "Sine")]


def _model() -> Transcriber:
    return Transcriber(
        bank=bank_from(PAIRS),
        letters=LetterModel.train(PAIRS),
        choice=ChoiceModel(),
    )


def test_the_copula_is_read_ast_against_the_banks_tie():
    assert load_function_readings()["است"] == ("ast",)
    [word] = _model().line("است")
    assert (word.latin, word.source) == ("ast", FUNCTION)
    assert word.confidence >= 0.9  # the reading screen's *sure* level
    assert {latin for latin, _ in word.candidates} == {"ast", "Est", "Ost"}


def test_the_ezafe_hamza_on_he_is_keyed_as_the_plain_he():
    assert key("سینۀ") == key("سینهٔ") == key("سینه") == "سینه"
    assert key("مسئله") == "مسئله"  # a hamza on another letter stays
    [word] = _model().line("سینۀ")
    assert word.latin == "Sine"
    # The writing rules read the ezafe from the word as written (rule 17),
    # with the glide after -e as the Persian spells it (L62's proposal).
    pieces = write([("سینۀ", "", key("سینۀ"), word.latin)], start=False)
    assert text(pieces) == "Sineyé"
