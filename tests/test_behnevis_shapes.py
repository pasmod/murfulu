"""The sound shapes the bank attests, for ranking guesses (``.behnevis.shapes``)."""

from __future__ import annotations

from murfulu.behnevis.choice import ChoiceModel
from murfulu.behnevis.letters import LetterModel
from murfulu.behnevis.shapes import Shapes, parts
from murfulu.behnevis.transcribe import Transcriber, bank_from

BANK = ["Hekmat", "Qesmat", "Rahmat", "dast", "kard", "Šahr", "Ostād"] * 3
#: Shapes held exactly three times: the run *stk* inside, *tr* at the start.
ATTESTED = ["dastkeš", "Mastkon", "Pustkan", "Trāktor", "Trāmvā", "Trāns"]


def test_a_reading_is_taken_apart_into_its_shapes():
    assert parts("Hekmt") == ("h", "kmt", [], [])
    assert parts("Ostād") == ("", "d", [], [])
    assert parts("mvzuˈ") == ("mvz", "ˈ", [], [])
    assert parts("tašuiš") == ("t", "š", [], ["ui"])
    assert parts("dastkeš") == ("d", "š", ["stk"], [])
    # A doubled letter the text's shadda marks is one consonant lengthened.
    assert parts("haqqdāri") == ("h", "", ["qqd"], [])
    assert parts("haqqdāri", doubled=True) == ("h", "", [], [])
    assert parts("ihbbehm", doubled=True) == ("", "hm", ["hbb"], [])


def test_a_shape_fits_where_the_bank_has_it_often_enough():
    shapes = Shapes.from_readings(BANK)
    assert shapes.fits("hekmat") and shapes.fits("rahmat")
    assert not shapes.fits("hekmt")  # three consonants end it
    assert not shapes.fits("mvzuˈ")  # two consonants start it
    assert not shapes.fits("tašuiš")  # u and i side by side
    # Two consonants may end any Arabic loan: not checked (lotf, haml).
    assert shapes.fits("lotf")


def test_a_shape_counts_as_attested_from_the_least_number_of_readings():
    shapes = Shapes.from_readings(BANK + ATTESTED)
    assert shapes.inside["stk"] == 3 and shapes.starts["tr"] == 3
    assert shapes.fits("bastkār") and shapes.fits("trāmpā")
    assert not shapes.fits("dastgir")  # stg: never held
    assert not shapes.fits("plān")  # pl: never held
    stricter = Shapes.from_readings(BANK + ATTESTED, least=4)
    assert not stricter.fits("bastkār") and not stricter.fits("trāmpā")


class _Letters(LetterModel):
    """A letter model whose guesses are given."""

    def __init__(self, guesses: list[tuple[str, float]]) -> None:
        super().__init__()
        self.given = guesses

    def guess(self, spelling: str) -> tuple[str, float] | None:
        return self.given[0]

    def guesses(
        self, spelling: str, k: int = 4, beam: int = 16
    ) -> list[tuple[str, float]]:
        return self.given[:k]


def _model(guesses: list[tuple[str, float]], **settings: bool) -> Transcriber:
    # One spelling each, so the bank keeps every reading (bank_from drops a
    # reading held twice under one spelling).
    return Transcriber(
        bank=bank_from((f"x{i}", latin) for i, latin in enumerate(BANK)),
        letters=_Letters(guesses),
        choice=ChoiceModel(),
        **settings,
    )


def test_the_likeliest_guess_with_an_attested_shape_is_taken():
    model = _model([("hekmt", 0.57), ("hekmat", 0.43)])
    [word] = model.line("حکمت")
    assert (word.latin, word.confidence) == ("hekmat", 0.43)
    # Switched off, or where no guess fits, the first stands.
    assert _model([("hekmt", 0.57)]).line("حکمت")[0].latin == "hekmt"
    off = _model([("hekmt", 0.57), ("hekmat", 0.43)], use_shapes=False)
    assert off.line("حکمت")[0].latin == "hekmt"


def test_the_word_own_signs_rank_above_the_shapes():
    """The review of 2026-12-12: a sukun and a shadda the guess must keep."""
    # Its sukun confirms abrband; the shapes alone would take abarband.
    guesses = [("abrband", 0.48), ("abarband", 0.22)]
    assert _model(guesses).line("ابربند")[0].latin == "abarband"
    assert _model(guesses).line("اَبْرْبَند")[0].latin == "abrband"
    # The shadda's doubled q is one consonant to the shapes: haqqdāri stands.
    shadda = [("haqqdāri", 0.63), ("haqdāri", 0.2)]
    assert _model(shadda).line("حقّداری")[0].latin == "haqqdāri"
    # Without the shadda the double before d is the model's slip.
    assert _model(shadda).line("حقداری")[0].latin == "haqdāri"
