"""The Daneshnameh sample: the program's Behnevis beside a machine-made Latin."""

from __future__ import annotations

from murfulu.behnevis import second_reading as sr
from murfulu.behnevis import writing


def _kind(ai: str, ours: str) -> list[str]:
    return [d.kind for d in sr.compare(ai, ours).differences]


def test_every_difference_is_sorted_by_what_decides_it():
    assert _kind("Elmé barin", "Elm barin") == ["ezafe_unwritten"]
    assert _kind("ān ast", "ānst") == ["ast"]
    assert _kind("be Feˈlé māst", "bafal māst") == ["preposition"]
    assert _kind("harčand goft", "har čand goft") == ["conjunction"]
    assert _kind("harče goft", "har če goft") == ["pronoun"]
    assert _kind("Joftbudan va", "joft budan va") == ["verbal_noun"]
    assert _kind("Ammā goft", "Amā goft") == ["tashdid"]
    assert _kind("ke bovad", "ke bud") == ["old_form"]
    assert _kind("ke Gune ast", "ke gune ast") == ["capital"]
    assert _kind("raft. Va goft", "raft va goft") == ["sentence_start"]
    assert _kind("Čizí hast", "Čizi hast") == ["stressed_i"]
    assert _kind("Guneyí ast", "Gunei ast") == ["stressed_i_vowel"]
    assert _kind("Elm ast", "alam ast") == ["reading"]
    assert _kind("ke Elm", "ke سینۀ") == ["unread"]


def test_the_perfect_is_told_from_the_copula():
    """Rule 8: rafteast is the program following it, ānst a misread old spelling."""
    assert _kind("rafte ast", "rafteast") == ["perfect_ours"]
    assert _kind("rafteast", "rafte ast") == ["perfect"]
    assert _kind("narafte ast.", "narafteast.") == ["perfect_ours"]
    assert sr.KINDS["perfect_ours"].side == sr.OURS
    assert sr.KINDS["perfect"].side == sr.AI


def test_a_small_letter_where_both_start_a_sentence_is_not_a_noun_question():
    assert _kind("raft. Va goft", "raft. va goft") == ["start_capital"]
    assert _kind("raft. va goft", "raft. Va goft") == ["start_capital_ours"]


def test_a_word_only_the_program_wrote_is_a_difference_too():
    found = sr.compare("Elm ast", "Elm va ast")
    assert [(d.ai, d.ours, d.kind) for d in found.differences] == [
        ("—", "va", "missing")
    ]
    assert [k for _, k in found.ours_tokens] == [None, "missing", None]
    assert found.counts["missing"] == 1 and found.counts["same"] == 2
    # In order among the others.
    found = sr.compare("Elmé ast", "Elm va ast")
    assert [d.ours for d in found.differences] == ["Elm", "va"]


def test_an_arabic_sentence_is_the_question_not_a_rule():
    found = sr.compare("Besmellāhé rahim. Āqāzé", "Bosam rahim Āqāz", arabic_words=2)
    assert [d.kind for d in found.differences] == ["arabic", "ezafe_unwritten"]
    assert sr.KINDS["arabic"].question == "L66"


def test_the_counts_and_the_marked_tokens_agree():
    found = sr.compare("Har Elmírā Čizí hast.", "Har alamirā Čizi hast.")
    assert found.counts["words"] == 4 and found.counts["same"] == 2
    assert [k for _, k in found.ai_tokens] == [None, "reading", "stressed_i", None]
    assert [k for _, k in found.ours_tokens] == [None, "reading", "stressed_i", None]


def test_every_kind_names_a_rule_the_book_has_or_none():
    for kind in sr.KINDS.values():
        assert kind.side in (sr.AI, sr.OURS, sr.OPEN, sr.NONE)
        if kind.rule is not None:
            assert not writing.moved(kind.rule), kind.key
            assert writing.shown(kind.rule).isdigit(), kind.key
        else:
            assert kind.side in (sr.NONE, sr.OPEN)


def test_every_kind_has_its_persian_and_no_text_is_left_over():
    said = sr.texts()
    assert set(said) == set(sr.KINDS)
    assert all(one["label_fa"] and one["what_fa"] for one in said.values())


def test_the_sample_is_filed_whole():
    data = sr.load()
    paragraphs = [p for page in data["pages"] for p in page["paragraphs"]]
    assert len(data["pages"]) == 10 and len(paragraphs) == 35
    assert data["source"]["sha256"].startswith("f65c18c1")
    assert [p["arabic_words"] for p in paragraphs if p.get("question")] == [15]
    assert all("\u2060" not in p["ai"] + p["fa"] for p in paragraphs)
