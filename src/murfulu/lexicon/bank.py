"""The linguist's word-bank groups, and what each one feeds in word formation.

Since karbon 1.3.0 every lexicon entry carries the linguist's own groups
(:attr:`~murfulu.lexicon.entries.Reading.bank_groups`): نام، کارنام، برنام،
وام‌واژه and eight more, several per word. They are the authority on what a
word is, so word formation reads them; ``rules/bank_groups.yaml`` says what
each one feeds, and a linguist can change it without touching code.

Three rules, all in :func:`word_classes_of`:

- a reading's word classes are the **union** of its groups' classes, in the
  file's order;
- a reading in a group that is **out of word formation** (وام‌واژه) builds
  nothing, whatever its other groups say;
- a reading the data marks as **Arabic** (:mod:`murfulu.lexicon.arabic`)
  builds nothing either, whatever its groups say: the linguist's ruling of
  2026-12-12 keeps Arabic words out of word formation. This is the one place
  word formation asks; Behnevis never does;
- a snapshot from before the bank has no groups, and falls back to
  ``rules/lexicon_categories.yaml`` exactly as before;
- a group may carry a ``split`` that decides each word's classes by its
  ending instead of one list for the whole group. The participle group
  «کاربهر» does: the linguist names four participle kinds, each made by its
  own endings (book v1, chapter 1), and his answer to L17d says to sort them
  by the rule that builds them, never by the dictionary's label. A word that
  is itself a bare verb stem (listed in ``rules/participle_bare_stems.yaml``)
  or that ends in none of the endings gets no participle kind;
- a reading listed in ``rules/numerals.yaml`` is also a numeral (Šomār):
  his bank files numerals under برنام and has no group of their own (L47,
  withdrawn 2026-12-05: the list is ours until karbon has the group).

The file also holds the one switch a ruling decides,
``karnam_counts_as_nam`` (L26 with L18, on since 2026-12-05). The rule pack reads it
(:func:`murfulu.rules.pack.load`), because it widens what rules accept rather
than what words are.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from murfulu.lexicon import arabic
from murfulu.lexicon.categories import (
    UnmappableCategoryError,
    default_rules_directory,
    word_classes_for,
)
from murfulu.lexicon.entries import Reading
from murfulu.rules.pack import BANK_GROUPS_FILE, KARNAM_AS_NAM
from murfulu.rules.types import is_word_class


class BankGroupError(ValueError):
    """Raised when the mapping file does not load. The message names the group."""


class UnknownBankGroupError(LookupError):
    """Raised when a reading carries a group the mapping file does not list."""


class ExcludedFromWordFormationError(UnmappableCategoryError):
    """The reading is one the linguist keeps out of word formation.

    A subclass of :class:`UnmappableCategoryError` on purpose: every caller
    already treats that as "builds nothing, and that is a decision", which is
    exactly what this is. ``reason`` is :data:`LOANWORD` or :data:`ARABIC`.
    """

    def __init__(self, message: str, reason: str) -> None:
        super().__init__(message)
        self.reason = reason


#: Why a reading is out of word formation, as :func:`exclusion` names it: in a
#: group the linguist keeps out (وام‌واژه), or marked Arabic by the data.
LOANWORD = "loanword"
ARABIC = "arabic"


@dataclass(frozen=True)
class EndingSplit:
    """A group's words sorted by ending, first match wins.

    ``by_ending`` pairs a tuple of Latin endings with the classes a word that
    ends so is given; a word must keep at least ``min_stem`` letters in front
    of the ending (so *xā* is not *x* + *-ā*). ``bare_stems`` are words that are
    themselves a verb's present or past stem: they get no class from the split
    even when they happen to end like a participle (*gozār*, *negār*).
    """

    by_ending: tuple[tuple[tuple[str, ...], tuple[str, ...]], ...]
    bare_stems: frozenset[str] = frozenset()
    min_stem: int = 2

    def classes_for(self, latin: str) -> tuple[str, ...]:
        """The classes the split gives one Latin form; empty when none."""
        word = latin.lower()
        if word in self.bare_stems:
            return ()
        for endings, classes in self.by_ending:
            for ending in endings:
                if word.endswith(ending) and len(word) - len(ending) >= self.min_stem:
                    return classes
        return ()

    def ending_of(self, latin: str) -> str | None:
        """Which ending sorted the form, for reports; None when none did."""
        word = latin.lower()
        if word in self.bare_stems:
            return None
        for endings, _classes in self.by_ending:
            for ending in endings:
                if word.endswith(ending) and len(word) - len(ending) >= self.min_stem:
                    return ending
        return None


@dataclass(frozen=True)
class BankGroup:
    """One of the linguist's groups and what it feeds."""

    key: str
    label_fa: str
    word_classes: tuple[str, ...]
    in_word_formation: bool
    grounding: str
    note: str
    rows: int | None = None
    split: EndingSplit | None = None

    @property
    def feeds(self) -> tuple[str, ...]:
        """Every class a word of this group can get, for listings."""
        if self.split is None:
            return self.word_classes
        seen: list[str] = []
        for _endings, classes in self.split.by_ending:
            seen.extend(name for name in classes if name not in seen)
        return tuple(seen)

    def classes_for(self, reading: Reading) -> tuple[str, ...]:
        """What this group feeds for one reading: its split, or its list."""
        if self.split is None:
            return self.word_classes
        return self.split.classes_for(reading.latin)


@dataclass(frozen=True)
class BankMapping:
    """The whole file: every group, in its order, and the switches."""

    groups: dict[str, BankGroup]
    karnam_counts_as_nam: bool = False
    version: str = ""
    #: (Persian, Latin) of every reading that is also a numeral (Šomār), from
    #: ``rules/numerals.yaml``: his bank has no numeral group (L47).
    numerals: frozenset[tuple[str, str]] = frozenset()

    def group(self, key: str) -> BankGroup:
        """One group, or :class:`UnknownBankGroupError` naming it."""
        try:
            return self.groups[key]
        except KeyError:
            raise UnknownBankGroupError(
                f"«{key}» is a word-bank group the snapshot uses and "
                f"{BANK_GROUPS_FILE} does not list; every group must be there, "
                f"mapped or explicitly feeding nothing"
            ) from None


_GROUNDINGS = frozenset({"linguist", "source", "ours"})

#: The class rows 205–207 of his rules take, given by ``rules/numerals.yaml``.
NUMERAL = "somar"


def _load_split(path: Path, key: str, raw: dict[str, Any]) -> EndingSplit:
    """A group's ``split``: its endings, and the bare-stem list it points to."""
    by_ending: list[tuple[tuple[str, ...], tuple[str, ...]]] = []
    for entry in raw.get("by_ending") or []:
        classes = tuple(entry.get("word_classes") or ())
        unknown = [name for name in classes if not is_word_class(name)]
        if unknown:
            raise BankGroupError(
                f"{path}: «{key}» splits to unknown word class(es) {unknown}"
            )
        endings = tuple(str(one).lower() for one in entry.get("endings") or ())
        if not endings:
            raise BankGroupError(f"{path}: «{key}» has a split entry with no endings")
        by_ending.append((endings, classes))
    bare: frozenset[str] = frozenset()
    if raw.get("bare_stems_file"):
        listed = path.parent / str(raw["bare_stems_file"])
        document = yaml.safe_load(listed.read_text(encoding="utf-8")) or {}
        bare = frozenset(
            str(entry["latin"]).lower() for entry in document.get("bare_stems") or []
        )
    return EndingSplit(
        by_ending=tuple(by_ending),
        bare_stems=bare,
        min_stem=int(raw.get("min_stem", 2)),
    )


def load(directory: Path | None = None) -> BankMapping:
    """Read the mapping file, checking every target against the closed set."""
    path = (directory or default_rules_directory()) / BANK_GROUPS_FILE
    document: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    groups: dict[str, BankGroup] = {}
    for raw in document.get("groups") or []:
        key = raw["key"]
        if key in groups:
            raise BankGroupError(f"{path}: «{key}» is listed twice")
        classes = tuple(raw.get("word_classes") or ())
        unknown = [name for name in classes if not is_word_class(name)]
        if unknown:
            raise BankGroupError(
                f"{path}: «{key}» maps to unknown word class(es) {unknown}"
            )
        if raw.get("grounding") not in _GROUNDINGS:
            raise BankGroupError(
                f"{path}: «{key}» has grounding {raw.get('grounding')!r}, "
                f"not one of {sorted(_GROUNDINGS)}"
            )
        if not raw.get("in_word_formation", True) and classes:
            raise BankGroupError(
                f"{path}: «{key}» is out of word formation and still maps to "
                f"{list(classes)}; say one or the other"
            )
        split = _load_split(path, key, raw["split"]) if raw.get("split") else None
        if split is not None and classes:
            raise BankGroupError(
                f"{path}: «{key}» has both word_classes and a split; the split "
                f"decides each word's classes, so leave word_classes empty"
            )
        if split is not None and not raw.get("in_word_formation", True):
            raise BankGroupError(
                f"{path}: «{key}» is out of word formation and still splits"
            )
        groups[key] = BankGroup(
            key=key,
            label_fa=raw["label_fa"],
            word_classes=classes,
            in_word_formation=bool(raw.get("in_word_formation", True)),
            grounding=raw["grounding"],
            note=" ".join(str(raw.get("note", "")).split()),
            rows=raw.get("rows"),
            split=split,
        )
    switches = document.get("switches") or {}
    numerals: frozenset[tuple[str, str]] = frozenset()
    if document.get("numerals_file"):
        listed = path.parent / str(document["numerals_file"])
        found = yaml.safe_load(listed.read_text(encoding="utf-8")) or {}
        numerals = frozenset(
            (str(one["fa"]), str(one["latin"])) for one in found.get("numerals") or []
        )
    return BankMapping(
        groups=groups,
        karnam_counts_as_nam=bool(switches.get(KARNAM_AS_NAM, False)),
        version=str(document.get("version", "")),
        numerals=numerals,
    )


@lru_cache(maxsize=1)
def loaded() -> BankMapping:
    """The mapping, read once."""
    return load()


def exclusion(
    reading: Reading,
    mapping: BankMapping | None = None,
    words: arabic.ArabicWords | None = None,
) -> str | None:
    """Why the reading is out of word formation, or None when it is in.

    :data:`LOANWORD` when one of its groups is out (وام‌واژه), else
    :data:`ARABIC` when the data marks it Arabic (:mod:`murfulu.lexicon.arabic`).
    The group comes first because it is the linguist's own filing. ``words``
    is for a measurement of the state before the ruling; every screen passes
    nothing.
    """
    if reading.bank_groups:
        held = mapping or loaded()
        if any(not held.group(key).in_word_formation for key in reading.bank_groups):
            return LOANWORD
    if arabic.mark(reading, words) is not None:
        return ARABIC
    return None


def is_excluded(
    reading: Reading,
    mapping: BankMapping | None = None,
    words: arabic.ArabicWords | None = None,
) -> bool:
    """True when the reading is out of word formation (:func:`exclusion`)."""
    return exclusion(reading, mapping, words) is not None


def word_classes_of(
    reading: Reading,
    mapping: BankMapping | None = None,
    words: arabic.ArabicWords | None = None,
) -> tuple[str, ...]:
    """The word classes the rules should see this reading as.

    Raises :class:`UnmappableCategoryError` (or its subclass
    :class:`ExcludedFromWordFormationError`) rather than returning an empty
    tuple, so a caller cannot mistake "we decided not to" for "there happen to
    be none" — the same contract as
    :func:`murfulu.lexicon.categories.word_classes_for`, which a snapshot
    without groups still goes through.
    """
    held = mapping or loaded()
    groups = [held.group(key) for key in reading.bank_groups]
    shut = [group.key for group in groups if not group.in_word_formation]
    if shut:
        raise ExcludedFromWordFormationError(
            f"{reading.latin}: in {', '.join(shut)}, which the linguist keeps out "
            f"of word formation",
            LOANWORD,
        )
    marked = arabic.mark(reading, words)
    if marked is not None:
        raise ExcludedFromWordFormationError(
            f"{reading.latin}: an Arabic word ({marked.kind}: {marked.found}), "
            f"which word formation leaves alone (the linguist, 2026-12-12)",
            ARABIC,
        )
    if not reading.bank_groups:
        return word_classes_for(reading.lexicon_category)
    classes: list[str] = []
    for group in groups:
        for name in group.classes_for(reading):
            if name not in classes:
                classes.append(name)
    if (reading.spelling_fa, reading.latin) in held.numerals and NUMERAL not in classes:
        classes.append(NUMERAL)
    if not classes:
        raise UnmappableCategoryError(
            f"{reading.latin}: its groups ({', '.join(reading.bank_groups)}) "
            f"feed no rule"
        )
    return tuple(classes)


def group_labels(reading: Reading, mapping: BankMapping | None = None) -> list[str]:
    """The linguist's names for a reading's groups, in order."""
    held = mapping or loaded()
    return [held.group(key).label_fa for key in reading.bank_groups]
