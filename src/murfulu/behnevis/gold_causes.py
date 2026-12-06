"""Why a word differs from the linguist's: the cause, and whose it is.

:mod:`.gold` gives each word of the linguist's example lines a verdict
(another reading, a missing ezafe, a capital …). This module sorts each
difference by its cause into three kinds (``rules/behnevis_gold_causes.yaml``):

``a``  our fault, or karbon's: the reading model, the word class, joining, or
       a clear rule not applied; ``owner`` says whether it is fixed here or
       is a note for karbon (``docs/UPSTREAM.md``)
``b``  the rule is unclear, or does not cover the case
``c``  the linguist's own example contradicts the linguist's own rule

Every cause is a general test on the word, its neighbours in the line and
the bank's readings, never a list of the examples' words, so the sort can be
repeated on a new version of the book. It needs no model: the measure
(``tools/measure_behnevis_gold.py``) collects the :class:`Facts` while the
model runs, and :func:`classify` reads them. :func:`half` splits the
examples into the development half, where fixes are designed, and the
held-out half, which is only measured.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from murfulu.behnevis import gold as gold_check
from murfulu.behnevis import writing

RULES = Path(__file__).resolve().parents[3] / "rules" / "behnevis_gold_causes.yaml"

KINDS = ("a", "b", "c")
KIND_DE = {
    "a": "unser Fehler oder der von karbon",
    "b": "Regel unklar oder deckt den Fall nicht",
    "c": "Beispiel widerspricht der eigenen Regel",
}

_SENTENCE_END = re.compile(r"[.;:!?؛؟]$")
_VOWELS = "aāeiouéí"
#: Prefixes and personal endings stripped off a Persian verb form to find
#: its stem (rule 8 and the book's conjugation chapter).
_PREFIXES = ("نمی", "می", "ن", "ب")
_ENDINGS = ("یم", "ید", "ند", "م", "ی", "د")


@dataclass(frozen=True)
class Causes:
    """The lists of ``rules/behnevis_gold_causes.yaml``."""

    held_rules: frozenset[str]
    held_ids: frozenset[str]
    light_verbs: frozenset[str]
    numerals: frozenset[str]
    endings: dict[str, tuple[str, ...]]
    causes: dict[str, dict[str, Any]]

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> Causes:
        """Read the YAML's shape."""
        held = raw["halves"]["held_out"]
        return cls(
            held_rules=frozenset(str(r) for r in held["rules"]),
            held_ids=frozenset(held["ids"]),
            light_verbs=frozenset(raw["light_verbs"]),
            numerals=frozenset(writing.plain(n) for n in raw["numerals"]),
            endings={k: tuple(v) for k, v in raw["endings"].items()},
            causes=dict(raw["causes"]),
        )

    def kind(self, cause: str) -> str:
        """The kind (a, b, c) of a cause."""
        return str(self.causes[cause]["kind"])

    def asked(self, cause: str) -> bool:
        """Whether a question cause is still open: not once he has answered."""
        return not self.causes[cause].get("answered")


@lru_cache(maxsize=1)
def load(path: Path = RULES) -> Causes:
    """The rules file, read once."""
    return Causes.from_dict(yaml.safe_load(path.read_text(encoding="utf-8")))


def half(entry_id: str, rule: str, causes: Causes | None = None) -> str:
    """``dev`` or ``held``: the half an example belongs to."""
    causes = causes or load()
    if str(rule) in causes.held_rules or entry_id in causes.held_ids:
        return "held"
    return "dev"


@dataclass(frozen=True)
class Facts:
    """One differing word of the linguist's line, and what stands around it."""

    #: The linguist's word as compared (:func:`.gold.word`), and its verdict.
    gold: str
    verdict: str
    #: The system's written token(s) matched to it, as compared; "" if none.
    system: str = ""
    #: The linguist's tokens before and after it, with their punctuation.
    before: str | None = None
    after: str | None = None
    #: Whether the line is a verse, and the word its first.
    verse: bool = False
    first: bool = False
    #: The Persian words the system read for it (their bank keys).
    spellings: tuple[str, ...] = ()
    #: Each spelling's readings in the bank and the function-word list.
    readings: tuple[tuple[str, ...], ...] = ()
    #: The Persian word after it (its key), for compound verbs.
    next_spelling: str | None = None
    #: The verb readings the bank's stems build for its spellings
    #: (:class:`.verbs.Verbs`), and the readings of a known word the
    #: spelling ends on with an ending (:func:`parts`): توام is تو + ام.
    verb_forms: tuple[str, ...] = ()
    parts: tuple[str, ...] = ()


def classify(facts: Facts, causes: Causes | None = None) -> str:
    """The cause of one difference: a key of the rules file's ``causes``."""
    causes = causes or load()
    rules = writing.load()
    gold, system, verdict = facts.gold, facts.system, facts.verdict
    if "ˈ" in system and "ˈ" not in gold:
        # Rule 3's ˈ, which the example leaves out (since murfulu writes it,
        # 2026-12-04): the example against its rule if nothing else differs;
        # otherwise the rest decides, as before the ˈ was written.
        system = system.replace("ˈ", "")
        verdict = gold_check.pair(gold, system) or ""
        if not verdict:
            return "c_glottal_unwritten"
    plain_gold, plain_system = writing.plain(gold), writing.plain(system)
    if (
        causes.asked("c_stressed_list")
        and plain_system in rules.stressed_i
        and gold.lower().endswith("i")
        and not gold.endswith("í")
    ):
        return "c_stressed_list"
    if (
        verdict == "joining"
        and causes.asked("c_pronoun_apart")
        and _pronoun_joined(plain_system, plain_gold, rules)
    ):
        return "c_pronoun_apart"
    if (
        verdict == "joining"
        and causes.asked("c_conjunction_apart")
        and plain_system in rules.conjunctions
    ):
        return "c_conjunction_apart"  # the list joins it; the example does not
    small = gold[:1].islower() and system[:1].isupper()
    if verdict == "capital" and small:
        before = writing.plain(_bare(facts.before or ""))
        if before in causes.numerals and causes.asked("b_counted_noun"):
            return "b_counted_noun"
        if light_verb(facts.next_spelling, causes) and causes.asked(
            "b_light_verb_noun"
        ):
            return "b_light_verb_noun"
    if verdict == "capital" and (
        (facts.verse and (facts.first or _sentence_ends(facts.before)))
        or (facts.first and small)
    ):
        return "b_verse_capital"
    if _no_glide(gold) == _no_glide(system) and plain_gold != plain_system:
        return "b_glide"
    base = _stem(gold)
    stem = _letters(base)
    if gold[:1].islower() and stem in {_letters(v) for v in facts.verb_forms}:
        return "a_class"  # a verb form the stems build, read as something else
    if gold[:1].islower() and stem[:-1] in rules.prepositions and stem.endswith("e"):
        return "a_class"  # a preposition with é (rule 13), read as the noun
    if verdict == "rule" and gold.endswith("í") and system.endswith("i"):
        return "a_indefinite"
    if verdict in ("reading", "capital") and len(facts.readings) == 1:
        same = [r for r in facts.readings[0] if _letters(r) == stem]
        if same and verdict == "reading":
            return "a_choice"  # the bank holds it; the model chose another
        if same and any(r[:1] == base[:1] for r in same):
            return "a_class"  # the bank holds this case; the model chose another
    # A known word and an ending (to + am, mā + st): the form is ours to read;
    # the bank answers only for the case of the word itself.
    bare = stem[:-2] if stem.endswith("rā") and len(stem) > 3 else stem
    found = [f for f in facts.parts if _letters(f) in (stem, bare)]
    if verdict in ("reading", "capital") and found:
        if any(f[:1].isupper() == gold[:1].isupper() for f in found):
            return "a_class"
        return "a_bank_reading"
    if verdict in ("reading", "capital", "rule") and any(
        not readings for readings in facts.readings
    ):
        return "a_bank_missing"
    if verdict in ("reading", "capital"):
        return "a_bank_reading"
    if verdict == "ezafe":
        return "a_ezafe"
    if verdict == "joining":
        return "a_joining"
    return "a_other"


def parts(
    spelling: str, held: Mapping[str, Sequence[str]], causes: Causes | None = None
) -> tuple[str, ...]:
    """The readings of the spelling as a known word with an ending after it.

    توام is تو *to* + ام *am*: *toam*. The endings are the rules file's (the
    copula, the personal and possessive endings, the plural, the -i), each
    with its readings; the word must be in ``held`` (the bank and the
    function-word list). The glide *y* between two vowels is tried too.
    """
    causes = causes or load()
    found: list[str] = []
    for ending, latins in causes.endings.items():
        if not spelling.endswith(ending) or len(spelling) <= len(ending):
            continue
        for word in held.get(spelling[: -len(ending)], ()):
            for latin in latins:
                found.append(word + latin)
                if word[-1:] in _VOWELS and latin[:1] in _VOWELS:
                    found.append(word + "y" + latin)
    return tuple(dict.fromkeys(found))


def _bare(token: str) -> str:
    return re.sub(r"[^\wˈ]", "", token)


def _sentence_ends(token: str | None) -> bool:
    return bool(token) and bool(_SENTENCE_END.search(token or ""))


def _letters(latin: str) -> str:
    return writing.plain(latin)


def _stem(gold: str) -> str:
    """The linguist's word without the ezafe or the -í it adds."""
    for ending in ("yé", "é", "í"):
        if gold.endswith(ending) and len(gold) > len(ending) + 1:
            return gold[: -len(ending)]
    return gold


def _no_glide(latin: str) -> str:
    """A reading without the glide y between two vowels (rule 2)."""
    text = writing.plain(latin)
    return re.sub(rf"(?<=[{_VOWELS}])y(?=[{_VOWELS}])", "", text)


def _pronoun_joined(system: str, gold: str, rules: writing.Rules) -> bool:
    """The system joined a marker to a pronoun (rule 11); the linguist did not."""
    for marker in rules.markers.values():
        mark = writing.plain(marker)
        rest = system[len(mark) :]
        if system.startswith(mark) and rest in rules.pronouns_always:
            return gold in (mark, rest)
    return False


def light_verb(spelling: str | None, causes: Causes) -> bool:
    """Whether a Persian word is a form of a light verb (کردن، داشتن …)."""
    if not spelling:
        return False
    forms = {spelling}
    for prefix in _PREFIXES:
        if spelling.startswith(prefix) and len(spelling) > len(prefix) + 1:
            forms.add(spelling[len(prefix) :])
    for form in list(forms):
        for ending in _ENDINGS:
            if form.endswith(ending) and len(form) > len(ending):
                forms.add(form[: -len(ending)])
    return bool(forms & causes.light_verbs)
