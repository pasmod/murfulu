"""Choose among a spelling's readings by counting what the marked corpus chose.

The bank reads ترک three ways — *Tark*, *Tarak*, *tork* — and the letters do
not say which a line needs. But 1.65 % of the corpus's words carry vowel signs
(the editions'), and where the signs leave exactly one of the readings, the
corpus has answered the question: «تُرکِ شیرازی» is *tork*. A reading the bank
lists twice, with and without a capital (*Dam*, *dam*), is one reading to the
signs (:func:`left_by_signs`). Those answers, 18,791 of them in corpus v22's
Persian lines, are what this model counts:

- how often each reading was the answer for the spelling;
- how often, **after the same word**, and **before the same word** — a
  bigram on each side, the n-gram of :mod:`murfulu.behnevis`.

A reading's probability starts from a prior (all readings alike, or a
function word's reading at ``function_prior``), moves towards what the
spelling's answers say, and then towards what the neighbours' say, each in
proportion to how many answers it rests on. The largest probability is the
**confidence**. A spelling the marked corpus never answered keeps its prior:
two readings alike come out at 0.5, which is below any useful threshold, so a
person sees it.

Measured on poets the model never saw (2026-11-14): 81 % right; where the
confidence is 0.9 or more (about half the cases), 94 %.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any


def ranked(probs: dict[str, float]) -> list[tuple[str, float]]:
    """Readings likeliest first; a tie goes to the alphabetically first."""
    return sorted(probs.items(), key=lambda kv: (-kv[1], kv[0]))


def left_by_signs(
    candidates: Sequence[str], verdicts: Sequence[bool | None]
) -> str | None:
    """The one reading a marked word's own signs leave, or None.

    ``verdicts`` says for each candidate whether the signs confirm it, rule it
    out or cannot judge it (:func:`murfulu.search.harakat.fits`). The place is
    answered only where they confirm one reading and rule every other out; a
    reading they cannot judge leaves the question open.

    **Readings that differ only by a capital count as one.** The bank holds
    دم as the noun *Dam* and the verb stem *dam*, beside *Dom*. No sign tells
    the first two apart, so until 2026-12-14 «دَم» left two readings, was not
    counted, and the rarer *Dom* won unopposed: 213 places against 74. The
    place is counted for the one of the two the model writes where nothing
    else decides (:func:`ranked`: the alphabetically first, the capital): a
    marked زَن says the sound, and must not turn the noun *Zan* into *zan*.
    A person's pick between the two is counted apart and still decides in
    its place.

    A word whose every candidate sounds the same (*Kuh*, *kuh*) was never in
    question, and is not counted.
    """
    confirmed = [c for c, v in zip(candidates, verdicts, strict=True) if v]
    if len({c.lower() for c in candidates}) < 2:
        return None
    if len({c.lower() for c in confirmed}) != 1:
        return None
    if any(
        v is not False
        for c, v in zip(candidates, verdicts, strict=True)
        if c not in confirmed
    ):
        return None
    return min(confirmed)


@dataclass(frozen=True)
class Answered:
    """One place where the text's own signs leave one reading."""

    spelling: str
    reading: str
    before: str | None = None
    after: str | None = None
    #: Where it came from, for holding out whole poets when measuring.
    author: str = ""
    #: A person chose it on the reading screen, rather than an edition's signs
    #: leaving it. Counted apart: it may move even a function word.
    by_person: bool = False


@dataclass
class ChoiceModel:
    """What the marked corpus chose, per spelling and per neighbour."""

    #: Pseudo-answers the prior is worth: how quickly real answers outweigh it.
    prior_strength: float = 1.0
    #: How many answers a neighbour needs before it counts at all.
    min_context: int = 2
    #: The prior of a function word's own reading (rules/function_word_readings.yaml).
    #: Not measured: the function-word list admits a spelling only where that
    #: use "plainly dominates", which this states as a number.
    function_prior: float = 0.9
    alone: dict[str, Counter[str]] = field(default_factory=dict)
    before: dict[str, Counter[str]] = field(default_factory=dict)
    after: dict[str, Counter[str]] = field(default_factory=dict)
    #: The same three, for readings people picked on the reading screen.
    #: Editions mark a function word where it is the exception, so their
    #: marks never move its prior; a person's pick does (the review of
    #: 2026-11-14): به picked as *Beh* between the same words often enough
    #: becomes *Beh* there.
    person_alone: dict[str, Counter[str]] = field(default_factory=dict)
    person_before: dict[str, Counter[str]] = field(default_factory=dict)
    person_after: dict[str, Counter[str]] = field(default_factory=dict)

    @classmethod
    def train(cls, answered: Iterable[Answered], **settings: Any) -> ChoiceModel:
        """Count the answers."""
        tables: dict[bool, tuple[dict[str, Counter[str]], ...]] = {
            flag: (defaultdict(Counter), defaultdict(Counter), defaultdict(Counter))
            for flag in (False, True)
        }
        for one in answered:
            alone, before, after = tables[one.by_person]
            alone[one.spelling][one.reading] += 1
            if one.before:
                before[f"{one.before} {one.spelling}"][one.reading] += 1
            if one.after:
                after[f"{one.spelling} {one.after}"][one.reading] += 1
        corpus, people = tables[False], tables[True]
        return cls(
            alone=dict(corpus[0]),
            before=dict(corpus[1]),
            after=dict(corpus[2]),
            person_alone=dict(people[0]),
            person_before=dict(people[1]),
            person_after=dict(people[2]),
            **settings,
        )

    def probabilities(
        self,
        spelling: str,
        candidates: Sequence[str],
        before: str | None = None,
        after: str | None = None,
        function_reading: str | None = None,
        function_prior: float | None = None,
        family: Mapping[str, int] | None = None,
    ) -> dict[str, float]:
        """Each candidate's probability for this spelling between these neighbours.

        ``function_prior`` overrides the model's for one call: the verse rule
        for و starts at its own, lower confidence.

        ``family`` (:mod:`.families`) gives, per candidate, how many of the
        bank's words are built on it. Without it all candidates start alike
        and the prior is worth ``prior_strength`` answers. With it each starts
        at its share of the family (plus one), and the family is worth as many
        answers as it has words, but no more than the marked corpus gives for
        the spelling, and at least ``prior_strength``: the editions' marks say
        which readings occur, but they over-count the unusual one (DECISIONS
        2026-12-03, sixth), so a large family weighs as much as the answers,
        never more, and a small or empty one hardly at all.
        """
        unique = list(dict.fromkeys(candidates))
        if not unique:
            return {}
        if len(unique) == 1:
            return {unique[0]: 1.0}
        if function_reading in unique:
            # A function word keeps its prior against the editions' marks:
            # they mark به where it is *bah*, almost never where it is *be*,
            # so its marked places are the exceptions, and counting them made
            # به *bah* (2026-11-14). People's picks still move it, below.
            start = self.function_prior if function_prior is None else function_prior
            rest = (1 - start) / (len(unique) - 1)
            probs = {c: start if c == function_reading else rest for c in unique}
        else:
            seen = self.alone.get(spelling, Counter())
            total = sum(seen[c] for c in unique)
            strength = self.prior_strength
            prior = {c: 1 / len(unique) for c in unique}
            if family is not None:
                size = sum(family.get(c, 0) for c in unique)
                prior = {
                    c: (family.get(c, 0) + 1) / (size + len(unique)) for c in unique
                }
                # Worth as many answers as the family has words, at most as
                # many as the marked corpus gives: an empty family is silence,
                # not a tie, and three words do not outweigh thirty answers.
                strength = max(float(min(total, size)), self.prior_strength)
            probs = {
                c: (seen[c] + strength * prior[c]) / (total + strength) for c in unique
            }
            probs = self._near(
                probs,
                unique,
                self.before,
                self.after,
                spelling,
                before,
                after,
                self.min_context,
            )
        probs = self._near(
            probs,
            unique,
            self.person_before,
            self.person_after,
            spelling,
            before,
            after,
            1,
            self.person_alone,
        )
        norm = sum(probs.values())
        return {c: p / norm for c, p in probs.items()}

    @staticmethod
    def _near(
        probs: dict[str, float],
        unique: list[str],
        before_table: dict[str, Counter[str]],
        after_table: dict[str, Counter[str]],
        spelling: str,
        before: str | None,
        after: str | None,
        needed: int,
        alone_table: dict[str, Counter[str]] | None = None,
    ) -> dict[str, float]:
        """Move the probabilities towards what these tables counted.

        Each table weighs in proportion to how many answers it holds for the
        candidates (n / (n + 2)), and only from ``needed`` answers on. People's
        picks pass their own table for the spelling alone as well.
        """
        steps: list[tuple[dict[str, Counter[str]], str | None]] = []
        if alone_table is not None:
            steps.append((alone_table, spelling))
        steps += [
            (before_table, f"{before} {spelling}" if before else None),
            (after_table, f"{spelling} {after}" if after else None),
        ]
        for table, key in steps:
            near = table.get(key) if key else None
            n = sum(near[c] for c in unique) if near else 0
            if not near or n < needed:
                continue
            weight = n / (n + 2)
            probs = {c: (1 - weight) * probs[c] + weight * near[c] / n for c in unique}
        return probs

    def to_dict(self) -> dict[str, Any]:
        """A plain form for JSON."""
        return {
            "prior_strength": self.prior_strength,
            "min_context": self.min_context,
            "function_prior": self.function_prior,
            "alone": {k: dict(v) for k, v in self.alone.items()},
            "before": {k: dict(v) for k, v in self.before.items()},
            "after": {k: dict(v) for k, v in self.after.items()},
            "person_alone": {k: dict(v) for k, v in self.person_alone.items()},
            "person_before": {k: dict(v) for k, v in self.person_before.items()},
            "person_after": {k: dict(v) for k, v in self.person_after.items()},
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> ChoiceModel:
        """Read back what :meth:`to_dict` wrote."""
        return cls(
            prior_strength=raw["prior_strength"],
            min_context=raw["min_context"],
            function_prior=raw["function_prior"],
            alone={k: Counter(v) for k, v in raw["alone"].items()},
            before={k: Counter(v) for k, v in raw["before"].items()},
            after={k: Counter(v) for k, v in raw["after"].items()},
            person_alone={
                k: Counter(v) for k, v in raw.get("person_alone", {}).items()
            },
            person_before={
                k: Counter(v) for k, v in raw.get("person_before", {}).items()
            },
            person_after={
                k: Counter(v) for k, v in raw.get("person_after", {}).items()
            },
        )
