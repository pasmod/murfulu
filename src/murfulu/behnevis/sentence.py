"""Sentence rules: where the sentence, not the counts, decides a word's reading.

The reading model chooses among the bank's readings by counting what the
marked corpus chose (:mod:`.choice`). That corpus is mostly classical verse,
and editions mark a word where its reading is the unusual one, so for a few
short, frequent spellings the counts favour a reading modern prose almost
never needs: «کی» came out as the noun *Ki* where the linguist's example
«دیروز با که و کی رفتی؟» needs *key* ("when"), «کم» as the verse contraction
*kem* ("that … me") where prose has *kam*, and «کند» as the adjective *kond*
("blunt") where nearly every text has the verb *konad*.

For such spellings the sentence itself says which reading it needs. The rules
in ``rules/sentence_readings.yaml`` name a spelling, the reading, and the
conditions over the sentence under which it holds — a question, the word
before, verse or prose, the word's place before a verb. They are general
statements about the sentence, never a list of the test sample's places, and
each is measured before it is kept (docs/FINDINGS.md 2026-12-13).

:class:`Rules` is asked by :meth:`.Transcriber.word` before the model counts.
A rule decides only a reading that is still a candidate: the word's own vowel
signs rule a reading out first, so «کِم» stays *kem* whatever the rule says,
and a person's decision (:mod:`.decided`) stands over a rule.

**Every rule here is this project's, unconfirmed by the linguist**
(FOR_THE_LINGUIST L74).
"""

from __future__ import annotations

import unicodedata
from collections.abc import Callable, Collection, Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

RULES = Path(__file__).resolve().parents[3] / "rules" / "sentence_readings.yaml"

#: What ends a sentence, as a text writes it after a word. A colon does not:
#: «کی به خانه رفتی: ظهر یا عصر؟» is one question.
_SENTENCE_END = frozenset(".!?؟;؛")
#: What makes the sentence a question.
_QUESTION = frozenset("?؟")
#: What ends a clause: a sentence's end, a comma or a colon.
_CLAUSE_END = _SENTENCE_END | frozenset(",،:")
#: The ezafe written on a word: a kasra or a hamza over its final ه, among
#: the marks it ends with (حسِّ writes the kasra before the shadda), or «ۀ».
_EZAFE_MARKS = frozenset("\u0650\u0654")
_EZAFE_LETTER = "\u06c0"
_ZWNJ = "\u200c"

#: The conditions a rule may name, each a test on a word's place.
CONDITIONS = frozenset(
    {
        "question",
        "verse",
        "prose",
        "clause_start",
        "before_verb",
        "before_copula",
        "after_ezafe",
        "after_preposition",
        "after_determiner",
    }
)


@dataclass(frozen=True)
class Place:
    """Where a word stands: its line's words and which one it is.

    ``keys`` are the line's words as the model keys them, ``written`` as the
    text writes them (with any vowel signs), ``after`` the punctuation written
    after each. ``verse`` is None for a text of unknown kind.
    """

    keys: tuple[str, ...]
    written: tuple[str, ...]
    after: tuple[str, ...]
    index: int
    verse: bool | None = None
    #: The word carries an ending the text writes after a half-space
    #: (کند‌تر, جهان‌ها): it is no finite verb, so no verb rule speaks.
    ended: bool = False

    @classmethod
    def of(
        cls,
        words: Sequence[tuple[str, str, str]],
        index: int,
        verse: bool | None = None,
    ) -> Place:
        """A place from (written, key, punctuation after) triples."""
        return cls(
            keys=tuple(k for _, k, _ in words),
            written=tuple(w for w, _, _ in words),
            after=tuple(a or "" for _, _, a in words),
            index=index,
            verse=verse,
        )

    def replaced(self, written: str, spelling: str, *, ended: bool = False) -> Place:
        """The same place with the word itself written and keyed otherwise.

        For a word read in parts: هفته‌ای is read as هفته at its place, and
        ``ended`` says it carries the ending.
        """
        at = self.index
        return Place(
            keys=(*self.keys[:at], spelling, *self.keys[at + 1 :]),
            written=(*self.written[:at], written, *self.written[at + 1 :]),
            after=self.after,
            index=at,
            verse=self.verse,
            ended=ended,
        )

    def split(self, written: str, spelling: str, *, before: str | None) -> Place:
        """The place of one part of a word read as two (:mod:`.joined`).

        بفعل is «به» and فعل: ``before`` is «به», keyed, and the place is the
        rest's, after it. آنست is آن and «است»: ``before`` is None, and «است»
        follows the rest.
        """
        at = self.index
        if before is not None:
            return Place(
                keys=(*self.keys[:at], before, spelling, *self.keys[at + 1 :]),
                written=(*self.written[:at], before, written, *self.written[at + 1 :]),
                after=(*self.after[:at], "", *self.after[at:]),
                index=at + 1,
                verse=self.verse,
            )
        return Place(
            keys=(*self.keys[:at], spelling, "است", *self.keys[at + 1 :]),
            written=(*self.written[:at], written, "است", *self.written[at + 1 :]),
            after=(*self.after[:at], "", *self.after[at:]),
            index=at,
            verse=self.verse,
        )

    def before(self, back: int = 1) -> str | None:
        """The key of the word ``back`` places before, if the clause runs on to it.

        A comma or a full stop between them ends the reach: «… بود، کی» has no
        word before «کی» in its clause.
        """
        at = self.index - back
        if at < 0:
            return None
        if any(set(self.after[k]) & _CLAUSE_END for k in range(at, self.index)):
            return None
        return self.keys[at]

    def follows(self, words: Sequence[str]) -> bool:
        """Whether these words stand straight before the word, in its clause."""
        return bool(words) and all(
            self.before(len(words) - k) == word for k, word in enumerate(words)
        )

    def next(self) -> str | None:
        """The key of the next word, if no punctuation stands between."""
        at = self.index + 1
        if at >= len(self.keys) or set(self.after[self.index]) & _CLAUSE_END:
            return None
        return self.keys[at]

    def question(self) -> bool:
        """Whether the word's sentence ends with a question mark."""
        for k in range(self.index, len(self.keys)):
            found = set(self.after[k]) & _SENTENCE_END
            if found:
                return bool(found & _QUESTION)
        return False

    def clause_start(self) -> bool:
        """Whether the word opens its clause: the line's first, or after punctuation."""
        return self.index == 0 or bool(set(self.after[self.index - 1]) & _CLAUSE_END)

    def after_ezafe(self) -> bool:
        """Whether the word before carries the ezafe's mark: «تیغِ کند», «حسِّ کند»."""
        if self.before() is None:
            return False
        word = self.written[self.index - 1].rstrip(_ZWNJ)
        marks = set()
        while word and unicodedata.combining(word[-1]):
            marks.add(word[-1])
            word = word[:-1]
        return bool(marks & _EZAFE_MARKS) or word.endswith(_EZAFE_LETTER)


def laid(words: Iterable[tuple[str, str | None, str]]) -> list[tuple[str, str, str]]:
    """A line's words for :meth:`Place.of`, punctuation written apart folded in.

    ``words`` are (written, keyed spelling or None, punctuation after)
    triples, as the text's tokens come. A token with no spelling that is
    punctuation only, standing apart («این ، چرا»), is read as written after
    the word before it; any other token with no spelling (Latin, a number:
    «Python 3.12») is passed over, its full stop no sentence's end. The
    result has one triple per word with a spelling, in order.
    """
    out: list[tuple[str, str, str]] = []
    for written, spelling, after in words:
        if spelling:
            out.append((written, spelling, after or ""))
        elif out and _punctuation(written):
            last, keyed, punctuation = out[-1]
            out[-1] = (last, keyed, punctuation + written + (after or ""))
    return out


def _punctuation(text: str) -> bool:
    """Whether a token is punctuation and nothing else: «،», «؟», «...»."""
    stripped = text.strip()
    return bool(stripped) and all(
        unicodedata.category(ch).startswith("P") for ch in stripped
    )


@dataclass(frozen=True)
class Rule:
    """One spelling's reading, and where the sentence gives it."""

    spellings: tuple[str, ...]
    reading: str
    #: All must hold.
    when: tuple[str, ...] = ()
    #: The words before must be one of these: each a tuple of keyed
    #: spellings, the last straight before the word («تا», or «تا» «به»).
    after: tuple[tuple[str, ...], ...] = ()
    #: None may hold.
    unless: tuple[str, ...] = ()
    #: The reading may be one the stems build (a verb form), not only the bank's.
    built: bool = False
    #: How sure a reading the rule gives is. **Not a measured probability**:
    #: the share of the corpus's marked places the rule gets right is in
    #: docs/FINDINGS.md beside each rule; the number here sets the level the
    #: reading screen shows.
    confidence: float = 0.8
    #: Why: for a person reading the file and the screen.
    why: str = ""


@dataclass
class Rules:
    """The sentence rules, by spelling, and the knowledge they test with."""

    rules: dict[str, tuple[Rule, ...]] = field(default_factory=dict)
    #: Present stems whose light verb comes first among the stems' readings:
    #: written stem → its reading (کن → kon, کردن's, before kan, کندن's).
    stems: dict[str, str] = field(default_factory=dict)
    #: The copulas and «شدن»'s forms an adjective stands before (کند است,
    #: کند شد), keyed.
    copulas: frozenset[str] = frozenset()

    @classmethod
    def from_dict(cls, raw: dict[str, Any], key: Callable[[str], str]) -> Rules:
        """Read the YAML's shape; ``key`` keys the spellings as the model does."""
        found: dict[str, list[Rule]] = {}
        for entry in raw.get("rules") or []:
            when = tuple(entry.get("when") or ())
            unless = tuple(entry.get("unless") or ())
            unknown = (set(when) | set(unless)) - CONDITIONS
            if unknown:
                raise ValueError(f"unknown conditions {sorted(unknown)} in {entry}")
            spellings = tuple(key(s) for s in entry["spellings"])
            rule = Rule(
                spellings=spellings,
                reading=str(entry["reading"]),
                when=when,
                after=tuple(
                    tuple(key(w) for w in str(s).split())
                    for s in entry.get("after") or ()
                ),
                unless=unless,
                built=bool(entry.get("built", False)),
                confidence=float(entry.get("confidence", 0.8)),
                why=str(entry.get("why", "")).strip(),
            )
            for spelling in spellings:
                found.setdefault(spelling, []).append(rule)
        return cls(
            rules={k: tuple(v) for k, v in found.items()},
            stems={key(k): str(v) for k, v in (raw.get("stems") or {}).items()},
            copulas=frozenset(key(w) for w in raw.get("copulas") or ()),
        )

    def __contains__(self, spelling: str) -> bool:
        """Whether any rule names this (keyed) spelling."""
        return spelling in self.rules

    def decide(
        self,
        place: Place,
        candidates: Collection[str],
        built: Collection[str] = (),
        *,
        verb: Callable[[str], bool] = lambda spelling: False,
        prepositions: Collection[str] = (),
        determiners: Collection[str] = (),
    ) -> Rule | None:
        """The first rule of the word's spelling that holds at its place.

        ``candidates`` are the readings still open (the bank's and the
        function-word list's, after the word's own signs); ``built`` the verb
        forms the stems build that the signs allow. A rule whose reading is
        among neither decides nothing. ``verb`` says whether a spelling is a
        finite verb form, ``prepositions`` and ``determiners`` are the verb
        rules' lists (``rules/behnevis_verbs.yaml``).
        """
        spelling = place.keys[place.index]
        for rule in self.rules.get(spelling, ()):
            if place.ended and rule.built:
                continue
            if rule.reading not in candidates and not (
                rule.built and rule.reading in built
            ):
                continue
            if rule.after and not any(place.follows(words) for words in rule.after):
                continue

            def holds(condition: str) -> bool:
                return _holds(
                    condition, place, verb, prepositions, determiners, self.copulas
                )

            if all(holds(c) for c in rule.when) and not any(
                holds(c) for c in rule.unless
            ):
                return rule
        return None

    def preferred(self, spelling: str, forms: Sequence[str]) -> list[str]:
        """The stems' readings of a spelling, a light verb's first.

        The stems build «می‌کند» as *mikand* (کندن, "was digging"), *mikonad*
        (کردن, "does") and *mikanad* (کندن, "digs"), in that order. Where the
        spelling holds a stem of :attr:`stems` and its readings differ there,
        those with the light verb's reading come first: کردن is the commonest
        verb of the language, کندن a rare one.
        """
        for stem, latin in self.stems.items():
            if stem not in spelling:
                continue
            first = [f for f in forms if latin in f.lower()]
            if first and len(first) < len(forms):
                return first + [f for f in forms if f not in first]
        return list(forms)


def _holds(
    condition: str,
    place: Place,
    verb: Callable[[str], bool],
    prepositions: Collection[str],
    determiners: Collection[str],
    copulas: Collection[str] = (),
) -> bool:
    if condition == "question":
        return place.question()
    if condition == "verse":
        return place.verse is True
    if condition == "prose":
        return place.verse is False
    if condition == "clause_start":
        return place.clause_start()
    if condition == "before_verb":
        following = place.next()
        return following is not None and verb(following)
    if condition == "before_copula":
        return place.next() in copulas
    if condition == "after_ezafe":
        return place.after_ezafe()
    if condition == "after_preposition":
        return place.before() in prepositions
    if condition == "after_determiner":
        return place.before() in determiners
    raise ValueError(f"unknown condition {condition}")


def load(path: Path = RULES) -> Rules:
    """The rules as filed."""
    from murfulu.behnevis.transcribe import key  # transcribe imports this module

    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return Rules.from_dict(raw, key)
