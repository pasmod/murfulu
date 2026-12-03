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
Measured against the linguist's examples and on four corpus texts by
``tools/measure_behnevis_ezafe.py``; switched by ``unmarked_ezafe`` in
``rules/behnevis_writing.yaml``. Unconfirmed.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Sequence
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
) -> bool:
    """Whether word ``i`` carries an ezafe the text does not write."""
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
