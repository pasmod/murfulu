"""Rule 3 of the Behnevis book: ع and ء written *ˈ*, placed from the spelling.

The linguist's version 1 (writing rule 3, 2026-12-03) writes ع and ء — in
Arabic loanwords the only letters without a Persian sound of their own — as
the glottal stop *ˈ* in three places: between two vowels (*Soˈāl*, *Raˈis*,
*Sāˈat*, *tabiˈi*), after a vowel before a consonant (*Moˈmen*, *Taˈsir*,
*Maˈlum*, *baˈd*), and at a word's end (*Jozˈ*, *Šeyˈ*, *Suˈ*, *Jamˈ*,
*Nowˈ*). Not at a word's start (*Elm*, *Ālam*), and a final hamza Persian
no longer says is dropped (*Emzā*, *Enšā*, *Estesnā*).

karbon's readings almost never write *ˈ* (6 of the bank's 1,791 readings
with ع or ء after the first letter). Its engine writes ع as one vowel letter
instead: the vowel the ع carries, or *a* as a stand-in where it carries none
(karbon's phonemizer, rule D4): معلوم *maalum*, نعمتی *neamati*, ساعتی
*sāati*; older readings leave it out (مفعولی *mafuli*). The letter-by-letter
guess learns the same habit from the bank. So the spelling says where the ع
stands and the reading which vowels stand around it; together they place the
*ˈ* (:func:`place`):

- after a long vowel the ع carries the vowel that follows: *sāati* →
  *sāˈati* (inside an Arabic word no ā + ع + consonant occurs);
- a vowel written for the ع before another vowel, or at the end of the word
  or of a compound's part, is the stand-in: *saaādat* → *saˈādat*, *anvāe*
  → *anvāˈ*, *jama* → *jamˈ*;
- after a short vowel, an *a* before a single consonant is the stand-in
  (*maalum* → *maˈlum*), before a doubled one the ع's own vowel (*moallem*
  → *moˈallem*); an *e* or *o* there is always its own vowel, since the
  stand-in is *a*. A vowel sign on the ع in the text decides first;
- the result must be a Persian syllable: no two vowels side by side at the
  *ˈ*, no word starting on two consonants, none ending on three (*taalq* is
  not *taˈlq* but *taˈalq*);
- a final ء after ā is the hamza Persian no longer says: nothing is written,
  as in all three of the rule's examples;
- ئ that the reading writes *y* before *i* is rule 2's glide (پائیز
  *Pāyiz*, روئینه *ruyine*), not rule 3's.

Measured on the 1,340 words of the bank whose vowel signs settle it
(2026-12-04, docs/FINDINGS.md): 94 % of the places written agree with the
signs; most of the rest are readings already wrong in other ways.

What stays unclear stays open, with a reason (:class:`Place`): a place the
rule does not name (after a consonant: کنعان, قطعه, مسئله; between two
consonants), the start of a compound's part (بی‌عفافی: a word's start or
not?), a reading that allows two places, ئ read as the glide *y* elsewhere
(دائره, فائده: rule 2's *y* or rule 3's *ˈ* in an Arabic word?), and أ, إ,
ؤ whose seat the reading writes as a long vowel or a consonant (تأثیر
*tāsir*).
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from murfulu.search.harakat import _UNWRITTEN, LETTERS

#: The mark Behnevis writes for the glottal stop.
MARK = "ˈ"
#: The letters rule 3 writes as the glottal stop: ع, ء, and the hamza on its
#: seats (ئ on ی, أ and إ on ا, ؤ on و).
GLOTTAL = frozenset("عءئؤأإ")
#: The hamzas on a vowel letter, which the bank and the guess read as the
#: letter under them.
_SEATED = frozenset("أإؤ")
_VOWELS = frozenset("aāeiou")
_LONG = frozenset("āiu")
#: What each letter may stand for in a reading.
_TABLE: dict[str, tuple[str, ...]] = {
    **LETTERS,
    "أ": LETTERS["ا"],
    "إ": LETTERS["ا"],
    "ؤ": LETTERS["و"],
    # ء is never the glide here: شیء is *šey* and ˈ, not *še* and *y*.
    "ء": ("", MARK),
}
#: A seat's own Latin that is the short vowel before the hamza on it
#: (سؤال *so*-ˈ-*āl*, تأثیر *ta*-ˈ-*sir*).
_SEAT_VOWELS = frozenset("aeou")
_FATHA, _KASRA, _DAMMA, _SUKUN = "َ", "ِ", "ُ", "ْ"
_CARRIED = frozenset(_FATHA + _KASRA + _DAMMA + "ًٌٍ")
_HARAKAT = re.compile("[ً-ٰٕٓـ]")
_FOLD = str.maketrans({"ي": "ی", "ك": "ک", "ة": "ه", "ۀ": "ه", "ى": "ی"})
_JOINERS = ("‌", " ", "-")
#: At most this many ways of lining a word up with its reading are compared.
_MAX_WAYS = 400


@dataclass(frozen=True)
class Place:
    """One ع or ء of a word, and what rule 3 did there.

    ``outcome`` is ``written`` (the *ˈ* is in the result), ``dropped`` (a
    final ء Persian no longer says), ``glide`` (ئ read *y* before *i*, rule
    2's), ``already`` (the reading has it) or ``open`` (a person decides).
    For an open place, ``why`` says what is unclear: ``after_consonant``,
    ``between_consonants``, ``part_start``, ``glide``, ``seat``,
    ``two_places`` or ``no_place``. For a written one it names the rule's
    place: ``between_vowels``, ``before_consonant`` or ``word_end``.
    """

    letter: str
    index: int
    outcome: str
    why: str = ""

    @property
    def done(self) -> bool:
        """Whether nothing is left for a person at this place."""
        return self.outcome != "open"


@dataclass(frozen=True)
class Word:
    """A word as rule 3 reads it: letters, part starts, vowel signs."""

    letters: str
    starts: frozenset[int]
    signs: dict[int, str]


def letters(written: str) -> Word:
    """A word as rule 3 reads it.

    No vowel signs and no joiners in ``letters``; ي, ك and ة as Persian
    writes them, and the ezafe's hamza over a final ه dropped (it is rule
    17's). A part starts at the first letter and after a half-space or a
    space; ``signs`` keeps the vowel signs after each letter (مُعَلِّم).
    """
    text = unicodedata.normalize("NFC", written)
    text = text.replace("یٔ", "ئ").replace("هٔ", "ه").translate(_FOLD)
    out: list[str] = []
    starts = {0}
    signs: dict[int, str] = {}
    for ch in text:
        if ch in _JOINERS:
            starts.add(len(out))
        elif _HARAKAT.match(ch) or ch == "ٔ":
            if out:
                signs[len(out) - 1] = signs.get(len(out) - 1, "") + ch
        else:
            out.append(ch)
    return Word("".join(out), frozenset(starts), signs)


def glottal_after_start(written: str) -> bool:
    """Whether the word has a letter of rule 3 after its first."""
    return any(ch in GLOTTAL for ch in letters(written).letters[1:])


def _ways(word: str, latin: str) -> list[list[tuple[int, str, str]]]:
    """Every way of lining the letters up with the reading.

    For each letter: where its Latin starts, its own Latin, and the short
    vowel the script leaves unwritten after it ('' if none). ع never has a
    vowel of its own *and* an unwritten one: the engine writes one for it.
    """
    found: list[list[tuple[int, str, str]]] = []

    def walk(i: int, j: int, pieces: list[tuple[int, str, str]]) -> None:
        if len(found) >= _MAX_WAYS:
            return
        if i == len(word):
            if j == len(latin):
                found.append(list(pieces))
            return
        letter = word[i]
        for spelled in _TABLE[letter]:
            ways = [spelled]
            if spelled and spelled[0] not in _VOWELS and spelled != MARK:
                ways.append(spelled[0] + spelled)  # a doubled letter
            for way in ways:
                if not latin.startswith(way, j):
                    continue
                k = j + len(way)
                walk(i + 1, k, [*pieces, (j, way, "")])
                own_vowel = letter == "ع" and way in _VOWELS
                if k < len(latin) and latin[k] in _UNWRITTEN and not own_vowel:
                    walk(i + 1, k + 1, [*pieces, (j, way, latin[k])])

    walk(0, 0, [])
    return found


def _plain(reading: str) -> str:
    """The reading compared: lower case, é and í as e and i, same length."""
    low = unicodedata.normalize("NFC", reading).lower()
    return low.replace("é", "e").replace("í", "i")


def _kind(ch: str | None) -> str:
    if ch is None:
        return "#"
    return "V" if ch in _VOWELS else "C"


@dataclass(frozen=True)
class _Edit:
    """The *ˈ* at ``at``, over ``width`` letters of the reading (0: inserted).

    ``voiced``: the lining-up gave the ع a vowel, as karbon's engine does.
    """

    at: int
    width: int
    outcome: str
    why: str
    voiced: bool = False


def _decide(
    latin: str,
    letter: str,
    piece: tuple[int, str, str],
    *,
    last: bool,
    doubled_next: bool,
    sign: str = "",
) -> list[_Edit]:
    """Where one lining-up may put the *ˈ* for one ع or ء, likeliest first."""
    start, own, unwritten = piece
    before = latin[start - 1] if start else None
    end = start + len(own) + len(unwritten)
    after = latin[end] if end < len(latin) else None
    if own == MARK:
        return [_Edit(start, 1, "already", "")]
    if own == "y":
        if letter == "ئ" and after == "i":
            return [_Edit(start, 0, "glide", "")]
        return [_Edit(start, 0, "open", "glide")]
    if letter in _SEATED:
        if own in _SEAT_VOWELS:
            # The seat's vowel is the one before the hamza: ˈ after it.
            seat = start + len(own)
            following = latin[seat] if seat < len(latin) else None
            return [_place(seat, 0, own[-1], following)]
        if own:
            return [_Edit(start, 0, "open", "seat")]  # ā or a consonant
    if before is None:
        return [_Edit(start, 0, "open", "no_place")]
    vowel = own or unwritten
    voiced = letter == "ع" and bool(vowel)
    if not vowel:
        # Nothing written for it: the ˈ goes where it stands.
        return [_place(start, 0, before, after)]
    stand_in = _place(start, len(vowel), before, after, voiced=voiced)
    carried = _place(start, 0, before, vowel, voiced=voiced)
    if after is None:
        # No ع or ء carries a vowel at the end: the vowel is the stand-in.
        # With letters still to come (a silent ه), the reading is unclear.
        return [stand_in] if last else [_Edit(start, 0, "open", "no_place")]
    if after in _VOWELS:
        return [stand_in]  # two vowels cannot stand side by side
    if letter != "ع":
        return [carried]  # ء and ئ get no stand-in: a vowel after is theirs
    if any(mark in sign for mark in _CARRIED):
        return [carried, stand_in]  # the text marks its vowel (مُعَلِّم)
    if _SUKUN in sign:
        return [stand_in, carried]
    if vowel != "a" or (before in _LONG or doubled_next) and not last:
        # e and o are never the stand-in; after a long vowel or before a
        # doubled consonant an a is the ع's own (sāˈat, moˈallem).
        return [carried, stand_in]
    # After a short vowel before a single consonant, or at a part's end:
    # the stand-in (maˈlum, jamˈ).
    return [stand_in, carried]


def _place(
    at: int, width: int, before: str, after: str | None, *, voiced: bool = False
) -> _Edit:
    """The edit, written if rule 3 names the place, open if it does not."""
    left, right = _kind(before), _kind(after)
    if left == "V" and right == "V":
        return _Edit(at, width, "written", "between_vowels", voiced)
    if left == "V" and right == "C":
        return _Edit(at, width, "written", "before_consonant", voiced)
    if right == "#":
        return _Edit(at, width, "written", "word_end", voiced)
    if right == "V":
        return _Edit(at, width, "open", "after_consonant", voiced)
    return _Edit(at, width, "open", "between_consonants", voiced)


def _possible(latin: str, edit: _Edit) -> bool:
    """Whether the result can be Persian at the *ˈ*.

    No two vowels side by side next to it, and the consonants around it no
    more than a syllable allows: one before a word's first vowel, two after
    its last, three between two vowels.
    """
    if edit.outcome == "glide" or edit.why in ("glide", "seat"):
        return True
    if edit.at == 0:
        return False
    out = latin[: edit.at] + MARK + latin[edit.at + edit.width :]
    at = edit.at
    if at >= 2 and out[at - 1] in _VOWELS and out[at - 2] in _VOWELS:
        return False
    if at + 2 < len(out) and out[at + 1] in _VOWELS and out[at + 2] in _VOWELS:
        return False
    low = at
    while low > 0 and out[low - 1] not in _VOWELS:
        low -= 1
    high = at + 1
    while high < len(out) and out[high] not in _VOWELS:
        high += 1
    limit = 1 if low == 0 else 2 if high == len(out) else 3
    return high - low <= limit


#: Which reason an open place gives when its lining-ups disagree.
_FIRST_WHY = (
    "part_start",
    "glide",
    "seat",
    "after_consonant",
    "between_consonants",
    "two_places",
    "no_place",
)


def _persian_i(word: str, starts: frozenset[int], i: int) -> bool:
    """Whether the ئ at ``i`` begins a final ئی, of the word or of a part."""
    end = i + 2
    return word[i:end] == "ئی" and (end == len(word) or end in starts)


def place(written: str, reading: str) -> tuple[str, list[Place]]:
    """The reading with rule 3 applied, and what was done at each ع and ء.

    ``written`` is the word as the text spells it (its hamzas, half-spaces
    and vowel signs as they stand); ``reading`` its Latin, from the bank or
    the guess. A place left open leaves the reading unchanged there.
    """
    shape = letters(written)
    word, starts = shape.letters, shape.starts
    targets = [i for i, ch in enumerate(word) if ch in GLOTTAL and i > 0]
    if not targets or not reading:
        return reading, []
    latin = _plain(reading)
    if any(ch not in _TABLE for ch in word) or len(latin) != len(reading):
        return reading, [Place(word[i], i, "open", "no_place") for i in targets]
    ways = _ways(word, latin)
    places: list[Place] = []
    edits: list[_Edit] = []
    for i in targets:
        letter = word[i]
        if i in starts or (i - 2 in starts and word[i - 2 : i] == "ال"):
            # The start of a compound's part, or of a noun after the Arabic
            # article: a word's start, where rule 3 writes nothing, or not?
            places.append(Place(letter, i, "open", "part_start"))
            continue
        final_after_a = letter == "ء" and i == len(word) - 1 and word[i - 1] == "ا"
        if final_after_a and latin.endswith("ā"):
            # The hamza Persian no longer says (Emzā, Enšā, Estesnā).
            places.append(Place(letter, i, "dropped", "word_end"))
            continue
        last = i + 1 in starts or i + 1 == len(word)
        sign = shape.signs.get(i, "")
        found: set[_Edit] = set()
        for way in ways:
            nxt = way[i + 1][1] if i + 1 < len(way) else ""
            doubled = len(nxt) == 2 and nxt[0] == nxt[1] and nxt[0] not in _VOWELS
            options = _decide(
                latin, letter, way[i], last=last, doubled_next=doubled, sign=sign
            )
            edit = next((e for e in options if _possible(latin, e)), None)
            if edit is not None:
                found.add(edit)
        if letter == "ع" and any(e.voiced for e in found):
            # karbon's engine writes one vowel for ع: read it so where it fits.
            found = {e for e in found if e.voiced}
        placed = {(e.at, e.width) for e in found if e.outcome in ("written", "already")}
        opened = {e.why for e in found if e.outcome == "open"}
        if not found:
            places.append(Place(letter, i, "open", "no_place"))
        elif opened or len(placed) > 1:
            whys = opened | ({"two_places"} if placed else set())
            places.append(
                Place(letter, i, "open", next(w for w in _FIRST_WHY if w in whys))
            )
        else:
            edit = min(found, key=lambda e: (e.outcome, e.why))
            if edit.outcome == "written" and _persian_i(word, starts, i):
                # A final ئی read without its y (خطائی *xatāi*): Persian's -i
                # after a vowel, rule 2's y, or an Arabic hamza?
                places.append(Place(letter, i, "open", "glide"))
                continue
            places.append(Place(letter, i, edit.outcome, edit.why))
            if edit.outcome == "written":
                edits.append(edit)
    out = reading
    for edit in sorted(edits, key=lambda e: -e.at):
        out = out[: edit.at] + MARK + out[edit.at + edit.width :]
    return out, places
