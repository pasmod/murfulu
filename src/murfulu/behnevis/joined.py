"""Old joined spellings: «به» written into the next word, «است» into the one before.

Classical prose writes the preposition به as a ب joined to its noun (بفعل,
بنفس, بآن) and the copula است as ست joined to the word before it (آنست,
اینست). Today's Persian writes both apart, and so does Behnevis: «نسخه ۲»
writes *be* apart from a noun or an adjective and joins it only to a pronoun
(rule 12: *be Feˈl*, *beišān*); the copula stays apart (*ān ast*). Read as
one word, such a spelling has no bank reading and the letters are guessed
whole: بفعل *bafal*, آنست *ānst* (2026-12-11, the Daneshnameh sample: 122 of
its 719 differences).

:func:`split` says where a word is such a spelling, so the reading screen
reads the rest as a word of its own and writes the preposition or the copula
apart (:mod:`.writing`). A word is split only where the evidence is plain:
the bank does not hold the word whole, and the corpus writes the rest on its
own at least :data:`RATIO` times as often as the joined spelling (فعل 3,062
against بفعل 120), and at least :data:`FLOOR` times where the rest is no word
the bank or the function-word list knows. The counts are the model's own
(``behnevis-counts-<version>.json`` beside it); without them nothing is split.

Never split:

- a word the bank holds whole. It is either another word (بهار *Bahār*,
  برین *Barin*) or a word built with the prefix *be-*, which the book writes
  as one: *benām*, *bexrad* (its word-formation table, row 3), *bezudi*,
  *bexubi* (row 19), *beduné* (the compound prepositions). Whether a text's
  بحقیقت is that adverb or «به» + حقیقت is a question for the linguist
  (FOR_THE_LINGUIST, 2026-12-11), so the bank's word stands;
- a verb form with the prefix *be-*: the whole is a finite form (بکن, بیار,
  بخشم, بگوئی), the rest is one (بگوید), or the rest is a past participle
  (بنشسته, بگرفته: classical *be-* before a participle);
- a bank word and the ending ی or ها (بهای *Bahāy*, بابی *Bābi*), unless
  the bank word is itself built with *be-* (بجایی is «به» + جایی); and a
  bank word and a joined pronoun where the corpus writes that word far more
  often than the rest (برایت *barāyat*: برای against رایت);
- «د» and a pronoun (بدین, بدو: *bedin*, *bedu*), and the Arabic *bi-* with
  the article (بالله, بالحق);
- for «است», a rest that ends in a vowel letter, where the joined spelling
  is today's too (خداست *Xodāst*, اوست *ust*, چیست), and a rest that is a
  finite verb (رفتست is the perfect).

Measured over the corpus counts with ``tools/measure_joined_spellings.py``,
the list a person reads for false splits. Unconfirmed: a rule of ours from
the book's rules and the corpus, not asked (DECISIONS 2026-12-11).
"""

from __future__ import annotations

import unicodedata
from collections.abc import Callable, Mapping
from dataclasses import dataclass

#: The rest must be written alone this many times as often as the joined word.
RATIO = 5
#: And at least this many times in the corpus, so a rare spelling decides nothing.
FLOOR = 25
#: The counts beside the model leave out what the corpus writes fewer than
#: five times, so a spelling that is not there may have been written up to
#: four times: it counts as that (بانبازی, not there, is not «never»).
UNSEEN = 4

#: «به» joined to the next word, as written.
_BE = "ب"
#: The copula joined to the word before it, as written.
_AST = "ست"
#: Endings after which a word the bank holds whole is still that word: the
#: ی of the ezafe or the indefinite, and the plural.
_ENDINGS = ("ی", "ها", "های")
#: Pronouns joined to a word (برایت); see :func:`_pronoun` for where they count.
_PRONOUNS = ("م", "ت", "ش", "مان", "تان", "شان")
#: The Arabic article: ب before it is *bi-* (بالله), never «به».
_ARTICLE = "ال"
#: Letters that end a word in a vowel: after them «ست» is today's spelling too.
_VOWEL_LETTERS = set("اآوىیه")
#: The pieces split off, as the writing rules read them: spelling and reading.
BE = ("به", "be")
AST = ("است", "ast")


@dataclass(frozen=True)
class Split:
    """A word read as two: the rest, and «به» before it or «است» after it."""

    #: The rest as the text writes it (the word without the split-off letters).
    rest: str
    #: "be" or "ast": which word was split off.
    part: str

    @property
    def before(self) -> bool:
        """Whether the split-off word stands before the rest (*be*)."""
        return self.part == BE[1]


def split(
    written: str,
    spelling: str,
    *,
    bank: Mapping[str, tuple[str, ...]],
    functions: Mapping[str, tuple[str, ...]],
    finite: Callable[[str], bool],
    participle: Callable[[str], bool],
    counts: Mapping[str, int] | None,
    key: Callable[[str], str],
) -> Split | None:
    """Whether a word is an old joined spelling of «به» + word or word + «است».

    ``written`` is the word as the text writes it, ``spelling`` its key;
    ``finite`` says whether the stems build a finite verb form of a spelling
    and ``participle`` whether they build a past participle; ``counts`` how
    often the corpus writes each spelling (keyed by ``key``), or None where
    the counts are not there.
    """
    if counts is None or spelling in functions or spelling in bank or len(spelling) < 3:
        return None
    if _ending(spelling, bank):
        return None  # بهای is بها + ی (*Bahāy*), بابی باب + ی
    return _be(
        written, spelling, bank, functions, finite, participle, counts, key
    ) or _ast(written, spelling, bank, functions, finite, counts, key)


def _be(
    written: str,
    spelling: str,
    bank: Mapping[str, tuple[str, ...]],
    functions: Mapping[str, tuple[str, ...]],
    finite: Callable[[str], bool],
    participle: Callable[[str], bool],
    counts: Mapping[str, int],
    key: Callable[[str], str],
) -> Split | None:
    if not spelling.startswith(_BE) or not written.startswith(_BE):
        return None
    rest = _bare_start(written[1:])
    rest_key = key(rest)
    if len(rest_key) < 2 or rest_key.startswith(_ARTICLE):
        return None  # بالله, بالحق: the Arabic bi- and the article
    if _verb(spelling, finite) or _verb(rest_key, finite) or participle(rest_key):
        return None  # بکن, بگوید, بگوئی, بنشسته: the verb prefix be-
    if _glide(rest_key, functions):
        return None  # بدین, بدان, بدو: «be» with its d before a pronoun, one word
    if _pronoun(spelling, rest_key, bank, counts):
        return None  # برایت is برای + ت (*barāyat*), not «به» + رایت
    known = rest_key in bank or rest_key in functions
    return (
        Split(rest, BE[1]) if _corpus_says(rest_key, spelling, counts, known) else None
    )


def _ast(
    written: str,
    spelling: str,
    bank: Mapping[str, tuple[str, ...]],
    functions: Mapping[str, tuple[str, ...]],
    finite: Callable[[str], bool],
    counts: Mapping[str, int],
    key: Callable[[str], str],
) -> Split | None:
    rest = _before_ast(written) if spelling.endswith(_AST) else None
    if rest is None:
        return None
    rest_key = key(rest)
    if len(rest_key) < 2 or rest_key[-1] in _VOWEL_LETTERS:
        return None  # خداست, اوست, چیست: today's spelling too
    if finite(spelling) or finite(rest_key):
        return None  # خواست; رفتست is the perfect, not «است» apart
    if rest_key not in bank and rest_key not in functions:
        return None
    if _corpus_says(rest_key, spelling, counts, known=True):
        return Split(rest, AST[1])
    return None


def _ending(spelling: str, bank: Mapping[str, tuple[str, ...]]) -> bool:
    """Whether the spelling is a bank word and the ending ی or ها (بهای).

    Not where the bank word is itself built with *be-* (بجای *bejāy*, بچیز
    *bečiz*): بجایی and بچیزی are «به» + جایی, چیزی far more often.
    """
    return any(_held(spelling, ending, bank) for ending in _ENDINGS)


def _pronoun(
    spelling: str,
    rest: str,
    bank: Mapping[str, tuple[str, ...]],
    counts: Mapping[str, int],
) -> bool:
    """Whether the spelling is a bank word and a joined pronoun (برایت).

    Only where the corpus writes that word far more often than the rest
    (برای against رایت): a short ending cuts too much off otherwise
    (بایشان is «به» + ایشان, not بای + شان; بزینت «به» + زینت).
    """
    for ending in _PRONOUNS:
        if _held(spelling, ending, bank) and counts.get(
            spelling[: -len(ending)], 0
        ) >= RATIO * counts.get(rest, UNSEEN):
            return True
    return False


def _held(spelling: str, ending: str, bank: Mapping[str, tuple[str, ...]]) -> bool:
    """Whether the spelling is a bank word, not built with *be-*, and the ending."""
    if not spelling.endswith(ending):
        return False
    readings = bank.get(spelling[: -len(ending)], ())
    return bool(readings) and not all(r.startswith(BE[1]) for r in readings)


def _verb(spelling: str, finite: Callable[[str], bool]) -> bool:
    """Whether the spelling is a finite verb form; old ئی is today's یی (بگوئی).

    A verb with an object pronoun (بگویمت, بگفتمش) is not caught: stripping
    the pronoun leaves too many nouns the generous stems read as verbs
    (بدوست as *bedus* + ت), so those few are split wrongly.
    """
    return finite(spelling.replace("ئی", "یی"))


def _before_ast(written: str) -> str | None:
    """The word before its last two letters if they are ست, signs aside (آنسْت)."""
    letters = [
        i
        for i, ch in enumerate(written)
        if not unicodedata.combining(ch) and ch not in "\u200c\u0640"
    ]
    if len(letters) < 2 or written[letters[-2]] + written[letters[-1]] != _AST:
        return None
    return written[: letters[-2]]


def _bare_start(rest: str) -> str:
    """The rest without the signs and joiners left over from the split-off ب."""
    while rest and (unicodedata.combining(rest[0]) or rest[0] in "\u200c\u0640"):
        rest = rest[1:]
    return rest


def _glide(rest: str, functions: Mapping[str, tuple[str, ...]]) -> bool:
    """Whether the rest is «د» and a pronoun: بدین is *bedin*, not «be» + دین."""
    if not rest.startswith("د"):
        return False
    tail = rest[1:]
    forms = {"ا" + tail, "آ" + tail}
    if tail.startswith("ا"):
        forms.add("آ" + tail[1:])
    return any(form in functions for form in forms)


def _corpus_says(rest: str, whole: str, counts: Mapping[str, int], known: bool) -> bool:
    """Whether the corpus writes the rest alone far more often than the whole.

    A rest the bank or the function-word list holds is a word already; the
    corpus need only show it is written alone more often (:data:`RATIO`), not
    that it is frequent (:data:`FLOOR`): انبازی beside بانبازی.
    """
    alone = counts.get(rest, 0)
    whole_count = counts.get(whole, UNSEEN)
    return alone >= (1 if known else FLOOR) and alone >= RATIO * whole_count
