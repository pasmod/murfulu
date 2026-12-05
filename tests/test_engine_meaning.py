"""Grouping repeated forms, and saying what a word means."""

from dataclasses import replace

import pytest

from murfulu.engine import (
    Word,
    apply,
    compose,
    deduplicate,
    generate,
)
from murfulu.engine.meaning import Accepted, VerbSaid, fill, opening
from murfulu.rules.pack import load

PACK = load()
ROW = Word("row", "رو", "karbon_do")


# -- meaning -----------------------------------------------------------------
#
# Since 2026-12-05 a sentence belongs to the rule and only the sentences the
# linguist accepted are shown (his answers L10, L10b). The engine is handed
# them; it never reads the store itself.

NAMAKDAN = apply(PACK, PACK.by_id("N-048"), Word("namak", "نمک", "nam"))
ACCEPTED = {"N-048": ("ظرف یا جایی که {پایه} را در آن نگه می‌دارند",)}


def test_the_meaning_the_build_plan_names():
    """The word namak + dān is the vessel salt is kept in."""
    assert NAMAKDAN.latin == "Namakdān"
    assert NAMAKDAN.fa == "نمکدان"

    meaning = compose(PACK, NAMAKDAN, ACCEPTED)
    assert meaning.text_fa == "ظرف یا جایی که نمک را در آن نگه می‌دارند"
    assert meaning.rule_id == "N-048"
    assert meaning


def test_nothing_accepted_means_no_meaning():
    """Silence, not invention: a draft he has not accepted is never shown."""
    assert not compose(PACK, NAMAKDAN)
    assert not compose(PACK, NAMAKDAN, {})
    meaning = compose(PACK, NAMAKDAN, {"N-062": ("جایی که {پایه} است",)})
    assert meaning.text_fa is None
    assert meaning.rule_id is None


def test_a_rule_with_two_meanings_shows_both_in_order():
    """L10: one rule may carry several meanings; each is its own sentence."""
    gah = apply(PACK, PACK.by_id("N-068"), Word("dāneš", "دانش", "nam"))
    meaning = compose(PACK, gah, {"N-068": ("جای {پایه}", "هنگام {پایه}")})
    assert meaning.texts_fa == ("جای دانش", "هنگام دانش")
    assert meaning.text_fa == "جای دانش"


#: Rule 8, kam-, as drafted: one sentence for a noun, one for a present stem.
KAM = {
    "N-106": (
        Accepted("کسی یا چیزی که {پایه} کم دارد", ("nam", "karnam")),
        Accepted("کسی یا چیزی که کم {می‌کند}", ("karbon_do",)),
    )
}


def test_a_sense_for_another_kind_of_base_is_left_out():
    """S62, decided 2026-12-05: where the senses differ by the base, one fits.

    کم‌زور is someone with little strength, not someone who «زور»s little;
    کم‌خوان is someone who reads little, not someone short of «خوان».
    """
    zur = apply(PACK, PACK.by_id("N-106"), Word("zur", "زور", "nam"))
    assert zur.path[-1].base_class == "nam"
    assert compose(PACK, zur, KAM).texts_fa == ("کسی یا چیزی که زور کم دارد",)

    xan = apply(PACK, PACK.by_id("N-106"), Word("xān", "خوان", "karbon_do"))
    assert xan.path[-1].base_class == "karbon_do"
    read = VerbSaid.of("خواندن", "خوان", "xān")
    assert compose(PACK, xan, KAM, verb=read).texts_fa == ("کسی یا چیزی که کم می‌خواند",)
    # Without its verb the stem's sentence cannot be said, and the noun's is
    # not for a stem: nothing, rather than «کسی که خوان کم دارد».
    assert not compose(PACK, xan, KAM)


def test_senses_the_base_cannot_tell_apart_are_all_kept():
    """-gāh is a place in دانشگاه and a time in سحرگاه; دانش does not say which."""
    gah = apply(PACK, PACK.by_id("N-068"), Word("dāneš", "دانش", "nam"))
    both = {"N-068": (Accepted("جای {پایه}"), Accepted("هنگام {پایه}"))}
    assert compose(PACK, gah, both).texts_fa == ("جای دانش", "هنگام دانش")


def test_a_base_of_unrecorded_kind_hides_no_sense():
    """A step that does not say what it was applied to picks nothing out."""
    zur = apply(PACK, PACK.by_id("N-106"), Word("zur", "زور", "nam"))
    unrecorded = replace(zur, path=(replace(zur.path[-1], base_class=""),))
    assert compose(PACK, unrecorded, KAM).texts_fa == ("کسی یا چیزی که زور کم دارد",)


def test_the_sentence_is_the_last_rules():
    """A two-step word means what its last step makes of the first.

    *namakdānidan* is built by V-003 on *Namakdān*; the sentence is V-003's,
    and the base it talks about is نمکدان, not نمک.
    """
    (two_steps,) = (
        form
        for form in generate(PACK, Word("namak", "نمک", "nam"), max_depth=2).forms
        if [step.rule_id for step in form.path] == ["N-048", "V-003"]
    )
    assert not compose(PACK, two_steps, ACCEPTED)
    meaning = compose(PACK, two_steps, {"V-003": ("کاری با {پایه} کردن",)})
    assert meaning.text_fa == "کاری با نمکدان کردن"


def test_the_meaning_talks_about_the_persian_base():
    """The reader reads Persian, so the sentence names the Persian word."""
    text = compose(PACK, NAMAKDAN, ACCEPTED).text_fa
    assert text is not None
    assert "نمک" in text
    assert "namak" not in text


def test_the_base_meaning_is_filled_when_given():
    sentences = {"N-048": ("ظرفِ {پایه}، یعنی {معنای پایه}",)}
    meaning = compose(PACK, NAMAKDAN, sentences, base_meaning="ملح")
    assert meaning.text_fa == "ظرفِ نمک، یعنی ملح"


def test_a_sentence_that_needs_the_base_meaning_is_left_out_without_it():
    """Never half-filled: without a definition the sentence is dropped."""
    sentences = {"N-048": ("{معنای پایه}", "ظرف {پایه}")}
    assert compose(PACK, NAMAKDAN, sentences).texts_fa == ("ظرف نمک",)
    assert not compose(PACK, NAMAKDAN, {"N-048": ("{معنای پایه}",)})


@pytest.mark.parametrize(
    ("definition", "cut", "expected"),
    [
        ("(اِ) ملح. نمک طعام.", False, "ملح"),
        ("[ اَ ] (ص مرکب) کسی که سخن گوید؛ ناطق.", False, "کسی که سخن گوید"),
        ("چیزی بلند و بی‌پایان", True, "چیزی بلند و بی‌پایان…"),
        ("چیزی کامل", False, "چیزی کامل"),
        ("(اِ)", False, None),
        (None, False, None),
    ],
)
def test_the_opening_of_a_definition(
    definition: str | None, cut: bool, expected: str | None
) -> None:
    """L10c: the first sense, without its grammatical notes; a cut one says so."""
    assert opening(definition, cut) == expected


def test_fill_leaves_no_placeholder_behind():
    assert fill("{پایه} و {پایه}", "گل") == "گل و گل"
    assert fill("{معنای پایه}", "گل") is None


# -- grouping ----------------------------------------------------------------


def test_a_form_reached_two_ways_appears_once_with_two_paths():
    groups = deduplicate(generate(PACK, ROW, max_depth=1).forms)
    both = next(g for g in groups if g.latin == "ravāndan")
    assert len(both.paths) == 2
    assert {p[0].rule_id for p in both.paths} == {"V-001", "V-002"}


def test_grouping_reduces_the_count_without_losing_a_path():
    forms = generate(PACK, ROW, max_depth=2).forms
    groups = deduplicate(forms)
    assert len(groups) < len(forms)
    assert sum(len(g.paths) for g in groups) == len(forms)


def test_the_shortest_path_comes_first():
    for group in deduplicate(generate(PACK, ROW, max_depth=2).forms):
        lengths = [len(p) for p in group.paths]
        assert lengths == sorted(lengths)
        assert group.depth == lengths[0]
        assert group.shortest_path == group.paths[0]


def test_case_is_not_folded():
    """Gofte the noun and gofte the adjective are two different words."""
    noun = Word("Gofte", "گفته", "nam")
    adjective = Word("gofte", "گفته", "barnam")
    groups = deduplicate(
        generate(PACK, noun, max_depth=1).forms
        + generate(PACK, adjective, max_depth=1).forms
    )
    keys = {g.key for g in groups}
    assert len({k for k in keys if k[0].lower() == k[0]}) > 0


def test_the_word_class_is_part_of_the_key():
    """The same string in two classes stays two words."""
    forms = generate(PACK, Word("row", "رو", "karbon_do"), max_depth=1).forms
    rave = [g for g in deduplicate(forms) if g.latin.lower() == "rave"]
    assert len(rave) > 1, "Rave the noun and rave the participle are different"
    assert len({g.word_class for g in rave}) == len(rave)


def test_grouping_is_stable():
    forms = generate(PACK, ROW, max_depth=2).forms
    assert [g.key for g in deduplicate(forms)] == [g.key for g in deduplicate(forms)]


def test_a_grouped_forms_base_is_its_shortest_derivations():
    """The base named is the one the first path was applied to.

    It was the first-found derivation's, so a word reached directly and
    through another built word could name that other word as its base, and a
    meaning sentence of the shortest path's rule was filled with it.
    """
    # Two starting points, as for a word read two ways: each run is shortest
    # first, but the second run's one-step forms come after the first's
    # two-step ones. Under the old rule *Bolandvāre* named بلندوار its base.
    forms = [
        form
        for base in (Word("boland", "بلند", "barnam"), Word("Boland", "بلند", "nam"))
        for form in generate(PACK, base, max_depth=2).forms
    ]
    mixed = 0
    for group in deduplicate(forms):
        members = [f for f in forms if (f.latin, f.word_class) == group.key]
        shortest = min(len(f.path) for f in members)
        bases = {f.base_fa for f in members if len(f.path) == shortest}
        assert group.base_fa in bases, group.latin
        mixed += len({f.base_fa for f in members}) > 1
    assert mixed, "no form was reached from two bases; the test proves nothing"


# -- the verb of a stem: «{کارواژه}» and «{می‌کند}» --------------------------
#
# The samples the project lead approved on 2026-12-05 say «کسی که می‌رود»
# where the drafts said «کسی که کار «رو» را انجام می‌دهد»: the verb a stem
# belongs to, named as a dictionary names it.

DOES = "{می‌کند}"


@pytest.mark.parametrize(
    ("stem_fa", "stem_latin", "said"),
    [
        ("کن", "kon", "می‌کند"),
        ("رو", "row", "می‌رود"),
        ("گو", "gu", "می‌گوید"),
        ("زا", "zā", "می‌زاید"),
        ("آ", "ā", "می‌آید"),
        ("ده", "deh", "می‌دهد"),
        ("آموز", "āmuz", "می‌آموزد"),
        ("روی", "ru", "می‌روید"),
        ("زی", "zi", "می‌زید"),
        ("گری", "geri", "می‌گرید"),
    ],
)
def test_the_present_of_a_stem(stem_fa: str, stem_latin: str, said: str) -> None:
    """-ad after a consonant, -yad after a vowel, read off the Latin."""
    from murfulu.engine.meaning import present

    assert present(stem_fa, stem_latin) == said


def test_the_verb_placeholders_are_filled_from_the_verb() -> None:
    from murfulu.engine.meaning import VerbSaid

    verb = VerbSaid.of("رفتن", "رو", "row")
    assert (
        fill(f"کسی که {DOES}، یا {{کارواژه}} پیشهٔ اوست", "رو", verb=verb)
        == "کسی که می‌رود، یا رفتن پیشهٔ اوست"
    )


def test_a_sentence_on_a_verb_is_left_out_without_one() -> None:
    """Never half-filled: no verb known, no sentence."""
    assert fill(f"کسی که {DOES}", "رو") is None
    assert fill("خودِ {کارواژه}", "رو") is None
    ravande = apply(PACK, PACK.by_id("V-022"), ROW)
    assert not compose(PACK, ravande, {"V-022": (f"کسی که {DOES}",)})
