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

A **pronoun with the copula** (اوست *ust*, آنم *ānam*) is no noun, so where the
bank holds no word under its letters it is read so anywhere, after a
preposition too (:meth:`Verbs.pronoun_copula`; 2026-12-14).

Where the noun's reading has the verb's letters (*Bud*, *bud*), only the
capital goes. Where it does not (*Dārem*, *dāram*), prose takes the verb's
reading; verse keeps the letters the metre chose. A word changed here keeps
its confidence, at most :data:`CAP`: the rule is a rule of thumb, measured
only on the linguist's examples (``tools/measure_behnevis_gold.py``).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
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
#: A guess from the letters alone: the bank holds no word the spelling
#: could be read from (``transcribe.LETTERS``).
_LETTERS = "letters"
#: Where a reading came from when the bank gave it (``transcribe.BANK``,
#: ``transcribe.CHOICE``).
_BANK = frozenset({"bank", "choice"})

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
    demonstratives: dict[str, str] = field(default_factory=dict)
    copula_i_anywhere: frozenset[str] = frozenset()
    copula_not_before: dict[str, frozenset[str]] = field(default_factory=dict)
    copula_i_not_after: frozenset[str] = frozenset()
    copula_i_paired: frozenset[str] = frozenset()
    present_without_mi: frozenset[str] = frozenset()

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
            demonstratives=dict(raw.get("demonstratives", {})),
            copula_i_anywhere=frozenset(raw.get("copula_i_anywhere", ())),
            copula_not_before={
                k: frozenset(v) for k, v in raw.get("copula_not_before", {}).items()
            },
            copula_i_not_after=frozenset(raw.get("copula_i_not_after", ())),
            copula_i_paired=frozenset(raw.get("copula_i_paired", ())),
            present_without_mi=frozenset(raw.get("present_without_mi", ())),
        )

    def with_copula(self, spelling: str) -> list[str]:
        """Readings of a spelling as a pronoun and the copula (*toam*, *ānam*)."""
        out: list[str] = []
        for pronoun, latin in (*self.pronouns.items(), *self.demonstratives.items()):
            if not spelling.startswith(pronoun):
                continue
            endings = (
                self.copula_after_vowel
                if latin[-1:] in _VOWELS
                else self.copula_after_consonant
            )
            ending = endings.get(spelling[len(pronoun) :])
            if ending is None or (pronoun in self.demonstratives and ending == "i"):
                continue
            out.append(latin + ending)
        return out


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
        found: dict[str, str] = dict.fromkeys(self.rules.with_copula(spelling), FINITE)
        for prefix, latin_prefixes, rest in self._prefixed(spelling):
            for latin, kind in self._stemmed(rest, prefix):
                for one in latin_prefixes:
                    # A prefix makes the form finite (nayāmad, biyāvar).
                    full = one + latin
                    found.setdefault(full, FINITE if one and kind == STEM else kind)
        return tuple(found.items())

    def pronoun_copula(self, spelling: str) -> str | None:
        """The pronoun with the copula a spelling is wherever it stands, or None.

        *ust*, *toam*, *ānam*: no noun and no verb, so neither a preposition
        before it nor the middle of a clause speaks against it (rules 9 and 12
        of «نسخه ۲»: *azust*, *azānam*). None where the letters may be another
        word: the stems build a verb of them (تواند *tavānad*), or the form
        ends in *-i*, which a noun's ی also gives (شمایی *šemāyi* "an outline"),
        unless the rules file names it (تویی).
        """
        readings = self.rules.with_copula(spelling)
        if len(readings) != 1 or len(self.forms(spelling)) > 1:
            return None
        if readings[0].endswith("i") and spelling not in self.rules.copula_i_anywhere:
            return None
        return readings[0]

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
        return [(latin, kind) for latin, kind, _ in self._stemmed_from(rest, prefix)]

    def _stemmed_from(self, rest: str, prefix: str) -> list[tuple[str, str, str]]:
        """:meth:`_stemmed`, each with the continuous form of its stem as written.

        The third form is what the corpus writes for the verb with mi-: the
        present stem as written and -d (میشود for شود, میآید for آید), the past
        stem as written (میرفت for رفت). Empty for a participle.
        """
        out: list[tuple[str, str, str]] = []
        rules = self.rules
        for ending, latin_ending in rules.past_endings.items():
            if not rest.endswith(ending):
                continue
            stem = rest[: len(rest) - len(ending)] if ending else rest
            for base in self._stems(self.past, stem, ending):
                out += [(one, FINITE, "می" + stem) for one in _join(base, latin_ending)]
        for ending, latin_ending in rules.present_endings.items():
            if not ending or not rest.endswith(ending):
                continue
            stem = rest[: len(rest) - len(ending)]
            if not stem:
                continue
            if stem in rules.bare_third and ending == "د":
                continue  # هستد is no form: hast is bare in the third person
            for base in self._stems(self.present, stem, ending):
                out += [
                    (one, FINITE, "می" + stem + "د")
                    for one in _join(base, latin_ending)
                ]
        for base in self.present.get(rest, ()):
            kind = FINITE if rest in rules.bare_third else STEM
            out.append((base.lower(), kind, "می" + rest + "د"))
        if rest.endswith("ه") and not prefix:
            for base in self.past.get(rest[:-1], ()):
                out.append((base.lower() + "e", PARTICIPLE, ""))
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

    def unprefixed_finite(
        self, spelling: str, written: Callable[[str], bool], *, copula: bool = True
    ) -> list[str]:
        """The finite forms built without the prefix be- (šavad, not beravad).

        For a spelling whose noun reading the marked corpus rejects
        (:func:`settle`'s ``rejected``): there the place alone, a clause's end
        that may be only a comma or «و», picks the verb. So two more tests
        keep out a noun's letters read as a verb: a be- form is left out
        (برهان *berahān*, برج *beraj*), and so is a form whose verb the corpus
        never writes with mi- (``written`` of میشود, میرفت): سیم is no
        *siyam*, since میسید is nowhere in the corpus counts, while the bank's
        odd stem «سی» builds it. mi-, na- and hami- forms with a personal
        ending stay, but not a bare stem after na- (نخل is no *naxal* «do
        not prick»); a pronoun with the copula (*toam*) needs no test, but
        ``copula=False`` leaves it out where no clause's end stands behind
        the form: شمایی in «شمایی کلی از طرح» is *šemāyi* «an outline», not
        *šomāyi* «you are» (the review of 2026-12-12).
        """
        found: list[str] = list(self.rules.with_copula(spelling)) if copula else []
        for prefix, latins, rest in self._prefixed(spelling):
            if any(one.startswith("b") for one in latins):
                continue
            for latin, kind, continuous in self._stemmed_from(rest, prefix):
                if not continuous or not written(continuous):
                    continue
                if kind == FINITE:
                    found += [one + latin for one in latins]
        return list(dict.fromkeys(found))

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


def _before_and(keys: Sequence[str], i: int, opens: Callable[[str], bool]) -> bool:
    """Whether «و» and a word that opens a clause follow word ``i``.

    Classical prose chains clauses with «و» and no punctuation («درست شود و
    این علم را بآخر آموزند»). Taken as a clause end only for a word whose
    noun reading the marked corpus rejects (:func:`settle`), and only where
    a function word follows «و» (این، آنگاه، اندر): before a noun it is as
    likely a list of nouns (دود و خاکستر, Zamin o Āsemān).
    """
    return i + 2 < len(keys) and keys[i + 1] == "و" and opens(keys[i + 2])


#: Prepositions and conjunctions written joined to a determiner (باین، ازین،
#: بدان، کاین، وین): the determiner is what is left.
_JOINED_BEFORE = ("از", "بد", "ب", "ز", "ک", "و")


def _determiner(spelling: str, determiners: frozenset[str]) -> bool:
    """Whether a spelling is a determiner, alone or joined after a preposition."""
    if spelling in determiners:
        return True
    for prefix in _JOINED_BEFORE:
        rest = spelling[len(prefix) :]
        if (
            spelling.startswith(prefix)
            and rest
            and (
                rest in determiners
                or "ا" + rest in determiners
                or "آ" + rest in determiners
            )
        ):
            return True
    return False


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
    prose: bool | None = None,
    rejected: Callable[[str], bool] = lambda spelling: False,
    written: Callable[[str], bool] = lambda spelling: False,
    opens: Callable[[str], bool] = lambda spelling: False,
) -> list[Word]:
    """A line's readings, with each word its place makes a verb read as one.

    ``words`` are the line's counted words (their ``after`` holds the
    punctuation), ``keys`` their spellings as keyed, ``reads`` their readings.

    ``prose`` says the text is known to be prose (a unit of kind ``prose``);
    None takes it as ``not verse``. The two steps below act on known prose
    only, not on a text of unknown kind (the review of 2026-12-12).

    ``rejected`` says whether the marked corpus rejects the bank's readings
    of a spelling: its vowel signs fit none of them almost everywhere they
    are written (:meth:`.Transcriber.rejected`; شود, which the bank holds only
    as the noun *Ševed*, is marked 9 times and never as that noun). In prose
    such a word takes a finite form the stems build without be- at any
    clause end, a comma or «و» included, and in other letters than the
    bank's: the corpus has already said the bank's letters are not the
    word's usual ones; «و» counts as the clause end only where the word
    after it ``opens`` a clause (a function word: «شود و این علم», not «دود و
    خاکستر»). A word the bank lacks altogether, guessed from its
    letters, takes such a form in prose anywhere a determiner or a
    preposition does not stand before it. ``written`` says whether the
    corpus counts hold a spelling (:meth:`Verbs.unprefixed_finite`); without
    the counts it holds none, and the step takes nothing.
    """
    rules = verbs.rules
    known_prose = (not verse) if prose is None else prose
    out = list(reads)
    for i, read in enumerate(reads):
        # A guess from the letters has no class and no letters of its own
        # worth keeping: the stems' verb form is better evidence (بنشان,
        # guessed *bonšān*, is be + nešān at a verb's place).
        guessed = read.source in _GUESSED
        # A determiner's word is its noun: «از این روی که», not *ravi*; so
        # after one joined to a preposition (باین، ازین، بدان).
        determined = bool(i) and _determiner(keys[i - 1], rules.determiners)
        strong = (
            known_prose
            and not guessed
            and read.source in _BANK
            and not determined
            and rejected(keys[i])
        )
        # A word the bank lacks altogether, guessed from its letters alone: in
        # prose the stems' verb form stands wherever the place does not say
        # noun (آید, guessed *āid*, is *āyad*; همیشود *hamišavad*).
        unknown = known_prose and read.source == _LETTERS and not determined
        if read.latin is None or not (read.latin[:1].isupper() or guessed or strong):
            continue  # only a reading of the noun's class is in question
        if guessed and _pronoun_stands(keys, i, read.written, verbs, verse=verse):
            # Neither noun nor verb: a pronoun with the copula, which the bank
            # does not hold (از اوست *azust*), wherever it stands.
            out[i] = _read_as(read, verbs.pronoun_copula(keys[i]) or read.latin)
            continue
        if i and keys[i - 1] in rules.prepositions and not words[i - 1].get("after"):
            continue  # rule 9: a preposition's word is a noun
        if known_prose and not guessed and _phrase_noun(words, keys, i, verbs):
            continue  # rules 12 and 21: be če Kāri, az in Ruy
        forms = verbs.forms(keys[i])
        if not forms:
            continue
        wanted: list[str] = []
        participle = False
        if strong and (_clause_ends(words, keys, i) or _before_and(keys, i, opens)):
            wanted += verbs.unprefixed_finite(keys[i], written)
        # Only a form the marks' test found may change letters before a comma.
        by_marks = bool(wanted)
        if not wanted and _clause_ends(words, keys, i):
            # The older test, where the stronger one found no form (او برود.:
            # be- forms are left out above, not here).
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
        elif not wanted and unknown:
            # Anywhere in the clause: the stems' forms only, not a pronoun
            # with the copula, which ends a clause (شمایی *šemāyi*).
            wanted += verbs.unprefixed_finite(keys[i], written, copula=False)
        if (
            i + 1 < len(words)
            and not words[i].get("after")
            and verbs.is_auxiliary(keys[i + 1])
        ):
            found = [latin for latin, kind in forms if kind == PARTICIPLE]
            participle = bool(found)
            wanted += found
        # A shadda the form does not double rules it out (شدّ is not *šod*),
        # and so does a vowel sign it does not fit (دُود is no *davad*).
        wanted = [
            latin
            for latin in wanted
            if harakat.doubled(read.written, latin) is not False
            and harakat.fits(read.written, latin) is not False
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
        elif participle or by_marks or _sentence_ends(words, i):
            # Other letters than the noun's: only where the place is plain, a
            # sentence's end or before an auxiliary, not before a comma.
            chosen = wanted[-1] if participle else wanted[0]
        else:
            continue
        out[i] = _read_as(read, chosen)
    return out


def _phrase_noun(
    words: Sequence[dict[str, Any]], keys: Sequence[str], i: int, verbs: Verbs
) -> bool:
    """Whether word ``i`` closes a preposition's phrase: به چه کاری, از این روی.

    After a preposition and a determiner, apart or joined (باین کاری), a noun
    of the bank whose only verb reading is the bare present's second person
    (*kāri* "you sow", *ravi* "you go"), which prose hardly writes without
    می, stays the noun. Any other form may be the verb there, as it mostly is
    in old prose (برتر از آن نیست, بعد از آن رفت), and so may the few that
    need no می (``present_without_mi``: داری).
    """
    if not i or words[i - 1].get("after"):
        return False
    if keys[i] in verbs.rules.present_without_mi:
        return False
    determiners = verbs.rules.determiners
    if keys[i - 1] in determiners:
        if (
            i < 2
            or keys[i - 2] not in verbs.rules.prepositions
            or words[i - 2].get("after")
        ):
            return False
    elif keys[i - 1].startswith(("و", "ک")) or not _determiner(
        keys[i - 1], determiners
    ):
        return False  # وین and کین hold a conjunction, no preposition
    finite = [latin for latin, kind in verbs.forms(keys[i]) if kind == FINITE]
    # رفتی, بخوانی: without the ی a form of its own, so no bare present.
    return (
        bool(finite)
        and all(latin.endswith("i") for latin in finite)
        and not verbs.finite(keys[i][:-1])
    )


#: The hamza over ا: توأم is the loanword *towˈam* "together", not *toam*.
_HAMZA = ("أ", "\u0654")


def _pronoun_stands(
    keys: Sequence[str], i: int, written: str, verbs: Verbs, *, verse: bool
) -> bool:
    """Whether word ``i`` is a pronoun with the copula, by its letters alone.

    Not where the word as written rules it out (a hamza, a vowel sign that
    does not fit), nor, in prose, before a word the rules file names («توام
    با», together with). A form in *-i* (تویی) is the noun where the word
    before says so: «از تویی» of you-ness, «هر تویی» every layer.
    """
    rules = verbs.rules
    latin = verbs.pronoun_copula(keys[i])
    if latin is None or any(sign in written for sign in _HAMZA):
        return False
    if latin.endswith("i") and i:
        before = keys[i - 1]
        if before in rules.prepositions or before in rules.copula_i_not_after:
            return False
        if before == "و" and i > 1 and keys[i - 2] in rules.copula_i_paired:
            return False
    if harakat.fits(written, latin) is False or (
        harakat.doubled(written, latin) is False
    ):
        return False
    following = keys[i + 1] if i + 1 < len(keys) else None
    return verse or following not in rules.copula_not_before.get(keys[i], frozenset())


def _read_as(read: Word, latin: str) -> Word:
    """The word read as ``latin``, as sure as before but at most :data:`CAP`."""
    confidence = min(read.confidence, CAP)
    others = tuple((c, p) for c, p in read.candidates if c != latin)
    return replace(
        read,
        latin=latin,
        confidence=confidence,
        candidates=((latin, confidence), *others),
    )
