"""Which sound shapes the bank's readings attest, for ranking guesses from the letters.

The letter model (:mod:`.letters`) guesses each letter's Latin from its
surroundings, one letter at a time, so nothing stops it from leaving out a
vowel the word needs: حکمت *hekmt*, موضوع *mvzu*, ریاضت *ryāzt*, حیوان
*hyavān*. Persian does not allow those shapes — no word starts with two
consonants, and only some pairs of consonants end a word — and the bank's own
readings say which shapes occur. This counts, over every reading of the bank:

- the consonants a word **starts** with, where there are two or more;
- the consonants a word **ends** with, where there are **three** or more:
  two may end any Arabic loan (*lotf*, *haml*, *mahz*), and the bank, which
  holds few of them, attests too few such pairs to judge by;
- every run of **three or more consonants** inside a word;
- every pair of **vowels** standing side by side.

A reading **fits** when each of its shapes occurs at least :attr:`Shapes.least`
times in the bank. The transcriber then takes the letter model's likeliest
guess that fits (:meth:`.Transcriber._guess`): *hekmat*, *muzu*, *riyāzt*,
*hayavān* — a shape attested, not yet the right word; where none of its
guesses fits, the first stands (اشارت stays *ešārt*: two consonants at the
end are not checked).

Measured on the bank's own words, the letter model learning from nine in ten
and guessing the tenth (FINDINGS 2026-12-12): the whole word right 54.3 % →
57.5 %, 203 words better and 24 worse of 5,583; on two other splits 55.8 →
58.6 % and 54.3 → 56.8 %. The words made worse are mostly compounds whose
seam joins three consonants the bank has seldom seen (*abrgir*). Checking
two-consonant endings too gained 0.3 points more there and lost *lotf*,
*haml* and *mahz* in Saadi's Golestan.

The letters are compared as :func:`.letters.latin_key` gives them: lower case,
no accents; ˈ counts as a consonant and so does *y*. A doubled letter the
text marks with a shadda counts once (``doubled``), since the shadda lengthens
one consonant: حَقّداری *haqqdāri* has the run *qd*, not *qqd* (the review of
2026-12-12). Elsewhere it counts twice: a double the letter model wrote
before another consonant (*dorrsad*, *tardd*) is the mistake the shapes catch.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field

from murfulu.behnevis.letters import latin_key

#: The vowels of a reading as :func:`.letters.latin_key` writes it.
VOWELS = frozenset("aāeiou")
_INSIDE = re.compile(r"[^aāeiou]{3,}")
#: A consonant written twice for its shadda, after a vowel as a shadda
#: always stands: counted once (*ihbbehm* keeps its run *hbb*).
_DOUBLED = re.compile(r"(?<=[aāeiou])([^aāeiou])\1")
#: The fewest consonants at a word's end that are checked (see above).
_ENDING = 3


def parts(
    reading: str, *, doubled: bool = False
) -> tuple[str, str, list[str], list[str]]:
    """A reading's shapes: its edge consonants, its long runs, its vowel pairs.

    The first and last are the consonant runs at the edges (empty where the
    word starts or ends with a vowel); the runs are those of three or more
    consonants between them; the pairs are two vowels side by side. With
    ``doubled``, a consonant written twice after a vowel counts once.
    """
    word = latin_key(reading)
    if doubled:
        word = _DOUBLED.sub(r"\1", word)
    start = 0
    while start < len(word) and word[start] not in VOWELS:
        start += 1
    end = len(word)
    while end > start and word[end - 1] not in VOWELS:
        end -= 1
    inside = _INSIDE.findall(word[start:end])
    pairs = [
        word[i : i + 2]
        for i in range(len(word) - 1)
        if word[i] in VOWELS and word[i + 1] in VOWELS
    ]
    return word[:start], word[end:], inside, pairs


@dataclass
class Shapes:
    """How often each shape occurs among the bank's readings."""

    #: How often a shape must occur in the bank to count as attested.
    least: int = 3
    starts: Counter[str] = field(default_factory=Counter)
    ends: Counter[str] = field(default_factory=Counter)
    inside: Counter[str] = field(default_factory=Counter)
    pairs: Counter[str] = field(default_factory=Counter)

    @classmethod
    def from_readings(cls, readings: Iterable[str], least: int = 3) -> Shapes:
        """Count the shapes of every reading (a reading held twice counts twice)."""
        shapes = cls(least=least)
        for reading in readings:
            first, last, inside, pairs = parts(reading)
            if len(first) >= 2:
                shapes.starts[first] += 1
            if len(last) >= _ENDING:
                shapes.ends[last] += 1
            shapes.inside.update(inside)
            shapes.pairs.update(pairs)
        return shapes

    def fits(self, reading: str, *, doubled: bool = False) -> bool:
        """Whether every shape of the reading is attested in the bank.

        ``doubled``: the text marks the reading's doubled letters with a
        shadda, so each counts once (:func:`parts`).
        """
        first, last, inside, pairs = parts(reading, doubled=doubled)
        if len(first) >= 2 and self.starts[first] < self.least:
            return False
        if len(last) >= _ENDING and self.ends[last] < self.least:
            return False
        if any(self.inside[run] < self.least for run in inside):
            return False
        return all(self.pairs[pair] >= self.least for pair in pairs)
