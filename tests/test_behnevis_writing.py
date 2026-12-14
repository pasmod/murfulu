"""The writing rules of the Behnevis book (version 1) on a line of readings.

``murfulu.behnevis.writing`` joins what the book writes together and puts the
capitals; where the words alone cannot decide, it leaves an open note with
the rule's number. Tested on hand-made lines, with readings given, so no
model is needed; ``murfulu.behnevis.sample`` on one line too.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from murfulu.behnevis import writing
from murfulu.behnevis.sample import lay_out_line
from murfulu.behnevis.writing import Piece, annotate_line, text, write


def _line(*words: str | tuple[str, str], **options: Any) -> list[Piece]:
    """Words as «فارسی=latin», or (that, punctuation after it)."""
    parts = []
    for word in words:
        item, after = (word, "") if isinstance(word, str) else word
        fa, _, latin = item.partition("=")
        parts.append((fa, after, fa, latin or None))
    options.setdefault("start", False)
    return write(parts, **options)


def _notes(pieces: list[Piece]) -> list[tuple[str, str, bool]]:
    return [(n.rule, n.what, n.done) for p in pieces for n in p.notes]


def test_ra_and_the_endings_join_the_word_before():
    assert text(_line("کتاب=Ketāb", "را=rā")) == "Ketābrā"
    assert text(_line("کتاب=Ketāb", "ها=hā")) == "Ketābhā"
    assert text(_line("رفته=rafte", "اند=and")) == "rafteand"
    # A half-space before a space is Persian's, not Behnevis's.
    assert text(_line(("رایض=Rāyez", "\u200c"), "چاکر=Čāker")) == "Rāyez Čāker"
    # Punctuation between: no host, written as it stands.
    assert text(_line(("کتاب=Ketāb", "،"), "را=rā")) == "Ketāb, rā"
    # An ending that is also a word of its own is joined, and left open.
    pieces = _line("سرد=sard", "تر=tar")
    assert text(pieces) == "sardtar"
    assert ("14", "ending_word", False) in _notes(pieces)


def test_a_marker_joins_a_pronoun_not_a_noun():
    pieces = _line("به=be", "من=man")
    assert text(pieces) == "beman" and ("11", "pronoun", True) in _notes(pieces)
    assert text(_line("به=be", "خانه=Xāne")) == "be Xāne"
    # «این» alone stands for a noun; before one it goes with it. A guess: open.
    alone = _line("به=be", "این=in", ("نگاه=Negāh", ""), "کن=kon")
    assert text(alone) == "be in Negāh kon"
    assert ("11", "pronoun_alone", False) in _notes(alone)
    assert text(_line("به=be", "این=in")) == "bein"
    # A next word without a reading says nothing: the words stay apart.
    assert text(_line("از=az", "آن=ān", "سینۀ")) == "az ān سینۀ"


def test_a_marker_joins_a_pronoun_with_the_copula():
    """«نسخه ۲»: «ke hame Ālam azust», «xorram azānam», but «barāyé tost»."""
    assert text(_line("از=az", "اوست=ust")) == "azust"
    assert text(_line("از=az", "آنم=ānam", "که=ke")) == "azānam ke"
    assert text(_line("به=be", "توست=tost")) == "betost"
    # The book writes «barāyé tost» apart, in its rule 19.
    assert text(_line("برای=barāy", "توست=tost")) == "barāyé tost"
    # The same letters read as another word stay apart.
    assert text(_line("از=az", "ماست=Māst")) == "az Māst"


def test_a_verb_prefix_joins_the_verb():
    assert text(_line("می=mi", "رود=ravad")) == "miravad"
    # Before a capital the reading is a noun: «می» may be wine.
    pieces = _line("می=mey", "ناب=Nāb")
    assert text(pieces) == "mey Nāb"
    assert ("4", "prefix_mey", False) in _notes(pieces)
    # A particle joins only a form with mi-, and is left open.
    pieces = _line("بر=bar", "می=mi", "آید=āyad")
    assert text(pieces) == "barmiāyad"
    assert ("4", "particle", False) in _notes(pieces)
    assert text(_line("بر=bar", "سر=Sar")) == "bar Sar"


def test_a_fixed_conjunction_is_one_word_unless_punctuation_splits_it():
    pieces = _line("از=az", "آنجا=ānjā", "که=ke")
    assert text(pieces) == "azānjāke"
    assert ("23", "conjunction", False) in _notes(pieces)
    assert text(_line("از=az", ("آنجا=ānjā", "،"), "که=ke")) == "az ānjā, ke"


def test_rule_23s_list_as_nuskhe_2_writes_it():
    """«نسخه ۲»'s list holds harčand, azbas, baske and vāngahi too."""
    assert text(_line("هر=har", "چند=čand", "گفتم=goftam")) == "harčand goftam"
    assert text(_line("از=az", "بس=bas", "گفت=goft")) == "azbas goft"


def test_a_listed_pronoun_written_as_two_words_is_one():
    """Rule 11's list writes harče and hičkas as one; a preposition then joins."""
    pieces = _line("هر=har", "چه=če", "گفت=goft")
    assert text(pieces) == "harče goft"
    assert ("11", "pronoun_one", True) in _notes(pieces)
    assert text(_line("هیچ=hič", "کس=kas", "نیامد=nayāmad")) == "hičkas nayāmad"
    assert text(_line("به=be", "هر=har", "چه=če", "رسید=resid")) == "beharče resid"


def test_capitals_in_prose_and_in_verse():
    prose = _line(("رفت=raft", "."), "او=u", "آمد=āmad", start=True)
    assert text(prose) == "Raft. U āmad"
    assert [n for n in _notes(prose) if n[0] == "3b"] == [("3b", "capital", True)] * 2
    # Classical verse: where the poem starts and after . ? ! as in prose; a
    # new line alone is no reason («نسخه ۲»'s punctuation chapter, which took
    # over version 1's rule 24).
    verse = _line("دل=del", "رفت=raft", verse=True, start=False)
    assert text(verse) == "del raft"
    verse = _line(("دل=del", "."), "رفت=raft", verse=True, start=True)
    assert text(verse) == "Del. Raft"
    assert ("3b", "capital", True) in _notes(verse)
    # «Bahāré Omr xāh, ey Del! Vagarne …», «نسخه ۲»'s own verse example.
    verse = _line(("دل=Del", "!"), "وگرنه=vagarne", verse=True, start=False)
    assert text(verse) == "Del! Vagarne"
    verse = _line(("چه=če", "?"), "خوری=xori", verse=True, start=False)
    assert text(verse) == "če? Xori"


def test_the_ezafe_where_the_text_marks_it():
    assert text(_line("کتابِ=Ketāb", "من=man")) == "Ketābé man"
    # «نسخه ۲»'s rule 18: the glide y after -e and -ā (Gofteyé, Xāneyé,
    # Yārāyé), none after -i (Yārié u).
    assert text(_line("خانهٔ=Xāne", "ما=mā")) == "Xāneyé mā"
    assert text(_line("یارای=Yārā", "او=u")) == "Yārāyé u"
    assert text(_line("یاریِ=Yāri", "او=u")) == "Yārié u"
    assert text(_line("سبوِ=Sabu", "می=mey")) == "Sabuyé mey"
    # Unmarked, the ezafe is written only before a personal pronoun (below).
    assert text(_line("کتاب=Ketāb", "خوب=xub")) == "Ketāb xub"


def test_prepositions_take_e_where_the_reading_is_one():
    pieces = _line("روی=ruy", "میز=Miz")
    assert text(pieces) == "ruyé Miz" and ("13", "preposition", True) in _notes(pieces)
    # Read as the noun: in prose the rule's list decides (unconfirmed), in
    # verse it stays open, and so does one that is as often a word of its own.
    pieces = _line("روی=Ruy", "میز=Miz")
    assert text(pieces) == "ruyé Miz"
    assert ("13", "preposition_prose", True) in _notes(pieces)
    pieces = _line("روی=Ruy", "میز=Miz", verse=True)
    assert ("13", "preposition_noun", False) in _notes(pieces)
    # After a determiner it is the noun; before a verb it takes no é.
    pieces = _line("این=in", "روی=Ruy", "میز=Miz")
    assert ("13", "preposition_noun", False) in _notes(pieces)
    pieces = write(
        [("پایین", "", "پایین", "Pāyin"), ("آمد", "", "آمد", "āmad")],
        start=False,
        verb=lambda spelling: spelling == "آمد",
    )
    assert text(pieces) == "Pāyin āmad"
    pieces = _line("پس=pas", "از=az")
    assert text(pieces) == "pas az"
    assert ("13", "preposition_noun", False) in _notes(pieces)


def test_rule_18_the_book_list_and_the_open_cases():
    assert text(_line("کسی=kasi")) == "kasí"
    assert ("18", "stressed_noun", False) in _notes(_line("کسی=Kasi"))
    pieces = write(
        [("کتابی", "", "کتابی", "Ketābi")],
        start=False,
        known=lambda spelling: spelling == "کتاب",
    )
    assert text(pieces) == "Ketābi"
    assert ("18", "indefinite", False) in _notes(pieces)


def test_rule_3_writes_the_glottal_stop_and_leaves_the_unclear_open():
    pieces = _line("نعمت=neamat")
    assert text(pieces) == "neˈmat" and _notes(pieces) == [("3", "glottal", True)]
    assert not _notes(_line("نعمت=neˈmat"))
    assert not _notes(_line("علی=Ali"))  # at the word's start: no mark
    # Then the other rules: the ezafe after the ˈ, the -í before it.
    assert text(_line("جمعِ=jama", "دوستان=Dustān")) == "jamˈé Dustān"
    # A place rule 3 does not name: the reading stays, the note is open.
    pieces = _line("کنعان=Kanān")
    assert text(pieces) == "Kanān"
    assert _notes(pieces) == [("3", "glottal_after_consonant", False)]
    assert _notes(_line("امضاء=Emzā")) == [("3", "glottal_dropped", True)]
    assert _notes(_line("پائیز=Pāyiz")) == [("2", "glide_yi", True)]


def test_the_vocative_stays_apart():
    """Rule 12 (13 in «نسخه ۲»): «Yārā, Ey Dust»; joined only until 2026-12-10."""
    pieces = _line("ای=ey", "دل=Del")
    assert text(pieces) == "ey Del"
    assert ("12", "vocative", True) in _notes(pieces)
    assert text(_line("ای=ey", "دوست=Dust", start=True)) == "Ey Dust"
    assert text(_line("ای=ey", "که=ke", "از=az")) == "ey ke az"
    assert text(_line(("ای=ey", "،"), "دل=Del")) == "ey, Del"


def test_the_plural_possessive_is_written_with_e_acute():
    """Rule 20: Ketābémān, and after a vowel Xāneyémān («نسخه ۲»)."""
    assert text(_line("کتاب=Ketāb", "مان=mān")) == "Ketābémān"
    assert text(_line("خانه=Xāne", "مان=mān")) == "Xāneyémān"


def test_the_perfects_ast_joins_the_participle():
    """Rule 8: rafteast, šodeast («نسخه ۲»); the copula stays apart."""
    participle = {"رفته", "شده"}.__contains__
    assert text(_line("رفته=rafte", "است=ast", participle=participle)) == "rafteast"
    pieces = _line("نوشته=nevešte", "شده=šode", ("است=ast", "."), participle=participle)
    assert text(pieces) == "nevešte šodeast."
    assert ("8", "perfect", True) in _notes(pieces)
    line = _line("کتاب=Ketāb", "روی=ruyé", "میز=Miz", "است=ast", participle=participle)
    assert text(line) == "Ketāb ruyé Miz ast"


def test_the_negative_perfect_joins_its_ast_with_the_real_stems():
    """«نرفته است» is Narafteast: the stems' own test, not a hand-made one."""
    from murfulu.behnevis.verbs import Verbs

    verbs = Verbs({"رفت": ("raft",), "آمد": ("āmad",)}, {})
    line = _line("نرفته=narafte", ("است=ast", "."), participle=verbs.participle)
    assert text(line) == "narafteast."
    line = _line("نیامده=nayāmade", "است=ast", participle=verbs.participle)
    assert text(line) == "nayāmadeast"


def test_a_note_carries_the_number_the_current_book_writes():
    """The keys stay version 1's; «نسخه ۲» writes 3b as 4 and 10 as 11."""
    assert writing.shown("3b") == "4" and writing.shown("10") == "11"
    assert writing.shown("19") == "19"  # moved into the text: the key itself
    note = writing.Note("17", "ezafe", True)
    assert note.as_dict() == {
        "rule": "17",
        "shown": "18",
        "what": "ezafe",
        "done": True,
    }


def test_rule_21s_adverb_stays_apart_and_rule_23s_conjunction_joins():
    """«az in Ruy» is rule 21's adverb; with «ke» it is rule 23's conjunction."""
    assert text(_line("از=az", "این=in", "روی=Ruy", "در=dar")) == "az in Ruy dar"
    assert text(_line("از=az", "این=in", "روی=Ruy", "که=ke")) == "azinruyke"


def test_open_note_for_a_missing_reading():
    pieces = _line("سینۀ")
    assert text(pieces) == "سینۀ" and _notes(pieces) == [("", "no_reading", False)]


def _word(fa: str, latin: str | None, confidence: float = 0.95) -> dict[str, Any]:
    word: dict[str, Any] = {"fa": fa, "s": fa}
    if latin is not None:
        word["auto"] = {"latin": latin, "confidence": confidence, "candidates": []}
    return word


def test_a_reading_screen_line_is_written():
    words = [_word("کتاب", "Ketāb"), _word("را", "rā"), _word("دیدم", "didam")]
    line: dict[str, Any] = {"words": words}
    latin_of = {id(w): w["auto"]["latin"] for w in words}
    annotate_line(line, latin_of, verse=False, start=True, known=lambda s: False)
    assert line["written"] == "Ketābrā didam"
    assert words[1]["auto"]["written"] == ""
    assert words[0]["auto"]["rules"] == [
        {
            "rule": "10",
            "shown": "11",
            "what": "ra",
            "done": True,
            "fa": "«را» به واژهٔ پیش از آن پیوست",
        }
    ]
    # Piece by piece for the screen: را is joined into کتاب and stands apart
    # nowhere, and the part says it holds both words.
    shared = {"after": "", "latin": True, "open": []}
    assert line["written_parts"] == [
        {"word": 0, "words": [0, 1], "text": "Ketābrā", **shared},
        {"word": 2, "words": [2], "text": "didam", **shared},
    ]


def test_a_written_part_names_the_words_joined_into_it_from_either_side():
    # «به» joins the pronoun after it (rule 11), «را» the word before it (rule 10):
    # one written form, three words of the line.
    words = [
        _word("به", "be"),
        _word("من", "man"),
        _word("را", "rā"),
        _word("گفت", "goft"),
    ]
    line: dict[str, Any] = {"words": words}
    latin_of = {id(w): w["auto"]["latin"] for w in words}
    annotate_line(line, latin_of, verse=False, start=False, known=lambda s: False)
    held = [part["words"] for part in line["written_parts"]]
    assert held == [[0, 1, 2], [3]]


def test_the_written_parts_carry_punctuation_and_the_open_notes():
    words = [
        {"fa": "«"},
        _word("کنعان", "Kanān"),
        {"fa": "»", "after": "،"},
        _word("سینۀ", None),
    ]
    line: dict[str, Any] = {"words": words}
    latin_of = {id(w): w["auto"]["latin"] for w in words if "auto" in w}
    annotate_line(line, latin_of, verse=False, start=True, known=lambda s: False)
    first, word, closing, unread = line["written_parts"]
    assert (first["text"], first["latin"]) == ("«", False)
    assert word["text"] == "Kanān" and word["latin"]
    # The glottal note is open, and its label goes with the word as written.
    assert word["open"] == ["«ع» یا «ء» پس از همخوان: دستور ۳ این جایگاه را نام نمی‌برد"]
    assert (closing["text"], closing["after"]) == ("»", ",")
    assert unread == {
        "word": 3,
        "words": [3],
        "text": "سینۀ",
        "after": "",
        "latin": False,
        "open": ["خوانشی یافت نشد"],
    }


def test_a_sample_line_marks_the_unsure_and_hands_on_a_joined_doubt():
    words = [
        _word("کتاب", "Ketāb"),
        _word("را", "rā", 0.4),
        _word("دید", "did", 0.8),
        _word("کنعان", "Kanān", 0.5),
    ]
    line = lay_out_line(
        {"words": words}, verse=False, start=True, known=lambda s: False
    )
    assert line.latin_text("[{}]") == "[Ketābrā] did [Kanān]"
    first, second = line.marks
    assert (first.fa, first.confidence) == ("کتاب", 0.4)  # را's doubt, on its host
    assert second.confidence == 0.5 and [n.rule for n in second.notes] == ["3"]
    assert line.words == 4 and line.mid == 1


def _known(*spellings: str) -> Callable[[str], bool]:
    return lambda spelling: spelling in spellings


def test_rule_18_the_place_shows_the_indefinite_i():
    """A relative «که» next, «یک» before, a numeral after: -í, decided."""
    known = _known("کتاب", "ماه", "مرد", "زندگی")
    relative = write(
        [("کتابی", "", "کتابی", "Ketābi"), ("که", "", "که", "ke")],
        start=False,
        known=known,
    )
    assert text(relative) == "Ketābí ke"
    assert ("18", "indefinite_place", True) in _notes(relative)
    # «را» and a comma may stand between.
    with_ra = write(
        [
            ("کتابی", "", "کتابی", "Ketābi"),
            ("را", "،", "را", "rā"),
            ("که", "", "که", "ke"),
        ],
        start=False,
        known=known,
    )
    assert text(with_ra) == "Ketābírā, ke"
    after_yek = write(
        [("یک", "", "یک", "yek"), ("مردی", "", "مردی", "Mardi")],
        start=False,
        known=known,
    )
    assert text(after_yek) == "yek Mardí"
    numeral = write(
        [("ماهی", "", "ماهی", "Māhi"), ("هزار", "", "هزار", "hezār")],
        start=False,
        known=known,
    )
    assert text(numeral) == "Māhí hezār"
    # No place: the note stays open, as before.
    alone = write([("مردی", "", "مردی", "Mardi")], start=False, known=known)
    assert text(alone) == "Mardi" and ("18", "indefinite", False) in _notes(alone)
    # A word the bank holds whole, and not without its ی, is a word of its own.
    own = write(
        [("زندگی", "", "زندگی", "Zendegi"), ("که", "", "که", "ke")],
        start=False,
        known=known,
    )
    assert text(own) == "Zendegi ke"


def _after_hic(word: str) -> str:
    """«هیچ» and a word, with a few words of the bank, their classes, two verbs."""
    bank = {
        "پول": {"Pul": ("نام",)},
        "دسته": {"Daste": ("کارنام",)},
        "رو": {"Ru": ("نام",)},
        "جدا": {"jodā": ("برنام", "چون‌واژه")},
        "باز": {"Bāz": ("نام",), "bāz": ("برنام",)},
        "تنگچشم": {"Tangčešm": ("نام", "برنام")},
        "زندگی": {"Zendegi": ("کارنام",)},
        "افغان": {"Afqān": ("کارنام",)},
        "خویشاوند": {"Xišāvand": ("نام",)},
        "خویشاوندی": {"Xišāvandi": ("کارنام",)},
    }
    corpus = {"عیب": 3647, "عیبی": 338, "موسیقی": 86, "گوی": 9, "گویی": 5, "بی": 9}
    corpus |= {"مگوی": 9, "مگویی": 1, "آلمان": 24, "آلمانی": 6, "آمریکا": 21}
    fa, _, latin = word.partition("=")
    return text(
        write(
            [("هیچ", "", "هیچ", "hič"), (fa, "", fa.replace("\u200c", ""), latin)],
            start=False,
            known=lambda spelling: spelling in bank,
            classes=lambda fa, latin: bank.get(fa, {}).get(latin, ()),
            verb=lambda spelling: spelling in ("گویی", "رفت"),
            oftener=lambda one, than: corpus.get(one, 0) > corpus.get(than, 0),
        )
    )


def test_rule_18_after_hic_a_noun_and_i_is_the_indefinite():
    """Rule 23's own example in «نسخه ۲»: «hič Pulí nadāštam»."""
    assert _after_hic("پولی=Puli") == "hič Pulí"
    assert _after_hic("دسته‌ای=Dastei") == "hič Dasteí"
    assert _after_hic("رویی=Ruyi") == "hič Ruyí"
    # A word the bank lacks, whose corpus has it mostly without the ی.
    assert _after_hic("عیبی=eybi") == "hič eybí"


def test_rule_18_after_hic_a_word_that_may_have_its_own_i_keeps_it():
    # ی after an adjective, or after a word that is also one, makes a noun.
    assert _after_hic("جدایی=Jodāyi") == "hič Jodāyi"
    assert _after_hic("جدائی=Jodāyi") == "hič Jodāyi"
    assert _after_hic("بازی=Bāzi") == "hič Bāzi"
    assert _after_hic("تنگچشمی=Tangčešmi") == "hič Tangčešmi"
    # A word the bank holds whole, with or without a noun beside it: kinship.
    assert _after_hic("زندگی=Zendegi") == "hič Zendegi"
    assert _after_hic("خویشاوندی=Xišāvandi") == "hič Xišāvandi"
    # The corpus has no موسیق beside موسیقی: the ی is the word's own.
    assert _after_hic("موسیقی=musiqi") == "hič musiqi"
    # A people or a land: ی makes the German, the Afghan, the American.
    assert _after_hic("آلمانی=ālmāni") == "hič ālmāni"
    assert _after_hic("افغانی=Afqāni") == "hič Afqāni"
    assert _after_hic("آمریکایی=āmrikāyi") == "hič āmrikāyi"
    # Verbs, also in the older spelling ئی and with the old prohibitive م.
    assert _after_hic("گوئی=guyi") == "hič guyi"
    assert _after_hic("رفتی=rafti") == "hič rafti"
    assert _after_hic("مگویی=maguyi") == "hič maguyi"
    assert _after_hic("بی=bi") == "hič bi"


def test_rule_18_the_plural_and_i_is_the_indefinite():
    """Rule 23's own example in «نسخه ۲»: «če Gunhāyí dārad»."""
    known = _known("گون", "چیز", "تن", "تنها", "رهایی")

    def one(word: str) -> str:
        return text(_line(word, "دارد=dārad", known=known))

    assert one("گون‌هایی=Gunhāyi") == "Gunhāyí dārad"
    assert one("چیزهایی=Čizhāyi") == "Čizhāyí dārad"
    assert one("چیزهائی=Čizhāi") == "Čizhāyí dārad"
    # After a half-space the plural is written, whatever the bank holds.
    assert one("حرف‌هایی=harfhāyi") == "harfhāyí dārad"
    assert one("تن‌هایی=Tanhāyi") == "Tanhāyí dārad"
    # With «تو» at a clause's end the ی may be "you are" (rule 9): left alone.
    to = ("تو=to", "با=bā")
    assert text(_line(*to, ("بچه‌هایی=Baččehāyi", "?"), known=known)) == (
        "to bā Baččehāyi?"
    )
    assert text(_line(*to, "بچه‌هایی=Baččehāyi", "آمدی=āmadi", known=known)) == (
        "to bā Baččehāyí āmadi"
    )
    # Persian leaves «تو» out; a question is sign enough.
    alone = ("با=bā", "بچه‌هایی=Baččehāyi", "یا=yā", ("تنها=tanhā", "?"))
    assert text(_line(*alone, known=known)) == "bā Baččehāyi yā tanhā?"
    # The ها is the word's own: loneliness, release, a dragon; in both spellings.
    assert one("تنهایی=Tanhāyi") == "Tanhāyi dārad"
    assert one("تنهائی=Tanhāyi") == "Tanhāyi dārad"
    assert one("رهایی=Rahāyi") == "Rahāyi dārad"
    assert one("رهائی=rahāyi") == "rahāyi dārad"
    assert one("اژدهایی=aždahāyi") == "aždahāyi dārad"


def test_rule_18_an_unknown_word_at_the_place_but_not_a_verb():
    unknown = write(
        [("آقایی", "", "آقایی", "āqāyi"), ("که", "", "که", "ke")], start=False
    )
    assert text(unknown) == "āqāyí ke"
    verb = write(
        [("دانستی", "", "دانستی", "dānesti"), ("که", "", "که", "ke")],
        start=False,
        verb=lambda spelling: spelling == "دانستی",
    )
    assert text(verb) == "dānesti ke"


def test_a_fixed_conjunction_is_written_as_its_list_writes_it():
    # برای before a word is barāyé (rule 13); joined into «barāyeinke», the
    # list's form, not barāyé + inke.
    assert text(_line("برای=barāye", "اینکه=inke")) == "barāyeinke"


def test_rule_17_a_noun_before_a_personal_pronoun_takes_the_ezafe():
    pieces = _line("برادر=Barādar", "من=man")
    assert text(pieces) == "Barādaré man"
    assert ("17", "ezafe_pronoun", True) in _notes(pieces)
    assert text(_line("سرا=Sarā", "من=man")) == "Sarāyé man"
    # Punctuation between, or a verb or adjective reading: nothing.
    assert text(_line(("برادر=Barādar", "،"), "من=man")) == "Barādar, man"
    assert text(_line("رفت=raft", "او=u")) == "raft u"
    # «را» after the pronoun: it may be the object, the noun its subject.
    assert text(_line("زوزنی=Zuzani", "او=u", "را=rā")) == "Zuzani urā"


_CLASSES = {
    "Šahr": ("نام",),
    "bozorg": ("برنام",),
    "Sag": ("نام",),
    "sefid": ("برنام",),
    "Ketāb": ("نام",),
    "Mardomān": ("نام",),
    "Zabān": ("نام",),
    "delnegarān": ("برنام",),
    "diruz": ("نام", "چون‌واژه"),
    "Ruz": ("نام",),
    "Vāže": ("نام",),
}


def _classed(*words: str | tuple[str, str], **options: Any) -> list[Piece]:
    options.setdefault("classes", lambda fa, latin: _CLASSES.get(latin, ()))
    options.setdefault("verb", lambda spelling: spelling in ("است", "آمد"))
    return _line(*words, **options)


def test_the_unmarked_ezafe_between_a_noun_and_its_adjective():
    pieces = _classed("شهر=Šahr", "بزرگ=bozorg")
    assert text(pieces) == "Šahré bozorg"
    assert ("17", "ezafe_unmarked", True) in _notes(pieces)
    # Before a verb the adjective is the predicate: no ezafe.
    assert text(_classed("شهر=Šahr", "بزرگ=bozorg", "است=ast")) == "Šahr bozorg ast"
    # Punctuation between, an adverb, a numeral before, a noun after: none.
    assert text(_classed(("شهر=Šahr", "،"), "بزرگ=bozorg")) == "Šahr, bozorg"
    assert text(_classed("شهر=Šahr", "دیروز=diruz")) == "Šahr diruz"
    assert text(_classed("سه=se", "روز=Ruz", "بزرگ=bozorg")) == "se Ruz bozorg"
    assert text(_classed("مردمان=Mardomān", "زبان=Zabān")) == "Mardomān Zabān"
    # In verse it stays off (a predicate adjective whose verb is a line away).
    assert text(_classed("سگ=Sag", "سفید=sefid", verse=True)) == "Sag sefid"


_SENTENCE_CLASSES = {
    **_CLASSES,
    "Hāl": ("نام",),
    "Mesāl": ("نام",),
    "Xodā": ("نام",),
    "Konešé": ("نام",),
    "joft": ("برنام",),
    "tāq": ("برنام",),
    "Hadd": ("نام",),
    "Feˈl": ("نام",),
}


def _sentenced(*words: str | tuple[str, str], lacks: str = "") -> list[Piece]:
    """A prose line with the sentence lists; ``lacks``: spellings the bank lacks."""
    return _line(
        *words,
        classes=lambda fa, latin: _SENTENCE_CLASSES.get(latin, ()),
        verb=lambda spelling: spelling in ("است", "آمد", "کنند"),
        classless=lambda spelling: spelling in lacks.split(),
    )


def test_a_word_the_bank_lacks_takes_the_ezafe_before_a_personal_pronoun():
    pieces = _sentenced("نشان=nešān", "وی=vey", "این=in", lacks="نشان")
    assert text(pieces) == "nešāné vey in"
    assert ("17", "ezafe_unmarked", True) in _notes(pieces)
    # A verb after the pronoun: the pronoun may be the subject or object.
    assert text(_sentenced("نشان=nešān", "وی=vey", "آمد=āmad", lacks="نشان")) == (
        "nešān vey āmad"
    )
    # The bank's own word with no class to show a head: nothing.
    assert text(_sentenced("نشان=nešān", "وی=vey", "این=in")) == "nešān vey in"


def test_a_noun_before_this_or_that_and_a_noun_takes_the_ezafe():
    assert text(_sentenced("مثال=Mesāl", "این=in", "شهر=Šahr", "و=va")) == (
        "Mesālé in Šahr va"
    )
    # A verb after the second noun: it may be the predicate (Mesāl in Šahr ast).
    assert text(_sentenced("مثال=Mesāl", "این=in", "شهر=Šahr", "است=ast")) == (
        "Mesāl in Šahr ast"
    )
    # A numeral after the demonstrative: no noun to tie to (one the bank
    # lacks, which would otherwise count as a noun).
    assert text(_sentenced("مثال=Mesāl", "این=in", "دو=Do", "و=va", lacks="دو")) == (
        "Mesāl in Do va"
    )


def test_after_a_preposition_a_noun_takes_the_ezafe_before_a_noun():
    pieces = _sentenced("به=be", "نیروی=Niruy", "خدا=Xodā", "و=va", lacks="نیروی")
    assert text(pieces) == "be Niruyé Xodā va"
    assert text(_sentenced("از=az", "حال=Hāl", "شهر=Šahr", "و=va")) == (
        "az Hālé Šahr va"
    )
    # No preposition before: the first noun may be the subject (Mardomān Zabān).
    assert text(_sentenced("حال=Hāl", "شهر=Šahr", "و=va")) == "Hāl Šahr va"
    # «تا» is not taken as one: it is as often «so that».
    assert text(_sentenced("تا=tā", "حال=Hāl", "شهر=Šahr", "و=va")) == (
        "tā Hāl Šahr va"
    )
    # A verb, a pronoun and a verb, or the clause's end after the second noun.
    assert text(_sentenced("از=az", "حال=Hāl", "شهر=Šahr", "آمد=āmad")) == (
        "az Hāl Šahr āmad"
    )
    assert text(
        _sentenced("به=be", "حال=Hāl", "شهر=Šahr", "وی=vey", "کنند=konand")
    ) == ("be Hāl Šahré vey konand")  # Šahré vey: the pronoun rule, not this one
    assert text(_sentenced("از=az", "حال=Hāl", ("شهر=Šahr", "."), "و=va")) == (
        "az Hāl Šahr. Va"
    )
    # A comma after it does not end the clause: the phrase ends there.
    assert text(_sentenced("از=az", "حال=Hāl", ("شهر=Šahr", "،"), "و=va")) == (
        "az Hālé Šahr, va"
    )
    # A quantifier, a name's «بو», an Arabic article after: nothing.
    assert text(_sentenced("به=be", "حال=Hāl", "چند=Čand", "و=va", lacks="چند")) == (
        "be Hāl Čand va"
    )
    # A quantifier heads nothing either (be čand Jāy).
    assert text(_sentenced("به=be", "چند=Čand", "شهر=Šahr", "و=va", lacks="چند")) == (
        "be Čand Šahr va"
    )
    # A verb prefix written apart starts the verb (dar Šahr Kār mi konad).
    assert text(_sentenced("در=dar", "شهر=Šahr", "کار=Kār", "می=mi", "کند=konad")) == (
        "dar Šahr Kār mikonad"
    )
    # The copula written apart, and «من» before a verb, end it too.
    assert text(
        _sentenced("در=dar", "شهر=Šahr", "مدیر=Modir", "ام=am", lacks="مدیر")
    ) == ("dar Šahr Modiram")
    assert text(
        _sentenced("در=dar", "شهر=Šahr", "حال=Hāl", "من=man", "کنند=konand")
    ) == ("dar Šahr Hālé man konand")
    assert text(_sentenced("از=az", "حال=Hāl", "بو=Bu", "و=va")) == "az Hāl Bu va"
    assert text(
        _sentenced("از=az", "حال=Hāl", "الشهر=Aššahr", "و=va", lacks="الشهر")
    ) == ("az Hāl Aššahr va")
    # A word the bank lacks whose reading ends in the indefinite -i or the
    # ordinal -in: no ezafe (pas az Moddati, be avvalin qesmat); the capital
    # is rule 3b's, after the preposition.
    assert text(
        _sentenced("از=az", "مدتی=moddati", "شهر=Šahr", "و=va", lacks="مدتی")
    ) == ("az Moddati Šahr va")
    # Also before a pronoun: pas az moddati vey …
    assert text(
        _sentenced("از=az", "مدتی=moddati", "وی=vey", "و=va", lacks="مدتی")
    ) == ("az Moddati vey va")
    assert text(
        _sentenced("به=be", "اولین=avvalin", "شهر=Šahr", "و=va", lacks="اولین")
    ) == ("be avvalin Šahr va")
    # In verse the unmarked ezafe stays off.
    assert text(
        _line(
            "از=az",
            "حال=Hāl",
            "شهر=Šahr",
            "و=va",
            verse=True,
            classes=lambda fa, latin: _SENTENCE_CLASSES.get(latin, ()),
        )
    ) == ("az Hāl Šahr va")


def _plural(*words: str | tuple[str, str], **options: Any) -> str:
    """A line with a few words of the bank and their classes, for «های»."""
    bank = {"دستور", "دل", "تیر", "اژدها", "چیز", "خود", "چشم", "جان", "جانها"}
    bank |= {"خرده", "خردهها", "قطره", "گل"}
    options.setdefault("known", lambda spelling: spelling in bank)
    options.setdefault("classes", lambda fa, latin: _CLASSES.get(latin, ()))
    options.setdefault("verb", lambda s: s in ("دید", "نیست", "خود", "اوست", "چشم"))
    return text(_line(*words, **options))


def test_az_an_before_a_pronoun_and_the_copula_is_belonging():
    """Rule 18 of «نسخه ۲»; «az āné man hastand» in its punctuation chapter."""
    an = ("از=az", "آن=ān")
    assert text(_line(*an, "من=man", "هستند=hastand")) == "az āné man hastand"
    assert text(_line(*an, "او=u", "نیست=nist")) == "az āné u nist"
    assert text(_line(*an, "توست=tost")) == "az āné tost"
    assert text(_line("که=ke", *an, "اوست=ust")) == "ke az āné ust"
    # Without the copula, or before a person it is not: "from that", joined.
    assert text(_line(*an, "من=man", "سودی=Sudi")) == "azān man Sudi"
    assert text(_line(*an, ("من=man", "،"), "است=ast")) == "azān man, ast"
    # «پس از آن»: the preposition takes «از آن» to itself; so a comparative.
    after = text(_line("پس=pas", *an, "او=u", "بود=bud"))
    assert after == "pas azān u bud"
    assert text(_line("بهتر=behtar", *an, "تو=to", "نیست=nist")) == (
        "behtar azān to nist"
    )
    # A noun that governs «از»: looking after it is his task.
    assert text(_line("نگهداری=Negahdāri", *an, "اوست=ust")) == ("Negahdāri azān ust")
    assert text(_line("منظورم=Manzuram", *an, "اوست=ust")) == "Manzuram azān ust"
    assert text(_line("منظور=Manzuré", "من=man", *an, "اوست=ust")) == (
        "Manzuré man azān ust"
    )
    # After another noun it is belonging: this book is mine.
    assert text(_line("کتاب=Ketāb", *an, "من=man", "است=ast")) == (
        "Ketāb az āné man ast"
    )


def test_rule_23_gozaste_az_in_with_nothing_after_it():
    """Its own example in «نسخه ۲»: «… va gozašteazin, bimār ham budam»."""
    run = ("گذشته=gozašte", "از=az")
    closed = text(_line("و=va", *run, ("این=in", "،"), "بیمار=bimār"))
    assert closed == "va gozašteazin, bimār"
    assert text(_line(*run, "این=in", start=True)) == "Gozašteazin"
    # With a noun after it, or inside a clause (the past week), apart.
    assert text(_line(*run, "این=in", "کتاب=Ketāb")) == "gozašte az in Ketāb"
    assert text(_line("سال=Sāl", *run, ("این=in", "،"), "ما=mā")) == (
        "Sāl gozašte azin, mā"
    )
    # A relative clause says more of «این» itself: past this one, which …
    assert text(_line(*run, ("این=in", "،"), "که=ke", "ناقص=nāqes")) == (
        "gozašte azin, ke nāqes"
    )


def test_the_plural_hay_is_the_ezafe_written():
    """Rule 18 of «نسخه ۲», its own example: «Dasturhāyé Vāžesāzi»."""
    rule = _plural("دستورهای=Dasturhāy", "واژه‌سازی=Vāžesāzi")
    assert rule == "Dasturhāyé Vāžesāzi"
    for verse in (False, True):
        for fa in ("دلهای", "دل‌های"):
            assert _plural(f"{fa}=Delhāy", "ما=mā", verse=verse) == "Delhāyé mā"
    # A reading that ends in -i is the same plural.
    assert _plural("دلهای=Delhāi", "ما=mā") == "Delhāyé mā"
    # A phrase, a number, a word that could also be a verb may follow.
    assert _plural("تیرهای=Tirhāy", "به=be", "پر=Par") == "Tirhāyé be Par"
    assert _plural("دلهای=Delhāy", "خود=xod") == "Delhāyé xod"
    assert _plural("دلهای=Delhāy", "اوست=ust") == "Delhāyé ust"
    assert _plural("دلهای=Delhāy", "چشم=Češm") == "Delhāyé Češm"
    # A plural the bank itself lists (جانها, خرده‌ها) is one all the same.
    assert _plural("جانهای=Jānhāy", "ما=mā") == "Jānhāyé mā"
    assert _plural("خرده‌های=xordehāy", "شیشه=Šiše") == "xordehāyé Šiše"
    # «تر» after an ezafe is "fresh", not the comparative's ending.
    assert _plural("گلهای=Golhāy", "تر=tar") == "Golhāyé tar"


def test_the_plural_hay_without_an_ezafe():
    assert _plural(("دلهای=Delhāy", "،"), "ما=mā") == "Delhāy, mā"
    assert _plural("دلهای=Delhāy", "که=ke", "ما=mā") == "Delhāy ke mā"
    assert _plural("دلهای=Delhāy", "را=rā", "ما=mā") == "Delhāyrā mā"
    assert _plural("چیزهای=Čizhāy", "دید=did") == "Čizhāy did"
    assert _plural("چیزهای=Čizhāy", "نیست=nist") == "Čizhāy nist"
    assert _plural("ما=mā", "دلهای=Delhāy") == "mā Delhāy"
    assert _plural("کتابهای=Ketābhāy", "هم=ham") == "Ketābhāy ham"
    # No plural: قطره‌ای in old spelling; the bank's own «اژدها»; «نعره‌ای».
    assert _plural("یک=yek", "قطرهای=qatrehāy", "به=be") == "yek qatrehāy be"
    assert _plural("اژدهای=aždahāy", "کار=Kār") == "aždahāy Kār"
    assert _plural("نعره‌ای=Naˈrei", "مرد=Mard") == "Naˈrei Mard"


def test_after_the_plural_with_its_ezafe_a_noun_may_follow():
    pieces = _classed("کتاب‌های=Ketābhāy", "واژه=Vāže")
    assert text(pieces) == "Ketābhāyé Vāže"


def test_an_adjective_takes_the_ezafe_before_a_personal_pronoun():
    assert text(_classed("دلنگران=delnegarān", "تو=to", "هستم=hastam")) == (
        "delnegarāné to hastam"
    )


def test_rule_7_a_compound_infinitive_used_as_a_noun_is_one_word():
    pieces = _sentenced("جفت=joft", "بودن=budan", "و=va", "طاق=tāq", "بودن=budan")
    assert text(pieces) == "Joftbudan va Tāqbudan"
    assert ("7", "verbal_noun", True) in _notes(pieces)
    # As a noun it takes the ezafe before a pronoun: Haddkardané išān.
    assert text(_sentenced("حد=Hadd", "کردن=kardan", "ایشان=išān", "و=va")) == (
        "Haddkardané išān va"
    )
    # After a modal the infinitive is the verb's own, also a word further back.
    assert text(_sentenced("نشاید=našāyad", "حد=Hadd", "کردن=kardan")) == (
        "našāyad Hadd kardan"
    )
    assert text(
        _sentenced("توان=tavān", "او=u", "را=rā", "حد=Hadd", "کردن=kardan")
    ) == ("tavān urā Hadd kardan")
    # A modal with its prefix and personal ending: tavānam, nemibāyad.
    assert text(_sentenced("توانم=tavānam", "حد=Hadd", "کردن=kardan")) == (
        "tavānam Hadd kardan"
    )
    assert text(_sentenced("نمی‌باید=nemibāyad", "حد=Hadd", "کردن=kardan")) == (
        "nemibāyad Hadd kardan"
    )
    # A modal further back in the clause; a modal with the ezafe is a noun.
    assert text(
        _sentenced(
            "نتوان=natavān",
            "او=u",
            "را=rā",
            "با=bā",
            "این=in",
            "حد=Hadd",
            "کردن=kardan",
        )
    ) == ("natavān urā bā in Hadd kardan")
    assert text(_sentenced("توانِ=Tavān", "حد=Hadd", "کردن=kardan")) == (
        "Tavāné Haddkardan"
    )
    # An ending is no word to join: xubtar budan.
    assert text(_sentenced("خوب=xub", "تر=tar", "بودن=budan", lacks="خوب")) == (
        "xubtar budan"
    )
    # An adjective after a noun is the noun's, the ezafe marked or not.
    adjective = {"classes": lambda fa, latin: ("برنام",) if latin == "xub" else ()}
    assert text(_line("کارِ=Kār", "خوب=xub", "کردن=kardan", **adjective)) == (
        "Kāré xub kardan"
    )
    assert text(_line("کار=Kār", "خوب=xub", "کردن=kardan", **adjective)) == (
        "Kār xub kardan"
    )
    # A comma or «و» ends the modal's reach: bāyad raft, Haddkardan.
    assert text(
        _sentenced("باید=bāyad", ("رفت=raft", "،"), "حد=Hadd", "کردن=kardan")
    ) == ("bāyad raft, Haddkardan")
    # After a preposition the word is its complement: be Feˈl budan.
    assert text(_sentenced("به=be", "فعل=Feˈl", "بودن=budan")) == "be Feˈl budan"
    # The rules around it read it as one noun: barāyé Komakkardan, and the
    # ezafe before an adjective, Komakkardané modāvem.
    assert text(_sentenced("برای=barāy", "کمک=Komak", "کردن=kardan", "و=va")) == (
        "barāyé Komakkardan va"
    )
    assert text(
        _line(
            "کمک=Komak",
            "کردن=kardan",
            "مداوم=modāvem",
            "و=va",
            classes=lambda fa, latin: ("برنام",) if latin == "modāvem" else (),
        )
    ) == ("Komakkardané modāvem va")
    # Rule 3's ˈ from the first word's own letters: Jamˈkardan.
    assert text(_sentenced("جمع=jam", "کردن=kardan", lacks="جمع")) == "Jamˈkardan"
    # A heavy verb's infinitive is no compound: Ketāb xāndan.
    assert text(_sentenced("کتاب=Ketāb", "خواندن=xāndan")) == "Ketāb xāndan"
    # A function word or a verb before it: nothing.
    assert text(_sentenced("و=va", "بودن=budan")) == "va budan"
    assert text(_sentenced("آمد=āmad", "بودن=budan")) == "āmad budan"
    # In verse the infinitive stays as written.
    assert text(
        _line(
            "جفت=joft",
            "بودن=budan",
            verse=True,
            classless=lambda spelling: spelling == "جفت",
        )
    ) == ("joft budan")


def test_rule_3b_a_word_the_bank_lacks_is_a_noun_where_its_place_shows_one():
    lacks = "علم جوهر خدا بهتر"
    pieces = _sentenced("از=az", "علم=elm", "و=va", lacks=lacks)
    assert text(pieces) == "az Elm va"
    assert ("3b", "guessed_noun", True) in _notes(pieces)
    assert text(_sentenced("این=in", "جوهر=jowhar", "و=va", lacks=lacks)) == (
        "in Jowhar va"
    )
    assert text(_sentenced("خدا=xodā", "را=rā", lacks=lacks)) == "Xodārā"
    # Before a verb it may be the predicate.
    assert text(_sentenced("از=az", "علم=elm", "آمد=āmad", lacks=lacks)) == (
        "az elm āmad"
    )
    # Punctuation between, no such word before, or a word the bank holds: small.
    assert text(_sentenced(("از=az", "،"), "علم=elm", "و=va", lacks=lacks)) == (
        "az, elm va"
    )
    assert text(_sentenced("و=va", "علم=elm", "و=va", lacks=lacks)) == "va elm va"
    assert text(_sentenced("از=az", "نظری=nazari", "و=va")) == "az nazari va"


def test_rule_3b_keeps_the_noun_before_a_pronoun_with_the_copula():
    """«در قید اینم»: after the preposition a noun, *inam* is its predicate."""
    pieces = _line(
        "در=dar",
        "قید=qaid",
        "اینم=inam",
        classless=lambda spelling: spelling == "قید",
        verb=lambda spelling: spelling in ("اینم", "آمد"),
    )
    assert text(pieces) == "dar Qaid inam"


def test_rule_3b_and_rule_7_leave_what_their_place_does_not_show():
    # A guessed noun's ezafe before a pronoun is the sentence rule's: no é
    # where a verb follows the pronoun (in Bār u āmad, "this time he came").
    assert text(_sentenced("این=in", "بار=bār", "او=u", "آمد=āmad", lacks="بار")) == (
        "in Bār u āmad"
    )
    # A verb prefix written apart still shows the verb: in qermez mišavad.
    assert text(
        _line(
            "این=in",
            "قرمز=qermez",
            "می=mi",
            "شود=šavad",
            verb=lambda spelling: spelling == "شود",
            classless=lambda spelling: spelling == "قرمز",
        )
    ) == ("in qermez mišavad")
    # تر is a comparative only after a stem the bank holds: Doxtarrā.
    assert text(_sentenced("دختر=doxtar", "را=rā", lacks="دختر")) == "Doxtarrā"
    assert text(
        _line(
            "از=az",
            "بهتر=behtar",
            "و=va",
            known=lambda spelling: spelling == "به",
            classless=lambda spelling: spelling == "بهتر",
        )
    ) == ("az behtar va")
    # Rule 7 keeps a marked ezafe: Lezzaté budan, "the pleasure of being".
    assert text(_line("لذتِ=Lezzat", "بودن=budan")) == "Lezzaté budan"
    # A full stop standing alone ends a modal's reach; a half-space before
    # the ezafe mark still shows the modal is a noun.
    assert text(
        _line("باید=bāyad", "رفت=raft", ".", "کمک=Komak", "کردن=kardan")
    ).endswith("Komakkardan")
    assert text(
        write(
            [
                ("توانِ‌", "", "توان", "Tavān"),
                ("کمک", "", "کمک", "Komak"),
                ("کردن", "", "کردن", "kardan"),
            ],
            start=False,
        )
    ) == ("Tavāné Komakkardan")
