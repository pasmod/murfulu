"""Write a line of Persian in Behnevis, word by word, each with its confidence.

Each word is read from the first source that has something to say
(:mod:`murfulu.behnevis`): a function word, the bank, the marked corpus's
choice among the bank's readings, or a guess from the letters. Where the word
itself carries vowel signs, the readings they rule out are dropped first
(:mod:`murfulu.search.harakat`), so «تُرکِ» is *tork* whatever the counts say.

A word whose confidence is at or above the threshold is taken as written; one
below it goes to a person, with the reading as a proposal. The threshold is
the project lead's to set (``tools/evaluate_behnevis.py`` shows what each one
costs in work and in errors).
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any

import yaml

from murfulu.behnevis.choice import ChoiceModel, ranked
from murfulu.behnevis.families import Families
from murfulu.behnevis.inflect import Inflector
from murfulu.behnevis.letters import LetterModel
from murfulu.behnevis.sentence import Place, laid
from murfulu.behnevis.sentence import Rules as SentenceRules
from murfulu.behnevis.sentence import load as load_sentence_rules
from murfulu.behnevis.shapes import Shapes
from murfulu.corpus.inflection import Analyser
from murfulu.corpus.wordtypes import normalise
from murfulu.search import harakat
from murfulu.search.texts import tokens

if TYPE_CHECKING:
    from murfulu.behnevis.decided import Decided
    from murfulu.behnevis.verbs import Verbs

#: Where a word's reading came from.
FUNCTION, BANK, CHOICE, LETTERS, NONE = "function", "bank", "choice", "letters", "none"
#: A guess from the letters for a word that reads as an inflected form.
INFLECTED = "inflected"
#: A reading a person decided for every like place of the spelling
#: (:mod:`.decided`).
DECIDED = "decided"
#: A reading a sentence rule gave (:mod:`.sentence`): the sentence decided it,
#: not the counts.
SENTENCE = "sentence"

RULES = Path(__file__).resolve().parents[3] / "rules" / "function_word_readings.yaml"

ZWNJ = "‌"
#: «ۀ», one letter: ه with the ezafe's hamza (U+06C0).
_HEH_HAMZA = "\u06c0"
#: The hamza written above a letter as a sign of its own (U+0654).
_HAMZA_ABOVE = "\u0654"

#: Endings Persian writes after a half-space, and their Behnevis: the -i of
#: rule 18 (هفته‌ای *Haftei*, which :mod:`.writing` may make *-í*), the
#: plural (rule 14), the personal endings and the copula (rule 8), the
#: possessive endings (rule 20). The half-space says where the word ends;
#: the key drops it, so هفته‌ای would read as هفت + های.
JOINED_ENDINGS = {
    "ای": "i",
    "ها": "hā",
    "های": "hāy",
    "هایی": "hāyi",
    "ام": "am",
    "ات": "at",
    "اش": "aš",
    "ایم": "im",
    "اید": "id",
    "اند": "and",
    "تر": "tar",
    "ترین": "tarin",
}
_VOWEL_ENDS = ("ā", "a", "i", "u", "o", "Ā")
#: How many of the letter model's guesses are tried for one whose shape the
#: bank attests (:meth:`Transcriber._guess`); measured with 8.
_SHAPE_GUESSES = 8


def key(spelling: str) -> str:
    """A spelling as every table here is keyed: normalised, without joiners.

    The bank writes some compounds with a half-space and some without; so
    does the corpus. Both are one key. A final ه that carries the ezafe's
    hamza, as one letter «ۀ» or as ه with a hamza sign «هٔ», is keyed as the
    plain ه: «سینۀ» is سینه with its ezafe, and the bank has سینه (the ezafe
    is written by :mod:`.writing`, which reads it from the word as written).
    """
    return (
        normalise(spelling)
        .replace(ZWNJ, "")
        .replace(_HEH_HAMZA, "ه")
        .replace("ه" + _HAMZA_ABOVE, "ه")
    )


@dataclass(frozen=True)
class Word:
    """One word of a line, as written, and its Behnevis."""

    written: str
    spelling: str
    latin: str | None
    confidence: float
    source: str
    #: Every reading considered, likeliest first, with its probability — or
    #: None for an alternative offered but not measured (an inflected form
    #: built from the bank's stems).
    candidates: tuple[tuple[str, float | None], ...] = ()

    def as_dict(self) -> dict[str, Any]:
        """The shape a report or the API gives."""
        return {
            "written": self.written,
            "spelling": self.spelling,
            "latin": self.latin,
            "confidence": round(self.confidence, 3),
            "source": self.source,
            "candidates": [
                [c, None if p is None else round(p, 3)] for c, p in self.candidates
            ],
        }


def load_function_readings(path: Path = RULES) -> dict[str, tuple[str, ...]]:
    """Spelling → the function word's readings, the usual one first."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return {
        key(spelling): (entry["latin"], *entry.get("also", []))
        for spelling, entry in raw["readings"].items()
    }


@dataclass
class Transcriber:
    """The four sources, put together."""

    #: Normalised spelling → the bank's readings (distinct, case kept).
    bank: dict[str, tuple[str, ...]]
    letters: LetterModel
    choice: ChoiceModel
    functions: dict[str, tuple[str, ...]] = field(
        default_factory=load_function_readings
    )
    #: Spelling → (times a candidate fitted the text's signs, times none did).
    #: Measured by ``tools/build_behnevis.py`` wherever the corpus marks the
    #: spelling: بود is marked «بُوَد» again and again, *bovad*, and the bank
    #: holds only the noun *Bud* — so بود must not be trusted as a word with
    #: one sure reading.
    covered: dict[str, tuple[int, int]] = field(default_factory=dict)
    #: For a spelling the corpus never marks: how likely its candidates hold
    #: the right reading. **Not measured** — no unbiased sample exists yet
    #: (editions mark the hard words); the timed sample of the linguist's
    #: transcription is what can replace it.
    covered_prior: float = 0.9
    #: How many marked places the prior is worth.
    covered_strength: float = 2.0
    #: When the marked corpus rejects the bank's readings (:meth:`rejected`):
    #: at least this many marked places, and at most this share fitting one.
    rejected_places: int = 5
    rejected_share: float = 0.1
    #: Reads a spelling as a bank word plus an ending (``corpus/inflection.py``).
    #: The letter model learned from headwords, so it is sure of بخشم as
    #: *baxšm*, like چشم *čašm* — wrong; an inflected form is guessed but its
    #: confidence held at ``inflected_cap`` until the bank's stems give it a
    #: reading of its own.
    inflection: Analyser | None = None
    inflected_cap: float = 0.4
    #: Per pattern family (``inflect.family``): (fits, total) of the corpus's
    #: marked inflected words whose one built reading the signs judged. A
    #: built reading's confidence is its family's share, smoothed and divided
    #: among the word's other built readings; a family never marked keeps
    #: ``inflected_cap``. Measured on marked words — the hard ones — so low.
    inflected_fit: dict[str, tuple[int, int]] = field(default_factory=dict)
    #: Builds readings of inflected forms from the bank's stems, offered as
    #: alternatives (:mod:`.inflect`). Without it only the bank and the
    #: letter model's next-best guesses are offered.
    inflector: Inflector | None = None
    #: Builds the verb readings of a spelling from the bank's stems, for
    #: telling a verb from the noun written the same way (:mod:`.verbs`).
    verbs: Verbs | None = None
    #: How many alternatives a word offers at most.
    offered: int = 5
    #: How sure the verse rule for و is: *o* inside a verse half, *va* at its
    #: start and in prose. A rule of thumb, not measured, so mid at most.
    conjunction_confidence: float = 0.8
    #: Readings a person decided for every like place of a spelling
    #: (:mod:`.decided`), learned at the build from the exported decisions.
    decided: Decided | None = None
    #: How sure a decided reading is. **Not measured**: a person's word for
    #: all like places, set at the *sure* level so the screen stops asking;
    #: the linguist's timed sample is what can measure it.
    decided_confidence: float = 0.95
    #: Whether the bank's word families weigh in on the choice among its
    #: readings (:meth:`choose`, :mod:`.families`); built from the bank on
    #: first use.
    use_families: bool = True
    families: Families | None = None
    #: Whether a guess from the letters must have a shape the bank's readings
    #: attest (:mod:`.shapes`; *hekmat*, not *hekmt*); built from the bank on
    #: first use.
    use_shapes: bool = True
    shapes: Shapes | None = None
    #: Spelling → reading → the bank's word classes of that reading (karbon's
    #: groups: نام، برنام، چون‌واژه …), for the unmarked ezafe (:mod:`.ezafe`).
    #: Set where the bank is read (``serve``); empty, no class is known.
    classes: dict[str, dict[str, tuple[str, ...]]] = field(default_factory=dict)
    #: Where the sentence decides a frequent word's reading before the counts
    #: (:mod:`.sentence`, ``rules/sentence_readings.yaml``). A word read
    #: without its place (``place=None``) is read by the counts alone.
    sentence: SentenceRules | None = field(default_factory=load_sentence_rules)

    def fitted(self, kind: str) -> float:
        """The measured share of a pattern family's built readings that fit."""
        found = self.inflected_fit.get(kind)
        if not found:
            return self.inflected_cap
        fits, total = found
        return (fits + 1) / (total + 2)

    def rejected(self, spelling: str) -> bool:
        """Whether the marked corpus rejects the bank's readings of a spelling.

        Its vowel signs fit none of them in at least :attr:`rejected_places`
        marked places, and fit one in at most :attr:`rejected_share` of them:
        شود is marked 9 times and never as the bank's noun *Ševed*, افتد 31
        times and never as *afted*. The bank's reading is then a rare word
        spelled like a common one (:func:`.verbs.settle` reads it as the verb
        where its place allows). Not measured as a probability: a gate on
        counts, checked on the texts named in FINDINGS 2026-12-12.
        """
        hits, misses = self.covered.get(spelling, (0, 0))
        total = hits + misses
        return total >= self.rejected_places and hits <= self.rejected_share * total

    def coverage(self, spelling: str) -> float:
        """How likely the right reading is among this spelling's candidates."""
        hits, misses = self.covered.get(spelling, (0, 0))
        return (hits + self.covered_strength * self.covered_prior) / (
            hits + misses + self.covered_strength
        )

    def word(
        self,
        written: str,
        spelling: str,
        before: str | None,
        after: str | None,
        *,
        use_signs: bool = True,
        verse: bool | None = None,
        first: bool = False,
        place: Place | None = None,
    ) -> Word:
        """Read one word between its neighbours, all three keyed by :func:`key`.

        ``use_signs=False`` reads the word as if it carried no vowel signs:
        how the model is measured against the signs it would otherwise use.

        ``place`` is the word's line (:class:`.sentence.Place`), for the
        sentence rules; without it they are not asked.

        A reading a person decided for this place (:mod:`.decided`) comes
        first, unless the word's own signs rule it out; the model's other
        readings follow it without a number, to pick from.
        """
        read = self._read(
            written,
            spelling,
            before,
            after,
            use_signs=use_signs,
            verse=verse,
            first=first,
            place=place,
        )
        if use_signs:
            read = self._doubled(read)
        if self.decided is None:
            return read
        decided = self.decided.lookup(
            spelling,
            before,
            after,
            # The word's own signs overrule a decision they rule out: a vowel
            # sign, or a shadda the reading does not double (حدّ, not *Had*).
            lambda latin: not (
                use_signs
                and (
                    harakat.fits(written, latin) is False
                    or harakat.doubled(written, latin) is False
                )
            ),
        )
        if decided is None:
            return read
        sure = self.decided_confidence
        return Word(
            written,
            spelling,
            decided,
            sure,
            DECIDED,
            self._unique(
                [(decided, sure), *((latin, None) for latin, _ in read.candidates)]
            ),
        )

    def _read(
        self,
        written: str,
        spelling: str,
        before: str | None,
        after: str | None,
        *,
        use_signs: bool = True,
        verse: bool | None = None,
        first: bool = False,
        place: Place | None = None,
    ) -> Word:
        """The model's own reading, before any decision (:meth:`word`)."""
        joined = self._joined(
            written,
            spelling,
            before,
            after,
            use_signs=use_signs,
            verse=verse,
            first=first,
            place=place,
        )
        if joined is not None:
            return joined
        function = self.functions.get(spelling, ())
        if spelling == "و" and verse is not None and {"va", "o"} <= set(function):
            # In verse و is mostly the short *o* bound to the word before it
            # («نگشود و نگشاید»); at the start of a verse half, and in prose,
            # *va*. Mid at most: a rule of thumb (the project lead, 2026-11-14).
            said = "o" if verse and not first else "va"
            other = "va" if said == "o" else "o"
            if self.choice.person_alone.get(spelling):
                # People have picked و's reading on the reading screen: their
                # picks move the rule's reading, as they move any function
                # word's (the review of 2026-11-14).
                probs = self.choice.probabilities(
                    spelling,
                    [said, other],
                    before,
                    after,
                    function_reading=said,
                    function_prior=self.conjunction_confidence,
                )
                picked: tuple[tuple[str, float | None], ...] = tuple(ranked(probs))
                return Word(
                    written,
                    spelling,
                    picked[0][0],
                    probs[picked[0][0]],
                    FUNCTION,
                    picked,
                )
            sure = self.conjunction_confidence
            return Word(
                written,
                spelling,
                said,
                sure,
                FUNCTION,
                ((said, sure), (other, 1 - sure)),
            )
        candidates = list(dict.fromkeys((*function, *self.bank.get(spelling, ()))))
        # The analyser keeps half-spaces (بی‌کسان); the key drops them.
        forms = {normalise(written).strip(ZWNJ), spelling}
        built = self._built(forms, written, use_signs)
        built = self._light_first(spelling, built)
        if not candidates:
            guessed = self._guess(spelling, written if use_signs else "")
            if guessed is None and not built:
                return Word(written, spelling, None, 0.0, NONE)
            latin, confidence = guessed or (built[0][0], 0.0)
            source = LETTERS
            if self.inflection is not None and any(
                self.inflection.best(form) for form in forms
            ):
                source, confidence = INFLECTED, min(confidence, self.inflected_cap)
                # A reading built from the bank's stems beats a letter guess:
                # بخشم is *baxšam*, not *baxšm*; it is as sure as its pattern
                # family has measured, shared among the word's built readings.
                if built:
                    latin, kind = built[0]
                    confidence = self.fitted(kind) / len(built)
            if use_signs and harakat.fits(written, latin) is False:
                confidence = 0.0  # the text's own signs rule the guess out
            offered: list[tuple[str, float | None]] = [(latin, confidence)]
            offered += [(b, None) for b, _ in built]
            guessed_too = self._guessed(spelling, written, use_signs)
            if source == INFLECTED:
                # The letter model was measured on headwords; on an inflected
                # form its numbers would mislead (*baxšm* 93 %), so its other
                # guesses are offered without them.
                guessed_too = [(g, None) for g, _ in guessed_too]
            offered += guessed_too
            return Word(
                written, spelling, latin, confidence, source, self._unique(offered)
            )

        # A function word's marked places are its exceptions — که marked where
        # it is *koh*, در where it is *dorr* — so its coverage is not learned
        # from them: its prior is its whole uncertainty (2026-11-14).
        coverage = 1.0 if function else self.coverage(spelling)
        if use_signs and harakat.has_signs(written):
            verdicts = {c: harakat.fits(written, c) for c in candidates}
            confirmed = [c for c, v in verdicts.items() if v is True]
            undecided = [c for c, v in verdicts.items() if v is None]
            if confirmed:
                # The text itself confirms one of them: no doubt left about
                # coverage. A reading the signs cannot judge stays a candidate.
                candidates, coverage = confirmed + undecided, 1.0
            elif undecided:
                candidates = undecided
            elif fitting := [b for b, _ in built if harakat.fits(written, b)]:
                # The signs fit none of the bank's readings but one the stems
                # build: کُنَد is *konad*, the verb, not the bank's *kond*.
                candidates, coverage = fitting, 1.0
            else:
                # The text's signs fit none of the bank's readings: a person decides.
                coverage = 0.0

        chosen = self.choose(
            spelling, candidates, before, after, function[0] if function else None
        )
        # Where the signs fit none of the readings (coverage 0) no rule speaks:
        # a person decides.
        ruled = (
            self._by_sentence(place, candidates, built, chosen, coverage)
            if coverage > 0
            else None
        )
        if ruled is not None:
            return Word(written, spelling, *ruled)
        order: list[tuple[str, float | None]] = [(c, p * coverage) for c, p in chosen]
        latin, best = order[0]
        confidence = best or 0.0
        if latin in function:
            source = FUNCTION
        else:
            source = BANK if len(candidates) == 1 else CHOICE
        # The bank's readings first, then what the stems build (رود *ravad*
        # beside the bank's *Rud*): alternatives to pick, not to propose.
        order += [(b, None) for b, _ in built]
        return Word(written, spelling, latin, confidence, source, self._unique(order))

    def _by_sentence(
        self,
        place: Place | None,
        candidates: list[str],
        built: list[tuple[str, str]],
        chosen: list[tuple[str, float]],
        coverage: float,
    ) -> tuple[str, float, str, tuple[tuple[str, float | None], ...]] | None:
        """A sentence rule's reading, where one holds at the word's place.

        Asked after the word's own signs have narrowed its readings and before
        the counts decide (:mod:`.sentence`); ``built`` holds only what the
        stems build that the signs allow (:meth:`_built`). The model's other
        readings follow the rule's, with the numbers the counts give them, so
        a person sees what the rule overruled; then what the stems build.
        """
        if place is None or self.sentence is None:
            return None
        if place.keys[place.index] not in self.sentence:
            return None
        rules = self.verbs.rules if self.verbs is not None else None
        rule = self.sentence.decide(
            place,
            candidates,
            [b for b, _ in built],
            verb=self._verb,
            prepositions=rules.prepositions if rules is not None else (),
            determiners=rules.determiners if rules is not None else (),
        )
        if rule is None:
            return None
        sure = rule.confidence
        order: list[tuple[str, float | None]] = [(rule.reading, sure)]
        order += [(c, p * coverage * (1 - sure)) for c, p in chosen]
        order += [(b, None) for b, _ in built]
        return rule.reading, sure, SENTENCE, self._unique(order)

    def _light_first(
        self, spelling: str, built: list[tuple[str, str]]
    ) -> list[tuple[str, str]]:
        """The stems' readings with a light verb's forms first.

        Only the spelling's verb forms move, among themselves (می‌کند
        *mikonad* before *mikand* of کندن: :meth:`.sentence.Rules.preferred`);
        a reading of another kind keeps its place (کنارها is no verb of کن).
        """
        if self.sentence is None or self.verbs is None or not built:
            return built
        verbal = {latin for latin, _ in self.verbs.forms(spelling)}
        moved = [b for b, _ in built if b in verbal]
        ordered = iter(self.sentence.preferred(spelling, moved))
        kinds = dict(built)
        out: list[tuple[str, str]] = []
        for latin, kind in built:
            if latin in verbal:
                latin = next(ordered)
                kind = kinds[latin]
            out.append((latin, kind))
        return out

    def _verb(self, spelling: str) -> bool:
        """Whether a spelling reads as a finite verb, for the sentence rules.

        The stems build a finite form of it, and it is no function word: «در»
        is the preposition, not the imperative of دریدن.
        """
        return (
            self.verbs is not None
            and spelling not in self.functions
            and self.verbs.finite(spelling)
        )

    def _guess(self, spelling: str, written: str = "") -> tuple[str, float] | None:
        """The letter model's likeliest guess whose shape the bank attests.

        :mod:`.shapes`: the first guess stands where it fits, or where none of
        the model's next guesses does; otherwise the likeliest that fits, with
        its own (lower) probability: حکمت *hekmat*, not *hekmt*.

        The text's own signs (``written``, the word as the text marks it) rank
        above the shapes (the review of 2026-12-12): a first guess they allow
        is not given up for one they rule out (اَبْرْبَند stays *abrband*, its
        sukun against *abarband*), and in a word they mark with a shadda a
        doubled letter counts once in the shape (حقّداری *haqqdāri*). Where
        they rule out the first guess too, the shapes decide as without signs.
        A first guess the signs merely allow is not kept for that alone:
        sparse signs allow too much (الرَّحمن *elrahmn*).
        """
        first = self.letters.guess(spelling)
        if first is None or not self.use_shapes:
            return first
        if self._shaped(first[0], written):
            return first
        allowed = not self._ruled_out(first[0], written)
        for latin, p in self.letters.guesses(spelling, k=_SHAPE_GUESSES):
            if allowed and self._ruled_out(latin, written):
                continue
            if self._shaped(latin, written):
                return latin, p
        return first

    def _shaped(self, latin: str, written: str) -> bool:
        """Whether the bank attests the reading's shape (:mod:`.shapes`)."""
        if self.shapes is None:
            self.shapes = Shapes.from_readings(
                reading for readings in self.bank.values() for reading in readings
            )
        # A word the text marks with a shadda: its doubled letters count once.
        # Not by harakat.doubled, which also rejects a double before a
        # consonant, the seam of a compound (حقّداری *haqqdāri*).
        return self.shapes.fits(latin, doubled=harakat.SHADDA in written)

    @staticmethod
    def _ruled_out(latin: str, written: str) -> bool:
        """Whether the word's own signs rule the reading out, by vowel or shadda."""
        return bool(written) and (
            harakat.fits(written, latin) is False
            or harakat.doubled(written, latin) is False
        )

    def _doubled(self, read: Word) -> Word:
        """The reading with the doubled letters the word's shadda marks.

        Behnevis writes a doubled consonant twice (:func:`.harakat.double`), so
        a reading that writes a marked letter once is against the text: کلّی
        is *kolli*, not the bank's *Kali*. The readings it rules out are
        dropped; among the bank's readings, one that doubles it comes first,
        as sure as it is among those the shadda allows, as a vowel sign would
        make it. A guess from the letters is mended instead (امّا *amā* →
        *ammā*, حدّ *had* → *hadd*), or another guess taken that doubles it,
        and keeps the guess's number: the shadda adds a letter, not certainty
        about the vowels.
        """
        written = read.written
        if read.latin is None:
            return read
        verdict = harakat.doubled(written, read.latin)
        guessed = read.source in (LETTERS, INFLECTED)
        # Readings the shadda rules out are dropped, so neither the metre nor
        # the panel can bring one back (*amā* for امّا), whatever is chosen.
        kept = [
            (latin, p)
            for latin, p in read.candidates
            if harakat.doubled(written, latin) is not False
        ]
        dropped = len(kept) < len(read.candidates)
        if verdict is False:
            fitting = [latin for latin, _ in kept if harakat.doubled(written, latin)]
            mended = harakat.double(written, read.latin)
            if guessed and mended is not None:
                latin = mended
            elif fitting:
                latin = fitting[0]
            elif mended is not None:
                latin = mended
            else:
                return read  # nothing doubles it: left as it was
        elif dropped:
            latin = read.latin  # it doubles, or does not line up with the word
        else:
            return read
        confidence = read.confidence
        if not guessed:
            # The bank's readings, each as sure as it is among those the shadda
            # allows, whichever the model had put first.
            scale = sum(q for _, q in kept if q is not None)
            if scale:
                kept = [
                    (one, None if q is None else min(q / scale, 1.0)) for one, q in kept
                ]
            sure = dict(kept).get(latin)
            confidence = confidence if sure is None else sure
        return replace(
            read,
            latin=latin,
            confidence=confidence,
            candidates=self._unique([(latin, confidence), *kept]),
        )

    def word_classes(self, written: str, latin: str) -> tuple[str, ...]:
        """The bank's classes of this reading of a word, or none.

        A word with an ending after a half-space (دستور‌های) has the classes
        of the word before the ending, read as the reading begins.
        """
        found = self.classes.get(key(written), {})
        if latin in found:
            return found[latin]
        head, joiner, _ = written.strip(ZWNJ).rpartition(ZWNJ)
        if joiner and head:
            for reading, groups in self.classes.get(key(head), {}).items():
                if reading and latin.startswith(reading):
                    return groups
        return ()

    def choose(
        self,
        spelling: str,
        candidates: list[str],
        before: str | None,
        after: str | None,
        function_reading: str | None,
    ) -> list[tuple[str, float]]:
        """The candidates in the order the model chooses them, each with its number.

        The order weighs the marked corpus's answers against the bank's word
        families (:mod:`.families`); the number is never higher than the
        answers alone give the reading. The families are counted, not measured
        against an unbiased sample, so they may put *Gol* before *Gel* but
        not make the screen surer of it.
        """
        alone = self.choice.probabilities(
            spelling, candidates, before, after, function_reading
        )
        if not self.use_families or function_reading in alone or len(alone) < 2:
            return ranked(alone)
        if self.families is None:
            self.families = Families(self.bank)
        weighed = self.choice.probabilities(
            spelling,
            candidates,
            before,
            after,
            function_reading,
            family=self.families.counts(spelling, list(alone)),
        )
        return [(c, min(p, alone[c])) for c, p in ranked(weighed)]

    def _joined(
        self,
        written: str,
        spelling: str,
        before: str | None,
        after: str | None,
        *,
        use_signs: bool,
        verse: bool | None,
        first: bool,
        place: Place | None = None,
    ) -> Word | None:
        """A word and an ending the text writes after a half-space, read apart.

        هفته‌ای is هفته *Hafte* and ای *-i*: *Haftei*. The word is read as any
        word is, and keeps its confidence; the ending is certain. None where
        the last part after a half-space is no ending of :data:`JOINED_ENDINGS`.
        """
        head, joiner, tail = written.strip(ZWNJ).rpartition(ZWNJ)
        ending = JOINED_ENDINGS.get(normalise(tail)) if joiner else None
        if ending is None or not head:
            return None
        base = self._read(
            head,
            key(head),
            before,
            after,
            use_signs=use_signs,
            verse=verse,
            first=first,
            place=None
            if place is None
            else place.replaced(head, key(head), ended=True),
        )
        if base.latin is None:
            return None

        def attach(latin: str) -> str:
            # Rule 2: the glide y where two vowels meet — but not after a
            # final -e, which the book writes straight on (gofteam, Hafteí).
            if latin.endswith(_VOWEL_ENDS) and ending[0] in "aāiu":
                return latin + "y" + ending
            return latin + ending

        offered = [(attach(c), p) for c, p in base.candidates] or [
            (attach(base.latin), base.confidence)
        ]
        return Word(
            written,
            spelling,
            attach(base.latin),
            base.confidence,
            base.source,
            self._unique(offered),
        )

    def _built(
        self, forms: set[str], written: str, use_signs: bool
    ) -> list[tuple[str, str]]:
        """Readings the stems build, with their pattern family, the signs allowing."""
        if self.inflector is None:
            return []
        found: list[tuple[str, str]] = []
        seen: set[str] = set()
        for form in sorted(forms):
            for latin, kind in self.inflector.analyses(form):
                if use_signs and harakat.fits(written, latin) is False:
                    continue
                if latin not in seen:
                    seen.add(latin)
                    found.append((latin, kind))
        return found

    def _guessed(
        self, spelling: str, written: str, use_signs: bool
    ) -> list[tuple[str, float | None]]:
        """The letter model's next-best readings, the signs allowing."""
        return [
            (latin, p)
            for latin, p in self.letters.guesses(spelling, k=self.offered)
            if not (use_signs and harakat.fits(written, latin) is False)
        ]

    def _unique(
        self, offered: list[tuple[str, float | None]]
    ) -> tuple[tuple[str, float | None], ...]:
        """Each reading once, the first mention kept, at most ``offered``."""
        seen: set[str] = set()
        out: list[tuple[str, float | None]] = []
        for latin, p in offered:
            if latin not in seen:
                seen.add(latin)
                out.append((latin, p))
        return tuple(out[: self.offered])

    def line(
        self, text: str, *, use_signs: bool = True, verse: bool | None = None
    ) -> list[Word]:
        """Every counted word of a line, with the words beside it as context."""
        every = tokens(text)
        found = [t for t in every if t.spelling]
        counted = [(t.fa, key(t.spelling or "")) for t in found]
        words = laid(
            (t.fa, key(t.spelling) if t.spelling else None, t.after) for t in every
        )
        return [
            self.word(
                written,
                spelling,
                counted[i - 1][1] if i else None,
                counted[i + 1][1] if i + 1 < len(counted) else None,
                use_signs=use_signs,
                verse=verse,
                first=i == 0,
                place=Place.of(words, i, verse),
            )
            for i, (written, spelling) in enumerate(counted)
        ]

    # -- keeping it ------------------------------------------------------------

    def save(self, path: Path, meta: dict[str, Any] | None = None) -> None:
        """Write the learned parts to one JSON file (the bank stays the lexicon's)."""
        path.write_text(
            json.dumps(
                {
                    "meta": meta or {},
                    "covered_prior": self.covered_prior,
                    "covered_strength": self.covered_strength,
                    "covered": {k: list(v) for k, v in self.covered.items()},
                    "inflected_fit": {
                        k: list(v) for k, v in self.inflected_fit.items()
                    },
                    "letters": self.letters.to_dict(),
                    "choice": self.choice.to_dict(),
                    "decided": self.decided.to_dict() if self.decided else {},
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

    @classmethod
    def load(
        cls,
        path: Path,
        bank: dict[str, tuple[str, ...]],
        inflection: Analyser | None = None,
    ) -> Transcriber:
        """Read a model file back, with the bank (and analyser) it was built beside."""
        from murfulu.behnevis.decided import Decided  # it reads `key` from here

        raw = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            bank=bank,
            inflection=inflection,
            letters=LetterModel.from_dict(raw["letters"]),
            choice=ChoiceModel.from_dict(raw["choice"]),
            covered={k: (v[0], v[1]) for k, v in raw["covered"].items()},
            covered_prior=raw["covered_prior"],
            covered_strength=raw["covered_strength"],
            inflected_fit={
                k: (v[0], v[1]) for k, v in raw.get("inflected_fit", {}).items()
            },
            # A model built before decisions existed has none.
            decided=Decided.from_dict(raw.get("decided") or {}) or None,
        )


def classes_from(
    readings: Iterable[tuple[str, str, Iterable[str]]],
) -> dict[str, dict[str, tuple[str, ...]]]:
    """(spelling, reading, its classes) triples as :attr:`Transcriber.classes`."""
    found: dict[str, dict[str, list[str]]] = {}
    for spelling, latin, groups in readings:
        if not latin:
            continue
        known = found.setdefault(key(spelling), {}).setdefault(latin, [])
        known += [g for g in groups if g not in known]
    return {k: {r: tuple(g) for r, g in v.items()} for k, v in found.items()}


def bank_from(readings: Iterable[tuple[str, str]]) -> dict[str, tuple[str, ...]]:
    """(spelling, reading) pairs, such as the lexicon's, as the transcriber's bank."""
    found: dict[str, list[str]] = {}
    for spelling, latin in readings:
        if not latin:
            continue
        known = found.setdefault(key(spelling), [])
        if latin not in known:
            known.append(latin)
    return {k: tuple(v) for k, v in found.items()}
