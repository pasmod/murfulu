"""How many of the bank's words are built on each reading of a spelling.

The choice model (:mod:`.choice`) learned which reading a spelling takes from
the places where editions vowel a word. Editions vowel the **unusual**
reading: «گِل» where گل is clay, «دُرد» where درد is the dregs; the usual
*Gol* and *Dard* go unmarked. So the marked corpus counts *Gel* 405 times and
*Gol* 311, *Dord* 276 times and *Dard* 34, and where it has no answer at all
(کوه, بزرگ, سفید) the readings tie and the tie fell to the alphabet: *Kovve*,
*Bazrag*, *safid* (the linguist's examples, 2026-12-03).

A second witness that the marking does not bias: the bank itself. A reading
in daily use is the head of many words, so the bank holds many words that
begin or end with the spelling read that way: گلاب *Golāb*, گلدان *Goldān*,
گلستان *Golestān* … (212 words read *Gol-*, 61 *Gel-*); کوهستان, کوهنورد …
(85 *Kuh-*, none *Kovve-*). :class:`Families` counts them. It is a count of
letters and sounds, not of morphemes (ترکیب *tarkib* counts for *Tark*), and
it is not calibrated: it may decide which reading comes first, never how
sure the screen is of it (:meth:`murfulu.behnevis.transcribe.Transcriber._read`).
"""

from __future__ import annotations

from bisect import bisect_left
from collections import Counter
from collections.abc import Mapping, Sequence

from murfulu.behnevis.letters import latin_key


class Families:
    """The bank's words that begin or end with a spelling, by their reading."""

    def __init__(self, bank: Mapping[str, Sequence[str]]) -> None:
        self.bank = bank
        self._forward = sorted(bank)
        self._backward = sorted(spelling[::-1] for spelling in bank)
        self._counted: dict[tuple[str, tuple[str, ...]], dict[str, int]] = {}

    def _starting(self, keys: list[str], part: str) -> list[str]:
        """The longer keys of a sorted list that start with ``part``."""
        found: list[str] = []
        i = bisect_left(keys, part)
        while i < len(keys) and keys[i].startswith(part):
            if keys[i] != part:
                found.append(keys[i])
            i += 1
        return found

    def counts(self, spelling: str, readings: Sequence[str]) -> dict[str, int]:
        """For each reading, how many bank words are built on it.

        A word counts for the reading its own reading begins with (when the
        word begins with the spelling) or ends with (when it ends with it);
        where two readings fit (*bar*, *bari*), the longer one, so each word
        counts once. Case and the stress accent are ignored: readings that
        differ only in them (*Xāh*, *xāh*) share one count, since the family
        says nothing about a word's class.
        """
        unique = tuple(dict.fromkeys(readings))
        cached = self._counted.get((spelling, unique))
        if cached is not None:
            return cached
        keys = {latin_key(reading) for reading in unique} - {""}
        found: Counter[str] = Counter()
        sides = (
            (self._starting(self._forward, spelling), str.startswith),
            (
                [s[::-1] for s in self._starting(self._backward, spelling[::-1])],
                str.endswith,
            ),
        )
        for words, fits in sides:
            for word in words:
                for latin in self.bank[word]:
                    plain = latin_key(latin)
                    hits = [k for k in keys if fits(plain, k)]
                    if hits:
                        found[max(hits, key=len)] += 1
        out = {reading: found[latin_key(reading)] for reading in unique}
        self._counted[(spelling, unique)] = out
        return out
