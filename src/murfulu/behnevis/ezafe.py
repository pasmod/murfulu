"""The ezafe the text does not mark: the smallest analysis of a phrase that finds it.

Persian writes the ezafe only now and then (a kasra, ـٔ, ۀ); Behnevis writes
it always, as *é* (rule 17 of the linguist's book). Where the text marks it,
:mod:`.writing` writes it; this module decides the rest, word by word, from
four things the system already knows:

- **the word classes of the bank** — karbon's groups, the linguist's own
  terms: نام (noun), برنام (adjective), کارنام, کاربهر, وام‌واژه; چون‌واژه
  (adverb), پیش‌واژه, پیوند‌واژه, جانام, صوت — for the reading the
  transcriber chose;
- whether the stems build a **finite verb** of the spelling (:mod:`.verbs`);
- **punctuation** between the words;
- the **plural «های»**, whose ی after the plural is the ezafe written
  (دستورهای واژه‌سازی).

A word takes the ezafe when it heads a phrase: its reading is a noun or an
adjective (not an adverb, preposition, conjunction, pronoun, numeral or verb),
the next word follows with no punctuation between and is an adjective — or,
after the plural «های», any noun or adjective — and nothing says the two
belong to different parts of the clause. Three things
say so: a numeral before the word (*se ruz kār*: a counted noun), a finite
verb straight after the next word (*Masti Xomār ārad*, *āsemān ābi ast*: a
subject or object, then its predicate or compound verb), and «را» after the
next word (its object). A superlative (*behtarin Piše*) stands before its
noun without an ezafe.

These cost recall on purpose (*Deraxté Dusti benešān* is missed): a wrong *é*
in a correct line is worse than a missing one (DECISIONS 2026-12-03, third).

**From the sentence** (2026-12-12, :class:`Sentence`; the lists are in the
writing rules file). Three places where the sentence shows a head, though
the bank's classes cannot: a word the bank lacks before a personal pronoun
(*Hālé vey*: the existing pronoun rule needs a nām's capital); a noun before
«این» or «آن» and a noun (*Mesālé in har*, *Aslé ān Jowhar*); and, after a
preposition, a noun before a noun (*az Hālé Konešé mā*, *be Niruyé Xodā*): a
preposition opens a phrase, so the noun after it is no subject whose object
follows. Each stops where the next part may be a clause's own: «را», a verb
(its prefix written apart included: *mi konad*), a participle or the copula
after the second word, a pronoun and a verb after it (*be Pārsi tafsiré vey
konand*), the clause's end; and at a numeral or quantifier, a compound
preposition (*suyé*), a name's *Bu* or *ebn*, an Arabic article nearby, and
a word the bank lacks whose guessed reading ends in the indefinite *-i*
(*pas az moddati*) or the ordinal *-in* (*be avvalin qesmat*). «تا» is no
preposition here: it is as often «so that». Measured on the Daneshnameh
sample, the gold check and sixteen classical documents (FINDINGS 2026-12-12).

Measured against the linguist's examples and on four corpus texts by
``tools/measure_behnevis_ezafe.py``; switched by ``unmarked_ezafe`` in
``rules/behnevis_writing.yaml``. Unconfirmed.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Callable, Collection, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from murfulu.behnevis.writing import Piece

#: The bank's classes of a word that can head an ezafe phrase.
CONTENT = frozenset({"نام", "کارنام", "برنام", "کاربهر", "وام‌واژه"})
#: The classes of a word that follows its head with an ezafe in the analysis:
#: adjectives only. A noun after a noun is as often the next part of the
#: clause (*Mardomān Zabān … derāz kardand*, subject and object) as the
#: head's complement (*Šāeré Vāžehā*), and nothing short of a parser tells
#: them apart; an adjective after a noun is its attribute unless a verb
#: follows (*Šahr bozorg ast*).
ADJECTIVE = frozenset({"برنام", "کاربهر"})
#: Classes that rule a reading out, even beside a content class: an adverb
#: (diruz, injā), a preposition, a conjunction, a pronoun, an interjection.
FUNCTION = frozenset({"چون‌واژه", "پیش‌واژه", "پیوند‌واژه", "جانام", "صوت", "پسوند"})

#: (the word as written, its reading) → the bank's classes of that reading.
Classes = Callable[[str, str], Collection[str]]

_ZWNJ = "‌"
#: The Arabic article: a word that starts with it stands in an Arabic phrase,
#: whose من and ما are no Persian pronouns.
_ARTICLE = "ال"
#: Punctuation that ends a clause (as :mod:`.writing` writes it, in Latin).
_END = frozenset(".!?:;")


def _never(spelling: str) -> bool:
    return False


@dataclass(frozen=True)
class Sentence:
    """What the sentence rules ask besides the classes (see the module).

    The word lists come from ``rules/behnevis_writing.yaml``; ``classless``
    says the bank lacks a spelling and it is no function word or verb form,
    ``participle`` that the stems build a past participle of it.
    """

    classless: Callable[[str], bool] = _never
    participle: Callable[[str], bool] = _never
    #: Personal pronouns (Latin) after a word the bank lacks.
    pronouns: frozenset[str] = frozenset()
    #: All personal pronouns (Latin), with *man* and *mā*: a pronoun and a
    #: verb after the second word end the phrase.
    persons: frozenset[str] = frozenset()
    #: Verb prefixes written as a word of their own (spelling): می, همی.
    verb_prefixes: frozenset[str] = frozenset()
    #: «این», «آن» (Latin).
    demonstratives: frozenset[str] = frozenset()
    #: Simple prepositions (Latin) that open a noun phrase.
    prepositions: frozenset[str] = frozenset()
    #: Compound prepositions without their é (Latin): *suy*, *barāy*.
    linking: frozenset[str] = frozenset()
    #: The copula and endings that are a verb of their own (spelling).
    copulas: frozenset[str] = frozenset()
    #: Closed-class words (spelling) that head no noun phrase and are no
    #: noun after one: quantifiers (چند, هر), اما, چرا.
    quantifiers: frozenset[str] = frozenset()
    #: Name parts and epithets that take no ezafe before them or after them
    #: (spelling): بو, ابن, تعالی.
    names: frozenset[str] = frozenset()


#: The plural with the ezafe's ی: «های» written on (کتاب‌های من).
_PLURAL_EZAFE = "های"


def content(classes: Collection[str], allowed: frozenset[str] = CONTENT) -> bool:
    """Whether a reading's classes are among ``allowed`` and no function word's."""
    found = set(classes)
    return bool(found & allowed) and not found & FUNCTION


def adjective(classes: Classes, piece: Piece) -> bool:
    """Whether the bank's classes make the word's reading an adjective only.

    For the ezafe before a personal pronoun (*delnegarāné to*, *Dusté šomā*),
    which :mod:`.writing` otherwise gives a noun alone (a capital).
    """
    return content(classes(piece.fa, piece.latin or ""), ADJECTIVE)


def _plural_ezafe(piece: Piece) -> bool:
    """The word ends in «های» after a half-space: a plural with its ezafe."""
    head, joiner, tail = piece.fa.strip(_ZWNJ).rpartition(_ZWNJ)
    return bool(joiner and head and tail == _PLURAL_EZAFE)


def unmarked(
    pieces: Sequence[Piece],
    i: int,
    *,
    classes: Classes,
    verb: Callable[[str], bool],
    ra: str,
    numerals: Collection[str],
    sentence: Sentence | None = None,
) -> bool:
    """Whether word ``i`` carries an ezafe the text does not write."""
    if _phrase(pieces, i, classes=classes, verb=verb, ra=ra, numerals=numerals):
        return True
    return sentence is not None and _sentence(
        pieces, i, sentence, classes=classes, verb=verb, ra=ra, numerals=numerals
    )


def _phrase(
    pieces: Sequence[Piece],
    i: int,
    *,
    classes: Classes,
    verb: Callable[[str], bool],
    ra: str,
    numerals: Collection[str],
) -> bool:
    """The smallest analysis: a noun or adjective before an adjective."""
    piece, following = pieces[i], pieces[i + 1] if i + 1 < len(pieces) else None
    if following is None or piece.after or not following.latin:
        return False
    latin = piece.latin or ""
    if piece.written.endswith(("é", "í")) or latin.endswith("tarin"):
        return False
    plural = _plural_ezafe(piece)
    if (piece.spelling or "") in numerals or verb(piece.spelling or ""):
        return False  # a numeral, or a verb the bank also holds as a noun
    if not (plural or content(classes(piece.fa, latin))):
        return False
    spelling = following.spelling or ""
    if spelling == ra or spelling in numerals or verb(spelling):
        return False
    # After the plural «های» the script itself writes the ezafe: any noun or
    # adjective may follow. Otherwise an adjective only.
    allowed = CONTENT if plural else ADJECTIVE
    if not content(classes(following.fa, following.latin), allowed):
        return False
    if i and (pieces[i - 1].spelling or "") in numerals:
        return False  # a counted noun: se ruz kār
    after = (pieces[i + 2].spelling or "") if i + 2 < len(pieces) else None
    # The next word is an object, or a predicate before its verb.
    return after is None or bool(following.after) or not (after == ra or verb(after))


def _sentence(
    pieces: Sequence[Piece],
    i: int,
    sentence: Sentence,
    *,
    classes: Classes,
    verb: Callable[[str], bool],
    ra: str,
    numerals: Collection[str],
) -> bool:
    """The three places where the sentence shows the head (see the module)."""
    piece, following = pieces[i], pieces[i + 1] if i + 1 < len(pieces) else None
    if following is None or piece.after or not following.latin or not piece.latin:
        return False
    spelling = piece.spelling or ""
    if piece.written.endswith(("é", "í")) or piece.latin.endswith("tarin"):
        return False
    if spelling in numerals or verb(spelling):
        return False
    if spelling in sentence.names or spelling in sentence.quantifiers:
        return False
    if i and (pieces[i - 1].spelling or "") in numerals:
        return False
    if any(
        (one.spelling or "").startswith(_ARTICLE)
        for one in pieces[max(0, i - 1) : i + 3]
    ):
        return False  # an Arabic phrase: من *min*, ما *mā*

    def verbal(j: int) -> bool:
        """Word j is «را», a verb form, the copula, or a verb's own prefix.

        A prefix written apart (می کند, نمی کند) starts a verb: rule 4 joins
        it only after this rule has run.
        """
        one = (pieces[j].spelling or "") if j < len(pieces) else ""
        return bool(one) and (
            one == ra
            or verb(one)
            or sentence.participle(one)
            or one in sentence.copulas
            or one in sentence.verb_prefixes
            or (one[:1] == "ن" and one[1:] in sentence.verb_prefixes)
        )

    def blocked(j: int) -> bool:
        """Word j ends a part of the clause: «را», a verb or the clause's end.

        A comma after it does not: the phrase ends there (*az Peyvandé Māye,*).
        """
        mark = pieces[j].after.strip()[:1]
        if mark in _END or j + 1 >= len(pieces):
            return True
        if mark:
            return False
        # A pronoun and a verb after it: *be Pārsi tafsiré vey konand*.
        return verbal(j + 1) or (
            plain_latin(pieces[j + 1]) in sentence.persons and verbal(j + 2)
        )

    unknown = sentence.classless(spelling) and not sentence.participle(spelling)
    if unknown and piece.latin.endswith(("i", "in")):
        return False  # the indefinite -i (*pas az moddati*), an ordinal (*avvalin*)
    nxt = plain_latin(following)
    # A word the bank lacks before a personal pronoun: *Hālé vey*.
    if unknown and nxt in sentence.pronouns:
        return bool(following.after) or not verbal(i + 2)
    noun = piece.latin[:1].isupper() or (
        content(classes(piece.fa, piece.latin)) or unknown
    )
    if not noun or content(classes(piece.fa, piece.latin), ADJECTIVE):
        return False

    def nominal(j: int) -> bool:
        one = pieces[j]
        word = one.spelling or ""
        if not one.latin or word in numerals or word in sentence.quantifiers:
            return False
        if word in sentence.names or verbal(j) or word.startswith(_ARTICLE):
            return False
        if plain_latin(one).removesuffix("e") in sentence.linking:
            return False  # a compound preposition: *suyé*
        return bool(
            one.latin[:1].isupper()
            or content(classes(one.fa, one.latin))
            or sentence.classless(word)
        )

    # A noun before «این» or «آن» and a noun: *Mesālé in har*.
    if nxt in sentence.demonstratives:
        return (
            not following.after
            and i + 2 < len(pieces)
            and nominal(i + 2)
            and not blocked(i + 2)
        )
    # After a preposition, a noun before a noun: *az Hālé Konešé mā*.
    before = pieces[i - 1] if i else None
    return (
        before is not None
        and not before.after
        and plain_latin(before) in sentence.prepositions
        and nominal(i + 1)
        and not blocked(i + 1)
    )


def plain_latin(piece: Piece) -> str:
    """A piece's reading compared as the lists are: lower case, no stress accent.

    As :func:`.writing.plain`, which this module cannot import.
    """
    text = unicodedata.normalize("NFD", (piece.latin or "").lower())
    text = text.replace("\u0301", "")
    return unicodedata.normalize("NFC", text).replace("é", "e")
