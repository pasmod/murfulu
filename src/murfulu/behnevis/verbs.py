"""Verb or noun: the class a word's place in its clause gives it.

The word bank lists headwords, and a verb only by its infinitive and its two
stems, so a spelling that is also a verb form often has one reading there,
the noun's: بود *Bud* ("existence"), not *bud* ("was"); آمد *Āmad*; دارم
*Dārem*. Behnevis writes a noun with a capital and a verb small (rule 3b of
the linguist's book), so the wrong class shows mid-sentence.

:class:`Verbs` builds the verb readings of a spelling from the bank's stems,
with the endings and prefixes of the book's conjugation chapter
(``rules/behnevis_verbs.yaml``, unconfirmed as a data source). :func:`settle`
then reads a line and takes a word as a verb only where its place says so:

- it **ends a clause**: punctuation follows it, or the line's end, or a word
  that starts a new clause (که، تا، اگر …). Persian puts the finite verb
  last. A bare present stem (*dān*, *bāš*) counts as an imperative only in
  verse, and not at the line's end, where the rhyme noun stands.
- it is a **participle before an auxiliary** (rule 7): *rafte* before *bud*,
  *nevešte* before *šode*.
- and in both cases **no preposition stands right before it**: a word after
  به or از is its noun (rule 9).

Where the noun's reading has the verb's letters (*Bud*, *bud*), only the
capital goes. Where it does not (*Dārem*, *dāram*), prose takes the verb's
reading; verse keeps the letters the metre chose. A word changed here keeps
its confidence, at most :data:`CAP`: the rule is a rule of thumb, measured
only on the linguist's examples (``tools/measure_behnevis_gold.py``).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING, Any

import yaml

from murfulu.search import harakat

if TYPE_CHECKING:
    from murfulu.behnevis.inflect import Inflector
    from murfulu.behnevis.transcribe import Word

RULES = Path(__file__).resolve().parents[3] / "rules" / "behnevis_verbs.yaml"

#: How sure a reading this step gave can be: mid at most, as for the verse
#: rule of و. Not measured beyond the linguist's examples.
CAP = 0.8

#: Kinds of verb reading. ``finite`` has a person (raft, raftam, miravad);
#: ``stem`` is a bare present stem, an imperative at most (dān, bāš);
#: ``participle`` the past stem with *-e* (rafte).
FINITE, STEM, PARTICIPLE = "finite", "stem", "participle"

#: Where a reading came from when it is only a guess from the letters
#: (``transcribe.LETTERS``, ``transcribe.INFLECTED``; named here, since that
#: module imports this one).
_GUESSED = frozenset({"letters", "inflected"})

#: Punctuation that ends a clause.
_CLAUSE_END = set('.,;:!?،؛؟»«"')
#: Punctuation that ends a sentence: a comma also stands before «که» after a
#: noun (rule 19: *Mardí, ke āmad*), so it is weaker evidence.
_SENTENCE_END = set(".;:!?؛؟")

_VOWELS = set("aāeiouAĀEIOU")


@dataclass(frozen=True)
class Conjugation:
    """The lists of ``rules/behnevis_verbs.yaml``."""

    past_endings: dict[str, str]
    present_endings: dict[str, str]
    prefixes: dict[str, str]
    before_a: dict[str, tuple[str, ...]]
    bare_third: frozenset[str]
    auxiliaries: frozenset[str]
    clause_words: frozenset[str]
    prepositions: frozenset[str]
    determiners: frozenset[str]
    pronouns: dict[str, str]
    copula_after_consonant: dict[str, str]
    copula_after_vowel: dict[str, str]

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> Conjugation:
        """Read the YAML's shape."""
        return cls(
            past_endings={str(k): v for k, v in raw["past_endings"].items()},
            present_endings={str(k): v for k, v in raw["present_endings"].items()},
            prefixes=dict(raw["prefixes"]),
            before_a={k: tuple(v) for k, v in raw["before_a"].items()},
            bare_third=frozenset(raw["bare_third"]),
            auxiliaries=frozenset(raw["auxiliaries"]),
            clause_words=frozenset(raw["clause_words"]),
            prepositions=frozenset(raw["prepositions"]),
            determiners=frozenset(raw["determiners"]),
            pronouns=dict(raw["pronouns"]),
            copula_after_consonant=dict(raw["copula_after_consonant"]),
            copula_after_vowel=dict(raw["copula_after_vowel"]),
        )


@lru_cache(maxsize=1)
def load(path: Path = RULES) -> Conjugation:
    """The rules file, read once."""
    return Conjugation.from_dict(yaml.safe_load(path.read_text(encoding="utf-8")))


def _join(stem: str, ending: str) -> list[str]:
    """A stem's reading and an ending's, with the glide where two vowels meet.

    Rule 2: a *y* between two vowels (*āyad*); a stem in *ow* takes *av*
    before a vowel (rule 1: *miravam*, *mišavi*).
    """
    if not ending or ending[0] not in _VOWELS:
        return [stem + ending]
    if stem.endswith("ow"):
        return [stem[:-2] + "av" + ending]
    if stem[-1:] in _VOWELS:
        return [stem + "y" + ending]
    return [stem + ending]


class Verbs:
    """The verb readings of a spelling, built from the bank's stems."""

    def __init__(
        self,
        past: dict[str, tuple[str, ...]],
        present: dict[str, tuple[str, ...]],
        rules: Conjugation | None = None,
    ) -> None:
        self.past = past
        self.present = present
        self.rules = rules or load()
        self._forms: dict[str, tuple[tuple[str, str], ...]] = {}

    @classmethod
    def from_inflector(cls, inflector: Inflector) -> Verbs:
        """The stems the reading model's inflector holds."""
        return cls(inflector.bases["past_stem"], inflector.bases["present_stem"])

    def forms(self, spelling: str) -> tuple[tuple[str, str], ...]:
        """Every verb reading of a spelling, with its kind, without repeats."""
        if spelling not in self._forms:
            self._forms[spelling] = self._build(spelling)
        return self._forms[spelling]

    def _build(self, spelling: str) -> tuple[tuple[str, str], ...]:
        found: dict[str, str] = dict.fromkeys(self._copula(spelling), FINITE)
        for prefix, latin_prefixes, rest in self._prefixed(spelling):
            for latin, kind in self._stemmed(rest, prefix):
                for one in latin_prefixes:
                    # A prefix makes the form finite (nayāmad, biyāvar).
                    full = one + latin
                    found.setdefault(full, FINITE if one and kind == STEM else kind)
        return tuple(found.items())

    def _copula(self, spelling: str) -> list[str]:
        """Readings of a spelling as a personal pronoun and the copula (*toam*)."""
        out: list[str] = []
        for pronoun, latin in self.rules.pronouns.items():
            if not spelling.startswith(pronoun):
                continue
            endings = (
                self.rules.copula_after_vowel
                if latin[-1:] in _VOWELS
                else self.rules.copula_after_consonant
            )
            ending = endings.get(spelling[len(pronoun) :])
            if ending is not None:
                out.append(latin + ending)
        return out

    def _prefixed(self, spelling: str) -> list[tuple[str, tuple[str, ...], str]]:
        """(the prefix as written, its readings, what is left) for each prefix."""
        out: list[tuple[str, tuple[str, ...], str]] = [("", ("",), spelling)]
        for prefix, one in self.rules.prefixes.items():
            if spelling.startswith(prefix) and len(spelling) > len(prefix) + 1:
                out.append((prefix, (one,), spelling[len(prefix) :]))
        for prefix, several in self.rules.before_a.items():
            rest = spelling[len(prefix) :]
            if spelling.startswith(prefix) and rest.startswith("ا"):
                # بیاور is ب + آور: the آ of the stem is written ا after ی.
                out.append((prefix, several, "آ" + rest[1:]))
        return out

    def _stemmed(self, rest: str, prefix: str) -> list[tuple[str, str]]:
        """Readings of ``rest`` as a stem and an ending (and their kind)."""
        out: list[tuple[str, str]] = []
        rules = self.rules
        for ending, latin_ending in rules.past_endings.items():
            if not rest.endswith(ending):
                continue
            stem = rest[: len(rest) - len(ending)] if ending else rest
            for base in self._stems(self.past, stem, ending):
                out += [(one, FINITE) for one in _join(base, latin_ending)]
        for ending, latin_ending in rules.present_endings.items():
            if not ending or not rest.endswith(ending):
                continue
            stem = rest[: len(rest) - len(ending)]
            if not stem:
                continue
            if stem in rules.bare_third and ending == "د":
                continue  # هستد is no form: hast is bare in the third person
            for base in self._stems(self.present, stem, ending):
                out += [(one, FINITE) for one in _join(base, latin_ending)]
        for base in self.present.get(rest, ()):
            kind = FINITE if rest in rules.bare_third else STEM
            out.append((base.lower(), kind))
        if rest.endswith("ه") and not prefix:
            for base in self.past.get(rest[:-1], ()):
                out.append((base.lower() + "e", PARTICIPLE))
        return out

    @staticmethod
    def _stems(table: dict[str, tuple[str, ...]], stem: str, ending: str) -> list[str]:
        """The stem's readings; a written ی before a vowel ending is the glide."""
        found = [s.lower() for s in table.get(stem, ())]
        if not found and ending and stem.endswith("ی"):
            # آید is آ + the glide + د: the stem is آ, *ā*, and _join adds the y.
            found = [s.lower() for s in table.get(stem[:-1], ()) if s[-1:] in _VOWELS]
        return [s for s in found if s]

    def finite(self, spelling: str) -> bool:
        """Whether the stems build a finite verb form of the spelling."""
        return any(kind == FINITE for _, kind in self.forms(spelling))

    def participle(self, spelling: str) -> bool:
        """Whether the stems build a past participle of the spelling (rafte).

        Also with the negative or continuous prefix (narafte, nayāmade,
        mirafte), which :meth:`forms` does not offer as a reading: rule 8's
        «است» joins them as it joins rafte (Narafteast; 2026-12-11, after a
        review found «نرفته است» written apart). be- builds no participle.
        """
        if any(kind == PARTICIPLE for _, kind in self.forms(spelling)):
            return True
        for _, latins, rest in self._prefixed(spelling)[1:]:
            if latins[0].startswith("b"):
                continue
            if rest.endswith("ه") and self.past.get(rest[:-1]):
                return True
        return False

    def is_auxiliary(self, spelling: str) -> bool:
        """Whether the spelling is a form of an auxiliary (rule 7)."""
        if spelling in self.rules.auxiliaries:
            return True
        for _, _, rest in self._prefixed(spelling):
            for ending in (*self.rules.past_endings, *self.rules.present_endings):
                if rest.endswith(ending) and rest[: len(rest) - len(ending)] in (
                    self.rules.auxiliaries
                ):
                    return True
        return False


def _clause_ends(words: Sequence[dict[str, Any]], keys: Sequence[str], i: int) -> bool:
    """Whether word ``i`` of a line ends its clause."""
    after = words[i].get("after") or ""
    if any(sign in _CLAUSE_END for sign in after):
        return True
    if i + 1 >= len(words):
        return True
    return keys[i + 1] in load().clause_words


def _sentence_ends(words: Sequence[dict[str, Any]], i: int) -> bool:
    """Whether word ``i`` ends its sentence: a full stop after it, or the line's end."""
    after = words[i].get("after") or ""
    return i + 1 >= len(words) or any(sign in _SENTENCE_END for sign in after)


def settle(
    words: Sequence[dict[str, Any]],
    keys: Sequence[str],
    reads: list[Word],
    verbs: Verbs,
    *,
    verse: bool,
) -> list[Word]:
    """A line's readings, with each word its place makes a verb read as one.

    ``words`` are the line's counted words (their ``after`` holds the
    punctuation), ``keys`` their spellings as keyed, ``reads`` their readings.
    """
    rules = verbs.rules
    out = list(reads)
    for i, read in enumerate(reads):
        # A guess from the letters has no class and no letters of its own
        # worth keeping: the stems' verb form is better evidence (بنشان,
        # guessed *bonšān*, is be + nešān at a verb's place).
        guessed = read.source in _GUESSED
        if read.latin is None or not (read.latin[:1].isupper() or guessed):
            continue  # only a reading of the noun's class is in question
        if i and keys[i - 1] in rules.prepositions and not words[i - 1].get("after"):
            continue  # rule 9: a preposition's word is a noun
        forms = verbs.forms(keys[i])
        if not forms:
            continue
        wanted: list[str] = []
        participle = False
        if _clause_ends(words, keys, i):
            wanted += [latin for latin, kind in forms if kind == FINITE]
            # A bare stem as an imperative: in verse only, and only before a
            # clause word or punctuation, not at the line's end, where the
            # rhyme noun stands (از خون رنگ).
            if (
                verse
                and i + 1 < len(words)
                and not (i and keys[i - 1] in rules.determiners)
            ):
                wanted += [latin for latin, kind in forms if kind == STEM]
        if (
            i + 1 < len(words)
            and not words[i].get("after")
            and verbs.is_auxiliary(keys[i + 1])
        ):
            found = [latin for latin, kind in forms if kind == PARTICIPLE]
            participle = bool(found)
            wanted += found
        # A shadda the form does not double rules it out (شدّ is not *šod*).
        wanted = [
            latin
            for latin in wanted
            if harakat.doubled(read.written, latin) is not False
        ]
        if not wanted:
            continue
        same = [latin for latin in wanted if latin.lower() == read.latin.lower()]
        if same:
            chosen = same[0]
        elif guessed:
            # The guess's letters are no evidence, in verse either: the
            # stems' form stands at any clause end (*benešān*, not *bonšān*).
            chosen = wanted[-1] if participle else wanted[0]
        elif verse:
            continue  # the metre chose the letters; only the class may change
        elif participle or _sentence_ends(words, i):
            # Other letters than the noun's: only where the place is plain, a
            # sentence's end or before an auxiliary, not before a comma.
            chosen = wanted[-1] if participle else wanted[0]
        else:
            continue
        confidence = min(read.confidence, CAP)
        others = tuple((c, p) for c, p in read.candidates if c != chosen)
        out[i] = replace(
            read,
            latin=chosen,
            confidence=confidence,
            candidates=((chosen, confidence), *others),
        )
    return out
