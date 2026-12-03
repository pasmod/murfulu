"""Two versions of the rules document, compared rule by rule.

Rules are matched by number. Content decides only where a number cannot, and
what it finds is reported, never acted on: the same content under another
number is ``renumbered``, a number carrying another rule is ``reused``. When
the older version has no numbers at all (the draft of 2026-11-18), or its
numbers cannot be trusted (``by_content``: the version of 2026-12-02, written
before the numbers were fixed, moved most of them), rules are matched by what
they say: identical rows first, then the most similar.
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from typing import Literal

from murfulu.rules.document.read import (
    CONTENT,
    TABLES,
    Rule,
    norm,
    shared_tags,
    similarity,
    skeleton,
)

#: Every kind of change :func:`compare` reports.
Kind = Literal[
    "unchanged",  # same number, same content
    "changed",  # same number, different content
    "new",  # a number the older version does not have
    "dropped",  # a number the newer version does not have
    "renumbered",  # the same content under another number
    "reused",  # a number that now carries a different rule
    "unnumbered",  # a new rule written without a number
]

#: The kinds that stop an import until someone decides.
BLOCKING: tuple[Kind, ...] = ("renumbered", "reused", "unnumbered")

#: How alike two rules must be (:func:`similarity`) to be offered as the same
#: rule when numbers cannot say it.
SIMILAR = 0.5

#: Below this, a pair matched by content is shown for a person to confirm.
SURE = 0.8

#: How alike a rule left over must be to another to be named beside it.
HINT = 0.25


@dataclass(frozen=True)
class Change:
    """What happened to one rule between two versions."""

    kind: Kind
    old: Rule | None = None
    new: Rule | None = None
    #: For a rule only one side has: the most similar rule on the other side,
    #: offered for a person to check, never acted on.
    resembles: Rule | None = None
    #: For a pair matched by content: how alike the two are (:func:`similarity`).
    score: float | None = None

    @property
    def unsure(self) -> bool:
        """A pair matched by content that a person should confirm."""
        return self.score is not None and self.score < SURE

    @property
    def changed_fields(self) -> tuple[str, ...]:
        """The parts that differ between old and new, in report order."""
        if self.old is None or self.new is None:
            return ()
        old, new = self.old.fields(), self.new.fields()
        return tuple(
            name for name in ("table", *CONTENT) if norm(old[name]) != norm(new[name])
        )

    @property
    def cosmetic(self) -> bool:
        """True when only spacing, punctuation or letter case changed."""
        if self.old is None or self.new is None or not self.changed_fields:
            return False
        old, new = self.old.fields(), self.new.fields()
        return all(skeleton(old[n]) == skeleton(new[n]) for n in self.changed_fields)


@dataclass
class DocumentDiff:
    """Every rule of two versions, each sorted into one kind of change."""

    changes: list[Change]
    #: False when content decided: the older version has no numbers, or the
    #: newer one's could not be trusted.
    by_number: bool = True
    #: False when the older version has no numbers at all.
    old_numbered: bool = True
    #: Numbers the newer version writes more than once.
    duplicates: list[str] = field(default_factory=list)
    #: Rules of the newer version that say exactly what an earlier one says:
    #: (the earlier key, the later key).
    repeats: list[tuple[str, str]] = field(default_factory=list)

    def of(self, *kinds: Kind) -> list[Change]:
        """The changes of the given kinds, in the newer version's order."""
        return [c for c in self.changes if c.kind in kinds]

    @property
    def blocking(self) -> list[Change]:
        """What stops an import until a person decides."""
        return self.of(*BLOCKING)

    @property
    def realigned(self) -> bool:
        """Matched by content although both versions are numbered."""
        return not self.by_number and self.old_numbered

    def fixed_key(self, written: str | None) -> str | None:
        """The fixed number of the rule the newer version writes as ``written``.

        ``None`` for a rule the older version does not have.
        """
        for change in self.changes:
            if change.new is not None and change.new.key == written and change.old:
                return change.old.key
        return None

    def counts(self) -> dict[str, int]:
        """How many rules of each kind."""
        counts: dict[str, int] = defaultdict(int)
        for change in self.changes:
            counts[change.kind] += 1
        return dict(counts)


def _order(change: Change) -> tuple[int, int, int]:
    """Sort by the newer version's place, a dropped rule where it used to be."""
    rule = change.new or change.old
    assert rule is not None
    return (TABLES.index(rule.table), rule.position, 0 if change.new else 1)


def _pair_similar(
    left: list[Rule], right: list[Rule], threshold: float = SIMILAR
) -> list[tuple[Rule, Rule, float]]:
    """One-to-one pairs by descending similarity, each at least ``threshold``."""
    candidates = sorted(
        (
            (similarity(a, b), i, j)
            for i, a in enumerate(left)
            for j, b in enumerate(right)
        ),
        key=lambda t: (-t[0], t[1], t[2]),
    )
    used_left: set[int] = set()
    used_right: set[int] = set()
    pairs: list[tuple[Rule, Rule, float]] = []
    for score, i, j in candidates:
        if score < threshold:
            break
        if i in used_left or j in used_right:
            continue
        used_left.add(i)
        used_right.add(j)
        pairs.append((left[i], right[j], score))
    return pairs


def _compare_by_content(old: list[Rule], new: list[Rule]) -> list[Change]:
    """Match an unnumbered older version: identical rows first, then similar."""
    changes: list[Change] = []
    waiting: dict[tuple[str, ...], list[Rule]] = defaultdict(list)
    for rule in old:
        waiting[rule.content()].append(rule)
    rest_new: list[Rule] = []
    for rule in new:
        if waiting[rule.content()]:
            changes.append(
                Change("unchanged", old=waiting[rule.content()].pop(0), new=rule)
            )
        else:
            rest_new.append(rule)
    rest_old = [rule for rules in waiting.values() for rule in rules]
    rest_old.sort(key=lambda r: (TABLES.index(r.table), r.position))
    paired = _pair_similar(rest_old, rest_new)
    for old_rule, new_rule, score in paired:
        changes.append(Change("changed", old=old_rule, new=new_rule, score=score))
    taken_old = {id(o) for o, _, _ in paired}
    taken_new = {id(n) for _, n, _ in paired}
    left_new = [r for r in rest_new if id(r) not in taken_new]
    left_old = [r for r in rest_old if id(r) not in taken_old]
    # A leftover rule may have gone into one that changed, not only a new one.
    edited_old = left_old + [o for o, _, _ in paired]
    edited_new = left_new + [n for _, n, _ in paired]
    changes += [Change("new", new=r, resembles=_best(r, edited_old)) for r in left_new]
    changes += [
        Change("dropped", old=r, resembles=_best(r, edited_new)) for r in left_old
    ]
    return changes


def _best(rule: Rule, others: list[Rule]) -> Rule | None:
    """The most similar of ``others``, if any is at least :data:`HINT` alike.

    Not one to one: several rules folded into one all point to it. A shared
    tag counts here, where it only names a rule, not where it pairs two.
    """
    scored = [
        (similarity(rule, other) + 0.15 * shared_tags(rule, other), i)
        for i, other in enumerate(others)
    ]
    best = max(scored, default=(0.0, -1))
    return others[best[1]] if best[0] >= HINT else None


def compare(
    old: Sequence[Rule],
    new: Sequence[Rule],
    *,
    retired_numbers: Iterable[str] = (),
    by_content: bool = False,
) -> DocumentDiff:
    """Sort every rule of two versions into one kind of change.

    Rules are matched by number. Content decides only where a number cannot:
    the same content under another number is ``renumbered``, and a number that
    now carries different content while its old content stands elsewhere is
    ``reused``. ``retired_numbers`` are numbers dropped in an earlier version;
    a new rule written under one of them is ``reused`` too, because a number is
    never given out twice.

    A rule only one side has is offered its most similar counterpart on the
    other side (``resembles``), for a person to check: a rule moved to another
    number and edited at the same time cannot be told apart from one dropped
    and one added.

    ``by_content`` matches by what the rules say even though both versions
    are numbered, for a version written before the numbers were fixed: the
    older rule's number is the fixed one, the newer's is how the document
    writes it, and a moved number is no change.
    """
    numbers = [r.number for r in new if r.number]
    duplicates = sorted({n for n in numbers if numbers.count(n) > 1}, key=numeric)
    first: dict[tuple[str, ...], str] = {}
    repeats: list[tuple[str, str]] = []
    for rule in new:
        if rule.key is None:
            continue
        content = rule.content()[1:]
        if content in first:
            repeats.append((first[content], rule.key))
        else:
            first[content] = rule.key

    old_numbered = any(r.key for r in old)
    if by_content or not old_numbered:
        matched = _compare_by_content(list(old), list(new))
        return DocumentDiff(
            sorted(matched, key=_order),
            by_number=False,
            old_numbered=old_numbered,
            duplicates=duplicates,
            repeats=repeats,
        )

    old_by = {r.key: r for r in old if r.key}
    new_by = {r.key: r for r in new if r.key}
    changes: list[Change] = []
    done_old: set[str] = set()
    done_new: set[str] = set()

    for key in old_by.keys() & new_by.keys():
        if old_by[key].content() == new_by[key].content():
            changes.append(Change("unchanged", old=old_by[key], new=new_by[key]))
            done_old.add(key)
            done_new.add(key)

    # The same content under another number.
    pending: dict[tuple[str, ...], list[Rule]] = defaultdict(list)
    for key, rule in new_by.items():
        if key not in done_new:
            pending[rule.content()].append(rule)
    for key, rule in sorted(old_by.items(), key=lambda kv: numeric(kv[0])):
        if key in done_old:
            continue
        moved = [r for r in pending[rule.content()] if r.key not in done_new]
        if moved:
            target = min(moved, key=lambda r: abs(numeric(r.key) - numeric(key)))
            assert target.key is not None
            changes.append(Change("renumbered", old=rule, new=target))
            done_old.add(key)
            done_new.add(target.key)

    retired = set(retired_numbers)
    for key in sorted(old_by.keys() & new_by.keys(), key=numeric):
        if key not in done_old and key not in done_new:
            changes.append(Change("changed", old=old_by[key], new=new_by[key]))
            done_old.add(key)
            done_new.add(key)

    only_new = [r for k, r in new_by.items() if k not in done_new]
    only_old = [r for k, r in old_by.items() if k not in done_old]
    unnumbered = [r for r in new if r.key is None]
    pairs = _pair_similar(only_old, [*only_new, *unnumbered])
    hints = {id(b): a for a, b, _ in pairs}  # a rule on the new side → old
    back = {id(a): b for a, b, _ in pairs}  # an old rule → the new side
    for rule in only_new:
        assert rule.key is not None
        kind: Kind = (
            "reused"
            if rule.key in old_by or rule.number in retired or rule.key in retired
            else "new"
        )
        changes.append(Change(kind, new=rule, resembles=hints.get(id(rule))))
    for rule in unnumbered:
        changes.append(Change("unnumbered", new=rule, resembles=hints.get(id(rule))))
    for rule in only_old:
        changes.append(Change("dropped", old=rule, resembles=back.get(id(rule))))
    return DocumentDiff(
        sorted(changes, key=_order), duplicates=duplicates, repeats=repeats
    )


def numeric(key: str | None) -> int:
    """The number part of a key, for ordering: "46/2" → 46."""
    if not key:
        return 0
    digits = re.match(r"\d+", key)
    return int(digits.group()) if digits else 0
