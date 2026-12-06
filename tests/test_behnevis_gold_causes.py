"""The causes of the differences from the linguist's examples.

``murfulu.behnevis.gold_causes`` sorts each differing word into a cause and
a kind (a: ours or karbon's; b: the rule unclear; c: the example against its
own rule) from :class:`Facts` the measure collects. Tested on hand-made
facts, so no model is needed.
"""

from __future__ import annotations

from murfulu.behnevis.gold_causes import Facts, classify, half, load, parts


def _cause(gold: str, verdict: str, system: str, **facts: object) -> str:
    return classify(Facts(gold=gold, verdict=verdict, system=system, **facts))  # type: ignore[arg-type]


def test_the_halves_split_whole_rules_and_poems():
    assert half("r18-010", "18") == "dev"
    assert half("r20-060", "20") == "held"
    assert half("r24-khayyam", "24") == "held"
    assert half("r24-hafez", "24") == "dev"


def test_an_example_against_its_own_rule():
    assert _cause("Šāer", "reading", "Šāˈer") == "c_glottal_unwritten"


def test_a_rule_that_does_not_cover_the_case():
    assert _cause("Kiluí", "reading", "Kiluyí") == "b_glide"


def test_a_full_stop_the_corpus_lacks_is_the_input_not_a_question():
    """Rule 24 settles L61 (2026-12-06): capitals only after a full stop.

    The linguist punctuated his poems; the corpus's text has no full stops,
    so the difference is the input's, kind a.
    """
    assert _cause("Čo", "capital", "čo", verse=True, first=True) == "b_verse_capital"
    assert load().kind("b_verse_capital") == "a"


def test_an_answered_question_is_no_longer_a_cause():
    """He answered L58, L59 and L60 on 2026-12-05, each as the rule says.

    His examples are corrected by the rulings, so a difference the old tests
    would still find is ours: «qavi» before «dār» is an adjective, which the
    bank lacks, not the nām of a compound verb.
    """
    causes = load()
    for cause in ("c_pronoun_apart", "b_counted_noun", "b_light_verb_noun"):
        assert not causes.asked(cause)
    assert _cause("Be", "joining", "Beman") == "a_joining"
    assert _cause("ruz", "capital", "Ruz", before="se").startswith("a_")
    assert (
        _cause("qavi", "capital", "Qavi", next_spelling="دار", readings=((),))
        == "a_bank_missing"
    )
    # Withdrawn on 2026-12-06 as settled by rules 18, 21 and 23: what is left
    # is sorted among our own kinds.
    for cause in ("c_stressed_list", "c_conjunction_apart"):
        assert not causes.asked(cause)
    assert _cause("basi", "rule", "basí").startswith("a_")
    assert causes.asked("b_glide")


def test_ours_or_karbons():
    # The spelling is not in the bank: karbon's.
    assert _cause("yuro", "reading", "yvaru", readings=((),)) == "a_bank_missing"
    # The bank has the word, in the other case only: karbon's.
    assert _cause("Dust", "capital", "dust", readings=(("dust",),)) == "a_bank_reading"
    # The bank has the linguist's reading; the model chose another: ours.
    assert _cause("Golé", "reading", "Gel", readings=(("Gol", "Gel"),)) == "a_choice"
    # A verb form the stems build: ours.
    assert (
        _cause(
            "dāram", "reading", "Dārem", readings=(("Dārem",),), verb_forms=("dāram",)
        )
        == "a_class"
    )
    # A known word with an ending (to + am): ours, not a gap in the bank.
    assert (
        _cause("toam", "reading", "tavām", readings=((),), parts=("toam",)) == "a_class"
    )
    assert _cause("Sagé", "ezafe", "Sag") == "a_ezafe"


def test_parts_split_an_ending_off_a_known_word():
    held = {"تو": ("to",), "ما": ("mā",)}
    assert "toam" in parts("توام", held)
    assert "māst" in parts("ماست", held)
    assert parts("کتاب", held) == ()
    assert "a_choice" in load().causes


def test_a_conjunction_of_the_list_written_apart_is_ours_since_rule_21():
    assert _cause("az", "joining", "azinruy") == "a_joining"
