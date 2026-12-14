"""Behnevis as written: the book's writing rules on a line's readings.

The transcriber (:mod:`.transcribe`) reads one Latin word per Persian word.
The linguist's book «Behnevisié Fārsi» (version 1 of 2026-12-03) also says
how the words are written: «را» joins the word before it (rule 10), «به»
joins a pronoun but not a noun (rule 11), a verb's prefix joins the verb
(rule 4), a sentence starts with a capital (rule 3b; in classical verse only
after a full stop, rule 24), and more. This module applies those rules to a
line of readings, from the lists in ``rules/behnevis_writing.yaml``.

Only what the words and their order show is applied. Where a rule needs to
know more — whether «این» stands for a noun or goes with one, whether a
final ی is the indefinite *-í* — the word gets an **open** note with the
rule's number, so a person decides; a rule applied gets a note too. The
numbers are version 1's, fixed as keys; the second rule numbered 3 is «3b».
«نسخه ۲» of 2026-12-10 renumbered the rules: :func:`shown` gives the number
the book now writes (3b is 4, 4–18 are 5–19), which is what a reader sees.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Callable, Collection, Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from murfulu.behnevis import ezafe, glottal, verbs

RULES = Path(__file__).resolve().parents[3] / "rules" / "behnevis_writing.yaml"
#: What each writing rule feeds, and the number the current book writes it as.
AREAS = RULES.parent / "behnevis_areas.yaml"

#: Persian punctuation as Behnevis writes it.
_PUNCTUATION = str.maketrans({"،": ",", "؛": ";", "؟": "?", "٪": "%"})
#: Punctuation that ends a sentence.
_FULL_STOP = (".", "!", "?", "؟")
#: The kasra written for the ezafe, and the hamza over a final ه (خانهٔ).
_EZAFE_MARKS = ("\u0650", "\u0654", "\u06c0")
_ZWNJ = "\u200c"
#: Rule 17 after a vowel: the ezafe is spoken with the glide y (rule 2), and
#: Persian writes it (خانهٔ, خانه‌ی, سبوی): *Xāneyé*, *Sabuyé*. «نسخه ۲» of
#: 2026-12-10 settles it in the rule's own examples: y after -e and -ā
#: (*Gofteyé*, *Xāneyé*, *Yārāyé*), none after -i (*Yārié u*). Before, -i took
#: the y too (our proposal in question L62, 2026-12-03).
_GLIDE_BEFORE_EZAFE = ("ā", "a", "e", "o", "u")


def plain(latin: str) -> str:
    """A reading compared as the lists are: lower case, no stress accent."""
    text = unicodedata.normalize("NFD", latin.lower()).replace("́", "")
    return unicodedata.normalize("NFC", text).replace("é", "e")


@dataclass(frozen=True)
class Note:
    """A writing rule at one word: applied (``done``) or left to a person."""

    rule: str
    what: str
    done: bool

    def as_dict(self) -> dict[str, Any]:
        """The shape the API gives.

        ``rule`` is the fixed key, ``shown`` the number the current book writes
        it as (:func:`shown`).
        """
        return {
            "rule": self.rule,
            "shown": shown(self.rule),
            "what": self.what,
            "done": self.done,
        }


@lru_cache(maxsize=1)
def _areas() -> dict[str, dict[str, Any]]:
    raw = yaml.safe_load(AREAS.read_text(encoding="utf-8"))
    return {str(key): dict(entry) for key, entry in raw["writing_rules"].items()}


def _written_as() -> dict[str, str]:
    return {
        key: str(entry["written_as"])
        for key, entry in _areas().items()
        if entry.get("written_as") is not None
    }


def moved(rule: str) -> str | None:
    """The chapter a rule's content moved into, or None.

    «نسخه ۲» no longer numbers rules 19 and 24: they are ``punctuation`` now.
    """
    entry = _areas().get(rule) or {}
    return entry.get("moved_to") if entry.get("written_as") is None else None


def shown_de(rule: str) -> str:
    """A rule as the project lead's German reports name it.

    «Regel 4 (vorher 3b)», «Satzzeichen-Kapitel (vorher Regel 24)».
    """
    if moved(rule):
        return f"Satzzeichen-Kapitel (vorher Regel {rule})"
    now = shown(rule)
    return f"Regel {now}" + (f" (vorher {rule})" if now != rule else "")


def shown(rule: str) -> str:
    """A writing rule's fixed key as the current book numbers it: «3b» → «4».

    A key the book no longer numbers (a rule moved into a chapter's text) is
    given back as it is.
    """
    return _written_as().get(rule, rule)


@dataclass
class Piece:
    """One part of a line as written: a word, or what stands between words."""

    fa: str
    #: The transcriber's reading; None for punctuation, a number, a Latin name.
    latin: str | None
    #: How it stands in the written line; empty when joined into a neighbour.
    written: str
    #: Punctuation written straight after it, in Latin.
    after: str = ""
    #: The spelling the bank is keyed by; None for what is not a counted word.
    spelling: str | None = None
    notes: list[Note] = field(default_factory=list)
    #: The pieces joined into this one, so the screen knows every word a
    #: written form holds (2026-12-04).
    joined: list[Piece] = field(default_factory=list, compare=False, repr=False)

    @property
    def open(self) -> list[Note]:
        """The notes a person still has to decide."""
        return [note for note in self.notes if not note.done]


#: The lists of ``ezafe_sentence`` written in Latin; the rest are spellings.
_LATIN_LISTS = frozenset({"pronouns", "demonstratives", "prepositions"})


@dataclass(frozen=True)
class Rules:
    """The lists of ``rules/behnevis_writing.yaml``."""

    ra: str
    perfect_ast: str
    markers: dict[str, str]
    pronouns_always: frozenset[str]
    pronouns_alone: frozenset[str]
    verb_prefixes: dict[str, str]
    verb_particles: dict[str, str]
    endings: dict[str, dict[str, Any]]
    prepositions: dict[str, str]
    prepositions_ambiguous: frozenset[str]
    stressed_i: dict[str, str]
    #: Rule 23's list: compared form → as the list writes it.
    conjunctions: dict[str, str]
    notes: dict[str, dict[str, str]]
    relative: frozenset[str] = frozenset()
    ezafe_before: frozenset[str] = frozenset()
    indefinite_before: frozenset[str] = frozenset()
    #: «هیچ», after which a noun's ی is the indefinite (:func:`_after_any`).
    indefinite_any: frozenset[str] = frozenset()
    #: Names whose ی makes a word of its own (آلمانی): not after «هیچ» either.
    indefinite_any_not_from: frozenset[str] = frozenset()
    numerals: frozenset[str] = frozenset()
    #: Where the unmarked ezafe is written (:mod:`.ezafe`): "off", "prose"
    #: or "all".
    unmarked_ezafe: str = "off"
    #: Rule 21's compound adverbs with a noun, written apart, which rule 23's
    #: list also holds as conjunctions: compared form.
    apart_phrases: frozenset[str] = frozenset()
    #: The lists of the unmarked ezafe's sentence rules (:class:`.ezafe.Sentence`).
    ezafe_sentence: dict[str, frozenset[str]] = field(default_factory=dict)
    #: Rule 7's verbal noun: the light verbs' infinitives and the modals
    #: (spellings), :func:`_verbal_nouns`.
    light_infinitives: frozenset[str] = frozenset()
    modals: frozenset[str] = frozenset()
    clause_starts: frozenset[str] = frozenset()
    #: Rule 3b for a word the bank lacks: the Latin words after which it is a
    #: noun (with ``ezafe_sentence``'s prepositions), :func:`_guessed_nouns`.
    noun_after: frozenset[str] = frozenset()
    #: Rule 11 before a pronoun with the copula (*azust*): the markers joined.
    markers_before_copula: frozenset[str] = frozenset()
    #: Rule 17's plural «های»: the spellings before which its ی is no ezafe.
    plural_ezafe_not_before: frozenset[str] = frozenset()
    #: And those no plural follows: «یک قطرهای» is قطره‌ای, "a drop".
    plural_ezafe_not_after: frozenset[str] = frozenset()
    #: Rule 17's «از آنِ من است»: its lists (:func:`_possessive`).
    possessive_an: dict[str, frozenset[str]] = field(default_factory=dict)
    #: Rule 23's conjunctions joined only with nothing after them, and the
    #: words that start a clause before them.
    conjunctions_closed: frozenset[str] = frozenset()
    conjunctions_closed_after: frozenset[str] = frozenset()

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> Rules:
        """Read the YAML's shape."""
        return cls(
            ra=raw["ra"],
            perfect_ast=raw.get("perfect_ast", "است"),
            markers=dict(raw["markers"]),
            pronouns_always=frozenset(plain(p) for p in raw["pronouns_always"]),
            pronouns_alone=frozenset(plain(p) for p in raw["pronouns_alone"]),
            verb_prefixes=dict(raw["verb_prefixes"]),
            verb_particles=dict(raw["verb_particles"]),
            endings=dict(raw["endings"]),
            # The preposition without its é → as the rule writes it.
            prepositions={plain(p)[:-1]: p for p in raw["prepositions"]},
            prepositions_ambiguous=frozenset(
                plain(p)[:-1] for p in raw["prepositions_ambiguous"]
            ),
            stressed_i={plain(w): w for w in raw["stressed_i"]},
            conjunctions={plain(c): c for c in raw["conjunctions"]},
            notes=dict(raw["notes"]),
            relative=frozenset(raw["indefinite_cues"]["relative"]),
            indefinite_before=frozenset(raw["indefinite_cues"]["before"]),
            indefinite_any=frozenset(raw["indefinite_cues"].get("any", ())),
            indefinite_any_not_from=frozenset(
                raw["indefinite_cues"].get("any_not_from", ())
            ),
            numerals=frozenset(raw["indefinite_cues"]["numerals"]),
            ezafe_before=frozenset(plain(p) for p in raw.get("ezafe_before", ())),
            unmarked_ezafe=str(raw.get("unmarked_ezafe", "off")),
            apart_phrases=frozenset(plain(p) for p in raw.get("apart_phrases", ())),
            ezafe_sentence={
                name: frozenset(
                    plain(one) if name in _LATIN_LISTS else one for one in values
                )
                for name, values in (raw.get("ezafe_sentence") or {}).items()
            },
            light_infinitives=frozenset(
                (raw.get("verbal_noun") or {}).get("light", ())
            ),
            modals=frozenset((raw.get("verbal_noun") or {}).get("modals", ())),
            clause_starts=frozenset(
                (raw.get("verbal_noun") or {}).get("clause_starts", ())
            ),
            noun_after=frozenset(
                plain(word) for word in (raw.get("guessed_noun") or {}).get("after", ())
            ),
            markers_before_copula=frozenset(raw.get("markers_before_copula", ())),
            plural_ezafe_not_before=frozenset(raw.get("plural_ezafe_not_before", ())),
            plural_ezafe_not_after=frozenset(raw.get("plural_ezafe_not_after", ())),
            possessive_an={
                name: frozenset(words)
                for name, words in raw.get("possessive_an", {}).items()
            },
            conjunctions_closed=frozenset(raw.get("conjunctions_closed", ())),
            conjunctions_closed_after=frozenset(
                raw.get("conjunctions_closed_after", ())
            ),
        )


@lru_cache(maxsize=1)
def load(path: Path = RULES) -> Rules:
    """The rules file, read once."""
    return Rules.from_dict(yaml.safe_load(path.read_text(encoding="utf-8")))


def _joinable(pieces: list[Piece], i: int) -> bool:
    """Piece ``i`` and the next counted word stand together, no punctuation between."""
    return (
        i + 1 < len(pieces)
        and pieces[i].latin is not None
        and pieces[i + 1].latin is not None
        and not pieces[i].after
        and bool(pieces[i].written)
        and bool(pieces[i + 1].written)
    )


def _complement(pieces: Sequence[Piece], i: int, verb: Callable[[str], bool]) -> bool:
    """Whether word ``i`` stands where a preposition and its complement stand.

    Not after a determiner (هر، این، آن …), which a noun follows, and not
    before a finite verb, which no preposition takes.
    """
    before = pieces[i - 1].spelling if i else None
    after = pieces[i + 1].spelling if i + 1 < len(pieces) else None
    if before is not None and before in verbs.load().determiners:
        return False
    return not (after is not None and verb(after))


def _note(piece: Piece, rule: str, what: str, done: bool) -> None:
    piece.notes.append(Note(rule, what, done))


def _into(piece: Piece, into: Piece) -> None:
    """``piece`` is now written as part of ``into``, and its notes go there."""
    into.notes[:0] = piece.notes
    into.joined.extend([piece, *piece.joined])
    piece.written, piece.after, piece.notes, piece.joined = "", "", [], []


#: A word split in two (:mod:`.joined`): the rest's piece, the piece split
#: off, whether that one stands before the rest, and the word as written.
_Halves = tuple[Piece, Piece, bool, str]


def write(
    words: Sequence[tuple[Any, ...]],
    *,
    verse: bool = False,
    start: bool = True,
    known: Callable[[str], bool] = lambda spelling: False,
    verb: Callable[[str], bool] = lambda spelling: False,
    rules: Rules | None = None,
    classes: ezafe.Classes = lambda fa, latin: (),
    participle: Callable[[str], bool] = lambda spelling: False,
    classless: Callable[[str], bool] = lambda spelling: False,
    oftener: Callable[[str, str], bool] = lambda word, than: False,
) -> list[Piece]:
    """A line of readings as Behnevis writes it.

    ``words`` are the line's parts in order: (as written, punctuation after
    it, the spelling key or None, the transcriber's reading or None), and,
    for an old joined spelling (:mod:`.joined`), a fifth: the split, as
    :func:`.serve.annotate` gives it (``part``, ``fa``, ``spelling``,
    ``latin``). Such a word is written by the rules as two words, «be» and
    the rest or the rest and «ast», and comes back as one piece, so the
    pieces stand one for one with ``words``.
    ``verse`` follows rule 24 for capitals, prose rule 3b; ``start`` says the
    line begins a text (verse) or a paragraph (prose). ``known`` says whether
    the bank holds a spelling, ``verb`` whether the stems build a finite verb
    form of it (both for rule 18), ``classes`` the bank's word classes of a
    word's reading (for the unmarked ezafe, :mod:`.ezafe`), ``participle``
    whether they build a past participle of it (rule 8's *rafteast*),
    ``classless`` whether a spelling has no class to tell from: no bank
    reading, no function word, no verb form (rule 11's «این» before it),
    ``oftener`` whether the corpus writes one spelling oftener than another
    (rule 18 after «هیچ»).
    """
    rules = rules or load()
    pieces: list[Piece] = []
    pieces_in: list[Piece] | None = None
    halves: list[_Halves] = []
    for fa, after, spelling, latin, *more in words:
        after = after.translate(_PUNCTUATION).replace(_ZWNJ, "")
        cut = more[0] if more else None
        if not cut or latin is None:
            pieces.append(
                Piece(fa, latin, latin if latin is not None else fa, after, spelling)
            )
            continue
        rest = Piece(cut["fa"], cut["latin"], cut["latin"], after, cut["spelling"])
        before = cut["part"] == "be"
        split_fa = "به" if before else "است"
        other = Piece(split_fa, cut["part"], cut["part"], "", split_fa)
        if before:
            pieces += [other, rest]
        else:
            rest.after, other.after = "", after
            pieces += [rest, other]
        halves.append((rest, other, before, fa))
    for piece in pieces:
        if piece.spelling is not None and piece.latin is None:
            piece.latin, piece.written = "", piece.fa
            _note(piece, "", "no_reading", False)
    _guessed_nouns(pieces, rules, halves, known, verb, participle, classless)
    if not verse:
        made = _verbal_nouns(pieces, rules, classes, classless, verb)
        if made:
            # The rules below read the verbal noun as the one word it now is:
            # its first part is no longer a word between its neighbours
            # (barāyé Komakkardan), and it is a noun (Komakkardané modāvem).
            # Each has its reading, the joined one; the condition says so to
            # the type checker and leaves none out.
            folded = {id(part) for part, _ in made}
            nouns = {(inf.fa, inf.latin) for _, inf in made if inf.latin is not None}
            pieces_in = pieces
            pieces = [piece for piece in pieces if id(piece) not in folded]
            classes = _as_noun(classes, nouns)
    lists = rules.ezafe_sentence
    sentence = (
        ezafe.Sentence(
            classless=classless,
            participle=participle,
            pronouns=lists.get("pronouns", frozenset()),
            persons=rules.ezafe_before,
            verb_prefixes=frozenset(rules.verb_prefixes),
            demonstratives=lists.get("demonstratives", frozenset()),
            prepositions=lists.get("prepositions", frozenset()),
            linking=frozenset(rules.prepositions),
            copulas=lists.get("copulas", frozenset()),
            quantifiers=lists.get("quantifiers", frozenset()),
            names=lists.get("names", frozenset()),
        )
        if lists
        else None
    )
    for i, piece in enumerate(pieces):
        if piece.latin:
            _word_rules(
                pieces,
                i,
                rules,
                known,
                verb,
                verse=verse,
                classes=classes,
                sentence=sentence,
                oftener=oftener,
            )
    _conjunctions(pieces, rules)
    for i in range(len(pieces)):
        _joins(pieces, i, rules, participle, classless)
    _capitals(pieces, verse=verse, start=start)
    return _fold(pieces_in if pieces_in is not None else pieces, halves)


def _guessed_nouns(
    pieces: list[Piece],
    rules: Rules,
    halves: list[_Halves],
    known: Callable[[str], bool],
    verb: Callable[[str], bool],
    participle: Callable[[str], bool],
    classless: Callable[[str], bool],
) -> None:
    """Rule 3b for a word the bank lacks: a noun's capital where its place shows one.

    The bank's reading carries a noun's capital; a word it lacks has a guessed
    reading and no class, so it was written small (*az elm*, *in jowhar*).
    Straight after a simple preposition or a determiner (*az Elm*, *in
    Jowhar*, *har Harfi*) or straight before «را» (*Xodārā*) it is a noun,
    unless a copula, finite verb or participle follows, where it may be the
    predicate (*az ān behtar ast*); never a comparative (*behtar*) or an
    ordinal before its noun (*be avvalin Šahr*). Measured on
    the Daneshnameh comparison, the gold check and the Golestan preface
    (FINDINGS 2026-12-12). Unconfirmed: the place is our analysis, not the
    book's.
    """
    if not rules.noun_after:
        return
    after = rules.noun_after | rules.ezafe_sentence.get("prepositions", frozenset())
    copulas = rules.ezafe_sentence.get("copulas", frozenset())
    split = {id(one) for rest, other, _, _ in halves for one in (rest, other)}
    for i, piece in enumerate(pieces):
        word, latin = piece.spelling or "", piece.latin or ""
        if not word or not latin or latin != latin.lower() or id(piece) in split:
            continue
        if not classless(word) or participle(word):
            continue
        if _comparative(word, known):
            continue
        before = pieces[i - 1] if i else None
        following = pieces[i + 1] if i + 1 < len(pieces) and not piece.after else None
        placed = (
            before is not None
            and not before.after
            and plain(before.latin or "") in after
        ) or (following is not None and following.spelling == rules.ra)
        if not placed:
            continue
        if following is not None:
            spelling = following.spelling or ""
            if (
                spelling in copulas
                # A pronoun with the copula is no verb here: dar Qaid inam.
                or (verb(spelling) and not verbs.load().with_copula(spelling))
                or participle(spelling)
                or spelling in rules.verb_prefixes  # in qermez mi šavad
            ):
                continue
            # -in before a noun is an ordinal's place (be avvalin Šahr): only
            # ordinals and superlatives stand before their noun.
            if plain(latin).endswith("in") and (
                (following.latin or "")[:1].isupper() or classless(spelling)
            ):
                continue
        piece.latin = latin[:1].upper() + latin[1:]
        piece.written = piece.written[:1].upper() + piece.written[1:]
        _note(piece, "3b", "guessed_noun", True)


def _comparative(spelling: str, known: Callable[[str], bool]) -> bool:
    """Whether a spelling is a comparative or superlative of a word the bank holds.

    بهتر and بیشترین are; دختر and دفتر are not, their تر is their own.
    """
    for ending in ("ترین", "تر"):
        stem = spelling.removesuffix(ending).rstrip(_ZWNJ)
        if stem != spelling and stem and known(stem):
            return True
    return False


def _guessed(piece: Piece) -> bool:
    """Whether rule 3b gave the piece its capital.

    Its ezafe before a pronoun is then the sentence rule's (:mod:`.ezafe`),
    which knows a guessed word's -i or -in (*az Moddati vey*) and a verb after
    the pronoun (*in Bār u āmad*).
    """
    return any(note.what == "guessed_noun" for note in piece.notes)


def _verbal_nouns(
    pieces: list[Piece],
    rules: Rules,
    classes: ezafe.Classes,
    classless: Callable[[str], bool],
    verb: Callable[[str], bool],
) -> list[tuple[Piece, Piece]]:
    """Rule 7: a compound verb's infinitive used as a noun, as one word.

    A light verb's long infinitive (کردن, بودن, شدن …) with a content word
    straight before it is the verbal noun (*Joftbudan va Tāqbudan*), written
    as one word with a capital; it then takes the ezafe as any noun does
    (*Tavahhomkardané išān*). Not after a modal up to three words back, any
    form of its stem (توانم, نشاید, می‌باید), where the infinitive is the
    verb's own (*našāyad hadd kardan*, *tavānam tasnif kardan*, *tavān u rā
    hadd kardan*), and not after a preposition, whose complement the word is (*be
    Feˈl budan*). Prose only: verse keeps its infinitives as written. Gives
    each pair joined, the word folded in first.
    """
    made: list[tuple[Piece, Piece]] = []
    if not rules.light_infinitives:
        return made
    prepositions = rules.ezafe_sentence.get("prepositions", frozenset())
    for j in range(1, len(pieces)):
        inf, part = pieces[j], pieces[j - 1]
        word = part.spelling or ""
        if (inf.spelling or "") not in rules.light_infinitives:
            continue
        if not part.latin or not inf.latin or part.after or not part.written:
            continue
        if any(one.spelling is not None and one.latin is None for one in (part, inf)):
            continue
        if verb(word) or word in rules.numerals or word in rules.light_infinitives:
            continue
        if word == rules.ra or word in rules.endings:  # xub tar budan
            continue
        if part.fa.rstrip(_ZWNJ).endswith(_EZAFE_MARKS):  # Lezzaté budan
            continue
        if not (
            part.latin[:1].isupper()
            or ezafe.content(classes(part.fa, part.latin))
            or classless(word)
        ):
            continue
        # Back to the clause's start: a comma or full stop, «که», «و» or «تا»
        # ends the modal's reach (bāyad raft, Haddkardan …; šāyad Bud budan va
        # Harāyengibudan, where šāyad is the noun "the possible"); a modal
        # with the ezafe is the noun (Tavāné Komakkardan).
        back: list[Piece] = []
        for k in range(j - 2, -1, -1):
            one = pieces[k]
            if (
                one.after
                or (one.spelling or "") in rules.clause_starts
                or not any(letter.isalpha() for letter in one.fa)
            ):
                break
            back.insert(0, one)
        if any(
            _modal(one.spelling or "", rules.modals)
            and not one.fa.rstrip(_ZWNJ).endswith(_EZAFE_MARKS)
            for one in back
        ):
            continue
        # After a preposition the word is its complement: be Feˈl budan, "being
        # in act" (the Daneshnameh's lists; it also keeps az Komak kardan apart).
        if back and plain(back[-1].latin or "") in prepositions:
            continue
        # An adjective after a noun belongs to it, marked or not: Kāré xub
        # kardan, "doing good work".
        if back and ezafe.adjective(classes, part):
            head = back[-1]
            if (
                head.fa.rstrip(_ZWNJ).endswith(_EZAFE_MARKS)
                or (head.latin or "")[:1].isupper()
                or ezafe.content(classes(head.fa, head.latin or ""))
            ):
                continue
        # Rule 3 reads the ˈ from the word's own letters (جمع *jamˈ*), so
        # before the word loses them to the join.
        _glottal(part)
        joined = part.written[:1].upper() + part.written[1:] + inf.latin
        inf.latin = inf.written = joined
        _into(part, inf)
        part.latin = ""
        _note(inf, "7", "verbal_noun", True)
        made.append((part, inf))
    return made


def _as_noun(classes: ezafe.Classes, nouns: set[tuple[str, str]]) -> ezafe.Classes:
    """``classes``, with each verbal noun made here a کارنام: the bank has none."""

    def found(fa: str, latin: str) -> Collection[str]:
        return ("کارنام",) if (fa, latin) in nouns else classes(fa, latin)

    return found


#: What a modal may carry: a prefix before its stem, a personal ending after.
_MODAL_PREFIXES = ("نمی", "می", "ن", "ب", "")
_MODAL_ENDINGS = ("ند", "یم", "ید", "م", "ی", "د", "")


def _modal(spelling: str, stems: frozenset[str]) -> bool:
    """Whether a spelling is a form of a modal: توانم, نتوان, می‌باید, شاید."""
    word = spelling.replace(_ZWNJ, "")
    for prefix in _MODAL_PREFIXES:
        if not word.startswith(prefix):
            continue
        rest = word[len(prefix) :]
        for ending in _MODAL_ENDINGS:
            if rest.endswith(ending) and rest[: len(rest) - len(ending)] in stems:
                return True
    return False


def _fold(pieces: list[Piece], halves: list[_Halves]) -> list[Piece]:
    """Each split word back as one piece: «be Feˈl», «ān ast», «beišān».

    The piece split off is written as the rules left it: on its own (*be*
    before a noun, *ast* the copula), or joined into the rest already (rule
    11's *beišān*). Its notes go to the rest, which stands for the whole word.
    """
    if not halves:
        return pieces
    gone = {id(other) for _, other, _, _ in halves}
    for rest, other, before, fa in halves:
        for piece in pieces:
            # By identity: a «به» of the text equals the split-off one.
            piece.joined[:] = [one for one in piece.joined if one is not other]
        if other.written and rest.written:
            words = (
                [other.written, rest.written]
                if before
                else [rest.written, other.written]
            )
            rest.written = " ".join(words)
            rest.after = rest.after if before else other.after
        elif other.written:
            # The rest went into its neighbour: the split-off word stays.
            rest.written, rest.after = other.written, other.after
        rest.notes[:0] = [note for note in other.notes if note not in rest.notes]
        rest.joined.extend(one for one in other.joined if one is not rest)
        rest.fa = fa
    return [piece for piece in pieces if id(piece) not in gone]


def _word_rules(
    pieces: list[Piece],
    i: int,
    rules: Rules,
    known: Callable[[str], bool],
    verb: Callable[[str], bool] = lambda spelling: False,
    *,
    verse: bool = False,
    classes: ezafe.Classes = lambda fa, latin: (),
    sentence: ezafe.Sentence | None = None,
    oftener: Callable[[str, str], bool] = lambda word, than: False,
) -> None:
    """Rules 3, 12, 13, 17 and 18: what one word's own form shows."""
    piece = pieces[i]
    latin = piece.latin or ""
    _glottal(piece)
    base = plain(latin)
    followed = i + 1 < len(pieces) and pieces[i + 1].latin and not piece.after
    bare = base[:-1] if base.endswith("e") and base not in rules.prepositions else base
    if bare in rules.prepositions and followed:  # rule 13
        if bare in rules.prepositions_ambiguous or (latin[:1].isupper() and verse):
            _note(piece, "13", "preposition_noun", False)
        elif latin[:1].isupper() and not _complement(pieces, i, verb):
            # After a determiner it is the noun («az in ruy»), and a finite
            # verb is no preposition's complement («pāyin āmad»).
            _note(piece, "13", "preposition_noun", False)
        elif latin[:1].isupper():
            # Prose: a word of the rule's own list, straight before another
            # word, is the preposition even where the bank holds only its noun
            # (روی *Ruy*, بالای *Bālāy*). Verse keeps it open: there روی is
            # as often the face (روی تو). Unconfirmed.
            piece.written = rules.prepositions[bare]
            _note(piece, "13", "preposition_prose", True)
        else:
            piece.written = rules.prepositions[bare]
            _note(piece, "13", "preposition", True)
    if base in rules.stressed_i:  # rule 18, the book's own list
        if latin[:1].isupper():
            _note(piece, "18", "stressed_noun", False)
        else:
            piece.written = rules.stressed_i[base]
            _note(piece, "18", "stressed", True)
    elif latin.endswith("i") and (piece.spelling or "").endswith("ی"):
        _indefinite(pieces, i, rules, known, verb, classes, oftener)
    fa = piece.fa.rstrip(_ZWNJ)
    if fa.endswith(_EZAFE_MARKS) and not piece.written.endswith("é"):  # rule 17
        vowel = piece.written[-1:] in _GLIDE_BEFORE_EZAFE
        piece.written += "yé" if vowel else "é"
        _note(piece, "17", "ezafe", True)
    elif _possessive(pieces, i, rules):
        # Belonging, not «از آن» "from that", which rule 11 joins: az āné man.
        piece.written += "é"
        _note(piece, "17", "ezafe_possessive", True)
    elif _plural_ezafe(pieces, i, rules, known, verb, classes):
        # The ی of «های» is the ezafe: Delhāy, Delhāi → Delhāyé.
        piece.written = piece.written[:-1] + "yé"
        _note(piece, "17", "ezafe_plural", True)
    elif (
        (
            latin[:1].isupper()
            or (rules.unmarked_ezafe != "off" and ezafe.adjective(classes, piece))
        )
        and followed
        and not piece.written.endswith("é")
        and plain(pieces[i + 1].latin or "") in rules.ezafe_before
        and not _object(pieces, i + 1, rules)
        and not _guessed(piece)
    ):
        # Rule 17 unwritten: a noun, or an adjective by the bank's classes
        # (delnegarāné to), straight before a personal pronoun.
        vowel = piece.written[-1:] in _GLIDE_BEFORE_EZAFE
        piece.written += "yé" if vowel else "é"
        _note(piece, "17", "ezafe_pronoun", True)
    elif rules.unmarked_ezafe in ("all", "prose" if not verse else "") and (
        ezafe.unmarked(
            pieces,
            i,
            classes=classes,
            verb=verb,
            ra=rules.ra,
            numerals=rules.numerals,
            sentence=sentence,
        )
    ):
        # Rule 17 unwritten elsewhere: the phrase's classes show it.
        vowel = piece.written[-1:] in _GLIDE_BEFORE_EZAFE
        piece.written += "yé" if vowel else "é"
        _note(piece, "17", "ezafe_unmarked", True)


def _possessive(pieces: list[Piece], i: int, rules: Rules) -> bool:
    """Whether «آن» is that of «از آنِ من است», "is mine" (rule 17, the ezafe).

    After «از», before a personal pronoun with the copula, written on to it
    (از آن اوست) or after it (از آن من هستند); the lists are
    ``possessive_an``'s in the rules file.
    """
    lists = rules.possessive_an
    if not lists or pieces[i].spelling != "آن" or not _joinable(pieces, i) or i < 1:
        return False
    marker = pieces[i - 1]
    if marker.spelling not in lists["markers"] or not _joinable(pieces, i - 1):
        return False
    if i > 1 and not pieces[i - 2].after:
        before = pieces[i - 2].spelling or ""
        if before in lists["not_after"] or plain(pieces[i - 2].latin or "").endswith(
            "tar"
        ):
            return False
    for j in range(i - 2, max(i - 5, -1), -1):
        if pieces[j].after:
            break
        before = pieces[j].spelling or ""
        if any(
            before.removesuffix(ending) in lists["governing"]
            for ending in ("", "م", "ت", "ش", "مان", "تان", "شان")
        ):
            return False
    pronoun = pieces[i + 1]
    if plain(pronoun.latin or "") in rules.ezafe_before:
        after = pieces[i + 2] if i + 2 < len(pieces) and not pronoun.after else None
        return after is not None and after.spelling in lists["copulas"]
    return bool(pronoun.latin) and (
        pronoun.latin in verbs.load().with_copula(pronoun.spelling or "")
        and pronoun.latin.endswith("st")
    )


#: The plural's ending as written, and the two other letters Persian text has
#: for its ی (the Arabic ي and ى).
_PLURAL = "های"
_YEH = str.maketrans({"ي": "ی", "ى": "ی"})


def _plural_ezafe(
    pieces: list[Piece],
    i: int,
    rules: Rules,
    known: Callable[[str], bool],
    verb: Callable[[str], bool],
    classes: ezafe.Classes,
) -> bool:
    """Rule 17 for the plural «های» before another word: its ی is the ezafe.

    Written on or after a half-space (دلهای ما, دل‌های ما), before any word or
    number: *Dasturhāyé Vāžesāzi*. Not before punctuation, «را», a verb, or a
    spelling of ``plural_ezafe_not_before`` («که»: there the ی is rule 18's
    -í), nor after a word no plural follows («یک قطرهای»: قطره‌ای). Not where
    the bank holds the word whole, or without its ی and not without the ها:
    that of اژدهای is the word's own, that of جانهای the plural's. A spelling
    the stems also make a verb of counts as one only where it is read as one:
    not a noun (a capital), an adjective, a pronoun (خود *xod*) or a pronoun
    with the copula (اوست *ust*).
    """
    piece, following = pieces[i], pieces[i + 1] if i + 1 < len(pieces) else None
    letters = "".join(ch for ch in piece.fa if ch.isalpha() or ch == _ZWNJ)
    letters = letters.strip(_ZWNJ).translate(_YEH)
    spelling = piece.spelling or ""
    if not letters.endswith(_PLURAL) or letters.rstrip(_ZWNJ) == _PLURAL:
        return False
    if not piece.written.endswith(("āy", "āi")) or piece.after or following is None:
        return False
    if known(spelling):
        return False
    apart = letters.endswith(_ZWNJ + _PLURAL)  # دل‌های: the plural as written
    if not apart and known(spelling[:-1]) and not known(spelling[: -len(_PLURAL)]):
        return False
    before = pieces[i - 1] if i else None
    if before is not None and before.spelling in rules.plural_ezafe_not_after:
        return False
    if not any(ch.isalnum() for ch in following.fa):
        return False
    word, latin = following.spelling or "", following.latin or ""
    if word == rules.ra or word in rules.plural_ezafe_not_before:
        return False
    if word in rules.ezafe_sentence.get("copulas", frozenset()) or (
        rules.verb_prefixes.get(word) == latin and latin
    ):
        return False
    return not verb(word) or bool(
        latin[:1].isupper()
        or plain(latin) in rules.pronouns_always
        or latin in verbs.load().with_copula(word)
        or ezafe.content(classes(following.fa, latin))
    )


#: Rule 3's open places (:class:`.glottal.Place`) → the note's label.
_GLOTTAL_OPEN = {
    "after_consonant": "glottal_after_consonant",
    "between_consonants": "glottal_between_consonants",
    "part_start": "glottal_part_start",
    "glide": "glottal_glide",
    "seat": "glottal_seat",
}


def _glottal(piece: Piece) -> None:
    """Rule 3: ع and ء written ˈ where the spelling and reading place it.

    karbon's readings do not write ˈ; :mod:`.glottal` places it from the
    word as written and the reading's vowels (since 2026-12-04, unconfirmed:
    DECISIONS). Applied to the reading before any other rule adds to it.
    """
    if not piece.latin or not glottal.glottal_after_start(piece.fa):
        return
    written, places = glottal.place(piece.fa, piece.written)
    piece.written = written
    for place in places:
        if place.outcome == "written":
            _note(piece, "3", "glottal", True)
        elif place.outcome == "dropped":
            _note(piece, "3", "glottal_dropped", True)
        elif place.outcome == "glide":
            _note(piece, "2", "glide_yi", True)
        elif place.outcome == "open":
            what = _GLOTTAL_OPEN.get(place.why, "glottal_unclear")
            _note(piece, "3", what, False)


def _indefinite(
    pieces: list[Piece],
    i: int,
    rules: Rules,
    known: Callable[[str], bool],
    verb: Callable[[str], bool],
    classes: ezafe.Classes = lambda fa, latin: (),
    oftener: Callable[[str, str], bool] = lambda word, than: False,
) -> None:
    """Rule 18 for a word ending in -i: the indefinite or unity -í, or not.

    A noun (a capitalised reading) whose word the bank holds without the ی
    may carry the -í: its place decides where it shows one
    (:func:`_indefinite_place`), and the note stays open elsewhere. A word the
    bank does not hold has no class from it (کتابی, آقایی): there its place
    decides alone, unless the stems make it a verb (دانستی که, "you knew
    that"). A word the bank holds whole and not without the ی (Zendegi) is a
    word of its own.
    """
    piece = pieces[i]
    latin = piece.latin or ""
    spelling = piece.spelling or ""
    suffix = _noun_and_i(piece, known)
    if latin[:1].isupper():
        fits = suffix or not known(spelling)
    else:
        fits = not known(spelling) and not verb(spelling)
    if _plural_and_i(piece, known) and not _you_are(pieces, i):
        # Gunhāyí: rule 18 for «هایی», in any place.
        stem = piece.written[:-1].removesuffix("y")
        piece.written = stem + "yí"
        _note(piece, "18", "indefinite_plural", True)
    elif (fits and _indefinite_place(pieces, i, rules)) or _after_any(
        pieces, i, rules, known, verb, classes, oftener
    ):
        piece.written = piece.written[:-1] + "í"
        _note(piece, "18", "indefinite_place", True)
    elif suffix and latin[:1].isupper():
        _note(piece, "18", "indefinite", False)


def _noun_and_i(piece: Piece, known: Callable[[str], bool]) -> bool:
    """The spelling is a word the bank holds, with ی (or ای, یی) after it."""
    spelling = piece.spelling or ""
    if not spelling.endswith("ی"):
        return False
    bases = [spelling[:-1]]
    if spelling.endswith(("ای", "یی")):
        bases.append(spelling[:-2])
    return any(base and known(base) for base in bases)


def _you_are(pieces: list[Piece], i: int) -> bool:
    """Whether a final ی may be the copula: «تو با بچه‌هایی یا تنهایی؟».

    "Are you with the children or alone": the word closes its clause, with no
    verb after it, and the sentence has «تو» or asks (Persian leaves «تو» out).
    Rule 8 writes that ی *-i*.
    """
    last = bool(pieces[i].after) or i + 1 >= len(pieces)
    if not last and pieces[i + 1].spelling != "یا":
        return False
    ends = (mark for piece in pieces[i:] for mark in piece.after if mark in ".!?:;؟")
    if next(ends, "") in ("?", "؟"):
        return True
    for piece in reversed(pieces[:i]):
        if any(mark in piece.after for mark in ".!?:;"):
            return False
        if piece.spelling == "تو":
            return True
    return False


def _plural_and_i(piece: Piece, known: Callable[[str], bool]) -> bool:
    """The word is a plural and ی, «هایی» (or «هائی»): rule 18's -í, Gunhāyí.

    Written after a half-space, or on to a word the bank holds (چیزهایی). Not
    where the bank holds the word, or that of its ها: the ها of رهایی and
    تنهایی is the word's own, and their ی makes the noun (*Tanhāyi*).
    """
    if not plain(piece.written).endswith(("hāyi", "hāi")):
        return False
    letters = (piece.spelling or "").replace("ئ", "ی")
    word = letters.removesuffix(_PLURAL[:-1] + "یی")
    if word == letters or len(word) < 2:
        return False
    if known(piece.spelling or "") or known(letters):
        return False
    fa = "".join(ch for ch in piece.fa if ch.isalpha() or ch == _ZWNJ)
    if _ZWNJ in fa.strip(_ZWNJ)[-5:-4]:  # a half-space straight before هایی
        return True
    return known(word) and not known(word + _PLURAL[:-1])


def _after_any(
    pieces: list[Piece],
    i: int,
    rules: Rules,
    known: Callable[[str], bool],
    verb: Callable[[str], bool],
    classes: ezafe.Classes,
    oftener: Callable[[str, str], bool],
) -> bool:
    """Whether the ی of a word after «هیچ» is rule 18's -í: hič Pulí.

    Only with evidence that the ی is added to a noun. A word the bank holds
    whole may be one that ی makes (هیچ خویشاوندی, "no kinship"): left open; so
    is one made of a land's or a people's name (هیچ آلمانی). Of the others,
    either the bank has the word without the ی as a noun of the same sound,
    and neither that nor the same sound in small letters as an adjective or
    adverb (کمکی stays open); or the bank holds neither, and the corpus writes
    the word without the ی oftener than with it (``oftener``: مشکل beside
    مشکلی, where موسیقی has no موسیق beside it), and the stems build no verb
    of it.
    """
    piece, before = pieces[i], pieces[i - 1] if i else None
    spelling, latin = (piece.spelling or "").replace("ئ", "ی"), piece.latin or ""
    if before is None or before.after or before.spelling not in rules.indefinite_any:
        return False
    if known(piece.spelling or "") or known(spelling) or len(spelling) < 3:
        return False
    name = spelling[: -2 if spelling.endswith("ایی") else -1]
    if name in rules.indefinite_any_not_from:
        return False
    bases = [(spelling[:-1], latin[:-1])]
    if spelling.endswith("ای"):
        bases.append((spelling[:-2], latin[:-1]))
    elif spelling.endswith("یی"):
        bases.append((spelling[:-2], latin[:-2]))
    held = [(base, sound) for base, sound in bases if known(base)]
    if held:
        return any(
            sound[:1].isupper()
            and ezafe.content(classes(base, sound), ezafe.NOUN)
            and not ezafe.ADJECTIVE & set(classes(base, sound))
            and not classes(base, sound[:1].lower() + sound[1:])
            for base, sound in held
        )
    return (
        any(oftener(base, spelling) for base, _ in bases)
        and not verb(spelling)
        and not verb(spelling[:-1])
        and not (spelling.startswith("م") and verb(spelling[1:]))  # مداری
    )


_DIGITS = set("0123456789۰۱۲۳۴۵۶۷۸۹")


def _object(pieces: list[Piece], i: int, rules: Rules) -> bool:
    """Whether «را» follows word ``i``: then it may be the clause's object.

    «بو سهل زوزنی او را … سپرد»: the pronoun is the object, the noun before
    it the subject, and no ezafe joins them.
    """
    return (
        i + 1 < len(pieces)
        and not pieces[i].after
        and pieces[i + 1].spelling == rules.ra
    )


def _indefinite_place(pieces: list[Piece], i: int, rules: Rules) -> bool:
    """Whether the word's place shows its final -i is rule 18's -í.

    The relative «که» next (after «را»), «یک» before it, or a numeral right
    after it (``indefinite_cues`` in the rules file).
    """
    before = pieces[i - 1] if i else None
    if (
        before is not None
        and before.spelling in rules.indefinite_before
        and not before.after
    ):
        return True
    j = i + 1
    if j < len(pieces) and pieces[j].spelling == rules.ra:
        j += 1
    if j < len(pieces) and pieces[j].spelling in rules.relative:
        return True
    following = pieces[i + 1] if i + 1 < len(pieces) else None
    if following is None or pieces[i].after:
        return False
    return following.spelling in rules.numerals or bool(
        following.fa and set(following.fa) <= _DIGITS
    )


def _conjunctions(pieces: list[Piece], rules: Rules) -> None:
    """Rule 23: two to four words that make one fixed conjunction.

    And rule 11's pronouns that Persian writes as two words (هر چه, هیچ کس):
    the list writes them as one (harče, hičkas), and «نسخه ۲» joins a
    preposition to them as to any pronoun (beharče). Always, so the note is
    not left open.
    """
    i = 0
    while i < len(pieces):
        for size in (4, 3, 2):
            run = list(range(i, i + size))
            if run[-1] >= len(pieces) or not all(
                _joinable(pieces, j) for j in run[:-1]
            ):
                continue
            joined = "".join(plain(pieces[j].written) for j in run)
            closed = joined in rules.conjunctions_closed and _closed(pieces, run, rules)
            if closed or (
                joined in rules.conjunctions and joined not in rules.apart_phrases
            ):
                # As the list writes it: barāyeinke, not barāyé + inke.
                listed = rules.conjunctions.get(joined, joined)
                if pieces[i].written[:1].isupper():
                    listed = listed[:1].upper() + listed[1:]
                pieces[i].written = listed
                pieces[i].after = pieces[run[-1]].after
                for j in run[1:]:
                    _into(pieces[j], pieces[i])
                _note(pieces[i], "23", "conjunction", False)
                i = run[-1]
                break
            if size == 2 and joined in rules.pronouns_always:
                pieces[i].written += pieces[run[1]].written.lower()
                pieces[i].after = pieces[run[1]].after
                _into(pieces[run[1]], pieces[i])
                _note(pieces[i], "11", "pronoun_one", True)
                i = run[1]
                break
        i += 1


def _closed(pieces: list[Piece], run: list[int], rules: Rules) -> bool:
    """Whether a run of words is a clause's opening with nothing that follows it.

    «گذشته از این، بیمار هم بودم»: the clause starts there, and punctuation or
    the end comes after, so «این» goes with no noun. Nor with a relative clause
    («گذشته از این، که ناقص است»), where it is a pronoun of its own.
    """
    after = pieces[run[-1] + 1] if run[-1] + 1 < len(pieces) else None
    if after is not None and after.spelling in rules.relative:
        return False
    before = pieces[run[0] - 1] if run[0] else None
    return (
        before is None
        or bool(before.after)
        or before.spelling in rules.conjunctions_closed_after
    ) and (bool(pieces[run[-1]].after) or run[-1] + 1 >= len(pieces))


def _host(pieces: list[Piece], i: int) -> int | None:
    """The word before ``i`` that an ending joins: no punctuation between."""
    j = i - 1
    while j >= 0 and not pieces[j].written:
        j -= 1
    if j < 0 or pieces[j].latin is None or pieces[j].after:
        return None
    return j


def _joins(
    pieces: list[Piece],
    i: int,
    rules: Rules,
    participle: Callable[[str], bool] = lambda spelling: False,
    classless: Callable[[str], bool] = lambda spelling: False,
) -> None:
    """Rules 4, 8, 10, 11, 14 and 20: words Persian writes apart, joined."""
    piece = pieces[i]
    spelling = piece.spelling or ""
    if not piece.written or piece.latin is None:
        return
    if spelling == rules.perfect_ast and plain(piece.latin) == "ast":
        # Rule 8 (9 in «نسخه ۲»): «است» of the perfect is the third person's
        # ending and joins the participle, as the rule's own rafteast and
        # gofteast, and «نسخه ۲»'s rafteast, āmadeast, šodeast, ruyideast in
        # rules 23 and its punctuation chapter. The copula «است» stays apart
        # (Ketāb ruyé Miz ast). One example, «Nāme nevešte šode ast» in rule
        # 7's, writes it apart: his slip by rule over example (unconfirmed,
        # 2026-12-11).
        host = _host(pieces, i)
        if (
            host is not None
            and pieces[host].written.endswith("e")
            and participle(pieces[host].spelling or "")
        ):
            pieces[host].written += "ast"
            pieces[host].after = piece.after
            _into(piece, pieces[host])
            _note(pieces[host], "8", "perfect", True)
        return
    if spelling == "ای" and plain(piece.latin) == "ey" and _joinable(pieces, i):
        # Rule 12 (13 in «نسخه ۲»): the vocative «ای» is not joined to the
        # word after it (Ey Dust, ey Del), as «نسخه ۲» says in its wording.
        # From 2026-12-06 to 2026-12-10 it was joined (Eydust), after the
        # rule's wording of «نسخه ۱»; the note says it was looked at.
        _note(piece, "12", "vocative", True)
        return
    if spelling == rules.ra or spelling in rules.endings:  # rules 10, 8, 14, 20
        host = _host(pieces, i)
        if host is None:
            return
        if spelling == rules.ra:
            ending, rule, what, sure = "rā", "10", "ra", True
        else:
            if spelling == "تر" and pieces[host].written.endswith("hāyé"):
                return  # after an ezafe no -tar: «گلهای تر», fresh flowers
            entry = rules.endings[spelling]
            ending, rule, what = entry["latin"], str(entry["rule"]), "ending"
            sure = not entry.get("open")
        if ending[:1] == "é" and pieces[host].written[-1:] in _GLIDE_BEFORE_EZAFE:
            ending = "y" + ending  # rule 20 after a vowel: Xāneyémān
        pieces[host].written += ending
        pieces[host].after = piece.after
        _into(piece, pieces[host])
        _note(pieces[host], rule, what, True)
        if not sure:
            _note(pieces[host], rule, "ending_word", False)
        return
    if not _joinable(pieces, i):
        return
    nxt = pieces[i + 1]
    following = plain(nxt.written)
    if spelling in rules.verb_prefixes:  # rule 4
        if nxt.written[:1].isupper():
            _note(piece, "4", "prefix_mey", False)
            return
        # A particle may already stand before the prefix (bar + mi).
        latin = piece.latin or ""
        particle = piece.written[: len(piece.written) - len(latin)]
        nxt.written = particle + rules.verb_prefixes[spelling] + nxt.written
        _into(piece, nxt)
        _note(nxt, "4", "prefix", True)
        if spelling == "می" and plain(piece.latin) != "mi":
            _note(nxt, "4", "prefix_mey", False)
    elif spelling in rules.verb_particles and following.startswith(
        ("mi", "nemi", "hami")
    ):
        nxt.written = rules.verb_particles[spelling] + nxt.written
        _into(piece, nxt)
        _note(nxt, "4", "particle", False)
    elif spelling in rules.markers:  # rule 11
        if following in rules.pronouns_always or (
            spelling in rules.markers_before_copula
            and nxt.latin in verbs.load().with_copula(nxt.spelling or "")
        ):
            alone = True
        elif following in rules.pronouns_alone:
            after = pieces[i + 2] if i + 2 < len(pieces) else None
            # A noun's capital says it goes with one; no reading says nothing,
            # and neither does a word the bank has no class for: its small
            # letter is a guess's, not a class (از این علم, علم *alam* guessed;
            # 2026-12-11, the Daneshnameh sample).
            noun = (
                after is not None
                and not nxt.after
                and (
                    # A numeral after it: «az in do Elm», «az in ۲ Elm».
                    after.spelling in rules.numerals
                    or _digits(after.fa)
                    or (
                        after.latin is not None
                        and (
                            not after.latin
                            or after.written[:1].isupper()
                            or classless(after.spelling or "")
                        )
                    )
                )
            )
            alone = not noun
            _note(nxt, "11", "pronoun_alone", False)
        else:
            return
        if alone:
            nxt.written = rules.markers[spelling] + nxt.written
            _into(piece, nxt)
            _note(nxt, "11", "pronoun", True)


def _digits(fa: str) -> bool:
    """Whether a piece is a number in digits: ۲, ۲٫۵, ۱۲۰۰، (a mark after it)."""
    number = fa.strip().rstrip("،؛:.!?؟)»\"'")
    return (
        bool(number)
        and number[0].isdigit()
        and all(ch.isdigit() or ch in "٫٬.,/" for ch in number)
    )


def _capitals(pieces: list[Piece], *, verse: bool, start: bool) -> None:
    """Rule 3b (4 in «نسخه ۲»): a capital where a sentence starts.

    After «.», «?» and «!», in verse as in prose: «نسخه ۲» moved version 1's
    verse rule 24 into its punctuation chapter, which says verse starts a
    sentence "as in prose" and that a new line alone is no reason for a
    capital. ``verse`` is kept for the callers; it no longer changes the rule.
    """
    starts = start
    for piece in pieces:
        if piece.latin and piece.written:
            if starts and not piece.written[:1].isupper():
                piece.written = piece.written[:1].upper() + piece.written[1:]
                _note(piece, "3b", "capital", True)
            starts = False
        if piece.after.rstrip("»”\"'").endswith(_FULL_STOP) or (
            piece.latin is None and piece.written.strip().endswith(_FULL_STOP)
        ):
            starts = True


def text(pieces: Sequence[Piece]) -> str:
    """The line as one string."""
    out: list[str] = []
    for piece in pieces:
        if piece.written:
            out.append(piece.written + piece.after)
        elif piece.after and out:
            out[-1] += piece.after
    return " ".join(out)


def parts(pieces: Sequence[Piece], rules: Rules | None = None) -> list[dict[str, Any]]:
    """The written line piece by piece, for the reading screen to draw.

    One entry for each piece that stands in the line (a piece joined into a
    neighbour has none): the index of its word in the line (``word``), the
    indices of every word it holds, its own and those joined into it
    (``words``), how it is written (``text``), the punctuation after it
    (``after``), whether it is a Latin form (``latin``: false for
    punctuation, a number, or a word without a reading) and the Persian
    labels of the notes left open on it (``open``), so the screen can mark
    it as it marks an unsure reading — where a note is open, or where one of
    its words is read unsure (2026-12-04).
    """
    labels = (rules or load()).notes
    index = {id(piece): i for i, piece in enumerate(pieces)}
    out: list[dict[str, Any]] = []
    for i, piece in enumerate(pieces):
        if piece.written:
            out.append(
                {
                    "word": i,
                    "words": sorted([i, *(index[id(one)] for one in piece.joined)]),
                    "text": piece.written,
                    "after": piece.after,
                    "latin": bool(piece.latin),
                    "open": [
                        labels.get(note.what, {}).get("fa", note.what)
                        for note in piece.open
                    ],
                }
            )
        elif piece.after and out:
            out[-1]["after"] += piece.after
    return out


def annotate_line(
    line: dict[str, Any],
    latin_of: dict[int, str | None],
    *,
    verse: bool,
    start: bool,
    known: Callable[[str], bool],
    verb: Callable[[str], bool] = lambda spelling: False,
    classes: ezafe.Classes = lambda fa, latin: (),
    participle: Callable[[str], bool] = lambda spelling: False,
    classless: Callable[[str], bool] = lambda spelling: False,
    oftener: Callable[[str, str], bool] = lambda word, than: False,
) -> None:
    """Write a reading screen's line (:func:`.serve.annotate`) by the rules.

    ``latin_of`` maps each counted word's dict (by ``id``) to its reading.
    Sets the line's ``written`` and ``written_parts`` (:func:`parts`) and,
    on each word with an ``auto``, its ``written`` (empty where joined into a
    neighbour) and its ``rules``, each note with its Persian label (``fa``).
    """
    from murfulu.behnevis.transcribe import key  # transcribe imports nothing here

    every = line.get("words") or []
    pieces = write(
        [
            (
                w["fa"],
                w.get("after", ""),
                key(w["s"]) if w.get("s") else None,
                latin_of.get(id(w)),
                (w.get("auto") or {}).get("split"),
            )
            for w in every
        ],
        verse=verse,
        start=start,
        known=known,
        verb=verb,
        classes=classes,
        participle=participle,
        classless=classless,
        oftener=oftener,
    )
    labels = load().notes
    line["written"] = text(pieces)
    line["written_parts"] = parts(pieces)
    for word, piece in zip(every, pieces, strict=True):
        if "auto" in word:
            word["auto"]["written"] = piece.written
            if piece.notes:
                word["auto"]["rules"] = [
                    {**note.as_dict(), "fa": labels.get(note.what, {}).get("fa", "")}
                    for note in piece.notes
                ]
